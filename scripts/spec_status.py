#!/usr/bin/env python3
"""Discover Arcana specs/handoffs and detect or prune duplicate standalone skills.

Python 3.8+ standard library only (zero third-party runtime dependencies).
"""
from __future__ import annotations

import argparse
import dataclasses
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import sys
import time
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple

sys.dont_write_bytecode = True

SCHEMA_VERSION = 1
ARCANA_SOURCE_URL = "https://github.com/htunn/arcana"
DEFAULT_MAX_DEPTH = 6
DEFAULT_STALE_AFTER_SEC = 60
DEFAULT_HEADER_READ_BYTES = 4096
SKILL_FRONTMATTER_READ_BYTES = 8192
MAX_NEXT_ACTION_CHARS = 160
MAX_PATH_DISPLAY_CHARS = 200

DEFAULT_EXCLUDED_DIRS: Set[str] = {
    ".git",
    "node_modules",
    ".venv",
    "venv",
    "__pycache__",
    "dist",
    "build",
    "target",
    ".next",
    ".cache",
}

SENSITIVE_DIR_NAMES: Set[str] = {".ssh", ".aws", ".gnupg"}
SENSITIVE_FILE_SUFFIXES: Tuple[str, ...] = (".pem", ".key", ".p12", ".secrets")
COMPANION_SLUGS: Set[str] = {"handoff", "tasks", "test-plan", "review", "deviations"}

SPEC_FILE_RE = re.compile(r"^(SPEC-\d{3,})-(.+)\.md$")
STATUS_LINE_RE = re.compile(r"^- \*\*Status\*\*:\s*(.+?)\s*$", re.M)
PHASE_LINE_RE = re.compile(r"^- \*\*Phase\*\*:\s*(.+?)\s*$", re.M)
PHASE_STATE_LINE_RE = re.compile(r"^- \*\*Phase state\*\*:\s*(.+?)\s*$", re.M)
NEXT_ACTION_RE = re.compile(r"^## Next Action\s*\n(.*?)(?=\n## |\Z)", re.M | re.S)
ANSI_ESCAPE_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
CONTROL_CHARS_RE = re.compile(r"[\x00-\x1f\x7f]")
FRONTMATTER_RE = re.compile(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|\Z)", re.S)
SOURCE_KV_RE = re.compile(r"^\s+source\s*:\s*[\"']?([^\"'\r\n#]+?)[\"']?\s*$")
TOP_KEY_RE = re.compile(r"^([A-Za-z0-9_-]+)\s*:")
SAFE_SKILL_NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")


@dataclasses.dataclass
class ScanStats:
    elapsed_ms: int = 0
    dirs_visited: int = 0
    dirs_excluded: int = 0
    dirs_unreadable: int = 0
    symlinks_skipped: int = 0
    files_inspected: int = 0


def _iso_utc(epoch_sec: float) -> str:
    return dt.datetime.fromtimestamp(epoch_sec, tz=dt.timezone.utc).strftime(
        "%Y-%m-%dT%H:%M:%SZ"
    )


def sanitize_text(value: str, max_len: int) -> str:
    """Strip ANSI/control/newline chars and neutralize delimiter spoofing."""
    cleaned = ANSI_ESCAPE_RE.sub("", value)
    cleaned = cleaned.replace("\r", " ").replace("\n", " ")
    cleaned = CONTROL_CHARS_RE.sub("", cleaned)
    cleaned = cleaned.replace("`", "'").replace("<", "").replace(">", "")
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    if len(cleaned) > max_len:
        return cleaned[: max(0, max_len - 1)].rstrip() + "…"
    return cleaned


def _is_sensitive_name(name: str) -> bool:
    low = name.lower()
    if low == ".env" or low.startswith(".env."):
        return True
    if low in SENSITIVE_DIR_NAMES:
        return True
    if low.endswith(SENSITIVE_FILE_SUFFIXES):
        return True
    if low in {"credentials", "credentials.json", "id_rsa", "id_ed25519"}:
        return True
    return False


def _is_contained(root_real: str, target_real: str) -> bool:
    try:
        return os.path.commonpath([root_real, target_real]) == root_real
    except ValueError:
        return False


def _read_bounded_utf8(path: Path, root_real: str, max_bytes: int) -> Optional[str]:
    try:
        if os.path.islink(str(path)):
            return None
        real = os.path.realpath(str(path))
        if not _is_contained(root_real, real):
            return None
        if not os.path.isfile(real):
            return None
        with open(real, "rb") as fh:
            raw = fh.read(max_bytes)
        return raw.decode("utf-8", errors="replace")
    except OSError:
        return None


def _parse_spec_status(text: Optional[str]) -> str:
    if not text:
        return "Unknown"
    m = STATUS_LINE_RE.search(text)
    if not m:
        return "Unknown"
    return sanitize_text(m.group(1), 64) or "Unknown"


def _parse_handoff_fields(
    text: Optional[str],
) -> Tuple[Optional[str], Optional[str], Optional[str]]:
    if not text:
        return None, None, None
    pm = PHASE_LINE_RE.search(text)
    sm = PHASE_STATE_LINE_RE.search(text)
    nm = NEXT_ACTION_RE.search(text)
    phase = sanitize_text(pm.group(1), 80) if pm else None
    phase_state = sanitize_text(sm.group(1), 40) if sm else None
    next_action: Optional[str] = None
    if nm:
        for line in nm.group(1).splitlines():
            stripped = line.strip()
            if stripped:
                next_action = sanitize_text(stripped, MAX_NEXT_ACTION_CHARS)
                break
    return phase, phase_state, next_action


def discover_specs(
    root: Path,
    max_depth: int = DEFAULT_MAX_DEPTH,
    stale_after_sec: int = DEFAULT_STALE_AFTER_SEC,
    limit: int = 0,
    extra_excludes: Iterable[str] = (),
) -> Tuple[List[Dict[str, Any]], int, List[str], ScanStats]:
    """Recursively discover SPEC-NNN-*.md files and pair colocated handoffs."""
    start = time.monotonic()
    stats = ScanStats()
    warnings: List[str] = []
    excluded = set(DEFAULT_EXCLUDED_DIRS) | {e for e in extra_excludes if e}
    root_real = os.path.realpath(str(root))
    found: List[Tuple[float, str, Dict[str, Any]]] = []
    seen_ids_by_dir: Dict[str, List[str]] = {}

    def on_walk_error(_err: OSError) -> None:
        stats.dirs_unreadable += 1

    for dirpath, dirnames, filenames in os.walk(
        root_real, topdown=True, followlinks=False, onerror=on_walk_error
    ):
        stats.dirs_visited += 1
        rel_dir = os.path.relpath(dirpath, root_real)
        depth = 0 if rel_dir == "." else len(Path(rel_dir).parts)

        kept_dirs: List[str] = []
        for dname in dirnames:
            full_dir = os.path.join(dirpath, dname)
            if dname in excluded or dname in SENSITIVE_DIR_NAMES:
                stats.dirs_excluded += 1
                continue
            if os.path.islink(full_dir):
                stats.symlinks_skipped += 1
                continue
            if depth >= max_depth:
                stats.dirs_excluded += 1
                continue
            kept_dirs.append(dname)
        dirnames[:] = sorted(kept_dirs)

        for fname in sorted(filenames):
            if _is_sensitive_name(fname):
                continue
            m = SPEC_FILE_RE.match(fname)
            if not m:
                continue
            spec_id, slug = m.group(1), m.group(2)
            if slug in COMPANION_SLUGS:
                continue

            spec_path = Path(dirpath) / fname
            if os.path.islink(str(spec_path)):
                stats.symlinks_skipped += 1
                continue
            spec_real = os.path.realpath(str(spec_path))
            if not _is_contained(root_real, spec_real) or not os.path.isfile(spec_real):
                continue

            try:
                spec_stat = os.stat(spec_real)
            except OSError:
                stats.dirs_unreadable += 1
                continue

            stats.files_inspected += 1
            spec_text = _read_bounded_utf8(
                spec_path, root_real, DEFAULT_HEADER_READ_BYTES
            )
            spec_status = _parse_spec_status(spec_text)

            handoff_name = f"{spec_id}-handoff.md"
            handoff_path = Path(dirpath) / handoff_name
            handoff_exists = False
            handoff_mtime_sec: Optional[float] = None
            handoff_mtime_ns: Optional[int] = None
            handoff_phase: Optional[str] = None
            handoff_phase_state: Optional[str] = None
            next_action: Optional[str] = None

            if not os.path.islink(str(handoff_path)):
                handoff_real = os.path.realpath(str(handoff_path))
                if _is_contained(root_real, handoff_real) and os.path.isfile(
                    handoff_real
                ):
                    try:
                        hstat = os.stat(handoff_real)
                        handoff_exists = True
                        handoff_mtime_sec = hstat.st_mtime
                        handoff_mtime_ns = hstat.st_mtime_ns
                        stats.files_inspected += 1
                        htext = _read_bounded_utf8(
                            handoff_path, root_real, DEFAULT_HEADER_READ_BYTES
                        )
                        handoff_phase, handoff_phase_state, next_action = (
                            _parse_handoff_fields(htext)
                        )
                    except OSError:
                        stats.dirs_unreadable += 1
            else:
                stats.symlinks_skipped += 1

            if not handoff_exists:
                handoff_state = "missing"
            elif handoff_mtime_sec is not None and (
                spec_stat.st_mtime - handoff_mtime_sec
            ) > stale_after_sec:
                handoff_state = "stale"
            else:
                handoff_state = "ok"

            rel_spec = Path(os.path.relpath(spec_real, root_real)).as_posix()
            rel_handoff = (
                Path(rel_spec).parent / handoff_name
                if Path(rel_spec).parent != Path(".")
                else Path(handoff_name)
            ).as_posix()

            seen_ids_by_dir.setdefault(rel_dir, []).append(spec_id)
            record: Dict[str, Any] = {
                "spec_id": spec_id,
                "spec_path": rel_spec,
                "spec_status": spec_status,
                "spec_mtime": _iso_utc(spec_stat.st_mtime),
                "spec_mtime_ns": spec_stat.st_mtime_ns,
                "spec_size": spec_stat.st_size,
                "handoff_path": rel_handoff,
                "handoff_exists": handoff_exists,
                "handoff_state": handoff_state,
                "handoff_mtime": _iso_utc(handoff_mtime_sec)
                if handoff_mtime_sec is not None
                else None,
                "handoff_mtime_ns": handoff_mtime_ns,
                "handoff_phase": handoff_phase,
                "handoff_phase_state": handoff_phase_state,
                "next_action": next_action,
            }
            found.append((spec_stat.st_mtime, rel_spec, record))

    for rel_dir, ids in sorted(seen_ids_by_dir.items()):
        seen: Set[str] = set()
        for sid in ids:
            if sid in seen:
                loc = "." if rel_dir == "." else rel_dir
                warnings.append(
                    f"Multiple spec files share {sid} in '{sanitize_text(loc, MAX_PATH_DISPLAY_CHARS)}'"
                )
            seen.add(sid)

    found.sort(key=lambda item: (-item[0], item[1]))
    records = [item[2] for item in found]
    truncated = 0
    if limit and limit > 0 and len(records) > limit:
        truncated = len(records) - limit
        records = records[:limit]

    stats.elapsed_ms = int((time.monotonic() - start) * 1000)
    return records, truncated, warnings, stats


def default_plugin_skills_dir() -> Path:
    script_dir = Path(__file__).resolve().parent
    repo_candidate = script_dir.parent / "copilot" / "skills"
    if repo_candidate.is_dir():
        return repo_candidate
    return script_dir.parent / "skills"


def _extract_metadata_source(skill_md: Path, parent_real: str) -> Optional[str]:
    text = _read_bounded_utf8(skill_md, parent_real, SKILL_FRONTMATTER_READ_BYTES)
    if not text:
        return None
    m = FRONTMATTER_RE.match(text)
    if not m:
        return None
    in_metadata = False
    for line in m.group(1).splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not line.startswith((" ", "\t")):
            km = TOP_KEY_RE.match(line)
            in_metadata = bool(km and km.group(1) == "metadata")
            continue
        if in_metadata:
            sm = SOURCE_KV_RE.match(line)
            if sm:
                return sm.group(1).strip().rstrip("/").lower()
    return None


def _normalized_sha256(path: Path, root_real: str) -> Optional[str]:
    try:
        if os.path.islink(str(path)):
            return None
        real = os.path.realpath(str(path))
        if not _is_contained(root_real, real) or not os.path.isfile(real):
            return None
        raw = Path(real).read_bytes().replace(b"\r\n", b"\n")
        return hashlib.sha256(raw).hexdigest()
    except OSError:
        return None


def detect_duplicate_skills(
    agents_skills_dir: Path,
    plugin_skills_dir: Path,
    prune: bool = False,
    dry_run: bool = False,
) -> Tuple[List[Dict[str, Any]], int, List[str], bool]:
    """Detect (and optionally prune) standalone Arcana skill duplicates."""
    warnings: List[str] = []
    results: List[Dict[str, Any]] = []
    pruned_count = 0
    had_error = False

    if not plugin_skills_dir.is_dir():
        return results, 0, [f"Plugin skills directory not found: {plugin_skills_dir}"], prune
    if not agents_skills_dir.exists() and not os.path.islink(str(agents_skills_dir)):
        return results, 0, warnings, False
    if os.path.islink(str(agents_skills_dir)):
        warnings.append(
            f"Skipping symlinked skills root: {agents_skills_dir}"
        )
        return results, 0, warnings, False

    agents_real = os.path.realpath(str(agents_skills_dir))
    plugin_real = os.path.realpath(str(plugin_skills_dir))

    plugin_names: Set[str] = set()
    try:
        for entry in os.scandir(plugin_real):
            if entry.is_dir(follow_symlinks=False) and (
                Path(entry.path) / "SKILL.md"
            ).is_file():
                plugin_names.add(entry.name)
    except OSError as exc:
        return results, 0, [f"Could not read plugin skills dir: {exc}"], prune

    for name in sorted(plugin_names):
        if "/" in name or ".." in name or "\x00" in name or not SAFE_SKILL_NAME_RE.match(name):
            continue
        candidate = Path(agents_real) / name
        if not candidate.exists() and not os.path.islink(str(candidate)):
            continue

        is_symlink = os.path.islink(str(candidate))
        if is_symlink:
            results.append(
                {
                    "name": name,
                    "path": str(candidate),
                    "is_symlink": True,
                    "provenance": "unknown",
                    "relation": "missing_skill_md",
                    "standalone_mtime": None,
                    "plugin_mtime": None,
                    "pruned": False,
                    "skipped_reason": "symlink_refused",
                }
            )
            continue

        candidate_real = os.path.realpath(str(candidate))
        if (
            os.path.dirname(candidate_real) != agents_real
            or not os.path.isdir(candidate_real)
        ):
            results.append(
                {
                    "name": name,
                    "path": str(candidate),
                    "is_symlink": False,
                    "provenance": "unknown",
                    "relation": "missing_skill_md",
                    "standalone_mtime": None,
                    "plugin_mtime": None,
                    "pruned": False,
                    "skipped_reason": "path_outside_root",
                }
            )
            continue

        standalone_md = Path(candidate_real) / "SKILL.md"
        plugin_md = Path(plugin_real) / name / "SKILL.md"
        standalone_mtime_sec: Optional[float] = None
        plugin_mtime_sec: Optional[float] = None

        try:
            if plugin_md.is_file() and not os.path.islink(str(plugin_md)):
                plugin_mtime_sec = os.stat(str(plugin_md)).st_mtime
        except OSError:
            pass

        provenance = "unknown"
        relation = "missing_skill_md"
        if standalone_md.exists() and not os.path.islink(str(standalone_md)):
            try:
                standalone_mtime_sec = os.stat(str(standalone_md)).st_mtime
            except OSError:
                pass
            source = _extract_metadata_source(standalone_md, candidate_real)
            if source == ARCANA_SOURCE_URL:
                provenance = "arcana"
            shash = _normalized_sha256(standalone_md, candidate_real)
            phash = _normalized_sha256(plugin_md, plugin_real)
            if shash and phash and shash == phash:
                relation = "identical"
            elif (
                standalone_mtime_sec is not None
                and plugin_mtime_sec is not None
                and standalone_mtime_sec < plugin_mtime_sec
            ):
                relation = "stale"
            else:
                relation = "diverged"
        elif os.path.islink(str(standalone_md)):
            relation = "missing_skill_md"

        pruned = False
        skipped_reason: Optional[str] = None
        if prune:
            if provenance != "arcana":
                skipped_reason = "missing_arcana_provenance"
            elif dry_run:
                skipped_reason = "dry_run"
            else:
                try:
                    shutil.rmtree(candidate_real)
                    pruned = True
                    pruned_count += 1
                except OSError as exc:
                    skipped_reason = f"delete_failed:{exc.errno}"
                    warnings.append(f"Failed to remove {candidate_real}: {exc}")
                    had_error = True

        results.append(
            {
                "name": name,
                "path": str(candidate),
                "is_symlink": False,
                "provenance": provenance,
                "relation": relation,
                "standalone_mtime": _iso_utc(standalone_mtime_sec)
                if standalone_mtime_sec is not None
                else None,
                "plugin_mtime": _iso_utc(plugin_mtime_sec)
                if plugin_mtime_sec is not None
                else None,
                "pruned": pruned,
                "skipped_reason": skipped_reason,
            }
        )

    return results, pruned_count, warnings, had_error


def _display_agents_path(raw_path: str) -> str:
    home = str(Path.home())
    if raw_path.startswith(home + os.sep):
        return "~" + raw_path[len(home) :]
    return raw_path


def _print_status_text(
    root: Path,
    records: Sequence[Dict[str, Any]],
    truncated: int,
    warnings: Sequence[str],
    duplicates: Sequence[Dict[str, Any]],
    stats: ScanStats,
    verbose: bool,
) -> None:
    if not records:
        print(f"No specs found under {root}.")
    else:
        for rec in records:
            line = (
                f"{rec['spec_id']}  {rec['spec_path']}  "
                f"[{rec['spec_status']}]  handoff={rec['handoff_state']}"
            )
            if rec["handoff_state"] == "missing":
                line += f"  expected={rec['handoff_path']}"
            elif rec.get("handoff_phase"):
                line += f"  phase={rec['handoff_phase']}"
            print(line)
            if rec.get("next_action"):
                print(f"  next: {rec['next_action']}")
        if truncated > 0:
            print(f"(+{truncated} more)")

    for dup in duplicates:
        disp = sanitize_text(_display_agents_path(dup["path"]), MAX_PATH_DISPLAY_CHARS)
        if dup["is_symlink"]:
            print(
                f"WARNING: Shadowed skill symlink in {disp} (skipped; symlink refused)",
                file=sys.stderr,
            )
        elif dup["provenance"] != "arcana":
            print(
                f"WARNING: Name collision in {disp} ({dup['relation']}; provenance unverified)",
                file=sys.stderr,
            )
        else:
            print(
                f"WARNING: Shadowed Arcana skill '{dup['name']}' at {disp} ({dup['relation']}). "
                "Run ./install-antigravity.sh --prune-agents-skills to remove Arcana duplicates.",
                file=sys.stderr,
            )

    for w in warnings:
        print(f"WARNING: {w}", file=sys.stderr)

    if verbose:
        print(
            f"[verbose] elapsed={stats.elapsed_ms}ms dirs={stats.dirs_visited} "
            f"excluded={stats.dirs_excluded} unreadable={stats.dirs_unreadable} "
            f"symlinks_skipped={stats.symlinks_skipped} files={stats.files_inspected} "
            f"duplicates={len(duplicates)}",
            file=sys.stderr,
        )


def _print_duplicates_text(
    records: Sequence[Dict[str, Any]],
    pruned_count: int,
    warnings: Sequence[str],
    prune: bool,
    dry_run: bool,
) -> None:
    if prune:
        for rec in records:
            disp = sanitize_text(_display_agents_path(rec["path"]), MAX_PATH_DISPLAY_CHARS)
            if rec["pruned"]:
                print(f"  pruned     {disp} ({rec['relation']})")
            elif rec["skipped_reason"] == "dry_run":
                print(f"  would-prune {disp} ({rec['relation']})")
            elif rec["skipped_reason"] == "symlink_refused":
                print(
                    f"WARNING: Refused to prune symlink {disp}; remove manually if desired.",
                    file=sys.stderr,
                )
            elif rec["skipped_reason"] == "missing_arcana_provenance":
                print(
                    f"WARNING: Skipped unrecognized name collision {disp} "
                    "(missing Arcana metadata.source provenance).",
                    file=sys.stderr,
                )
        if dry_run:
            would = sum(1 for r in records if r["skipped_reason"] == "dry_run")
            print(f"Dry run: would prune {would} duplicate Arcana skill(s) from ~/.agents/skills.")
        else:
            print(f"Pruned {pruned_count} duplicate Arcana skill(s) from ~/.agents/skills.")
    elif records:
        for rec in records:
            disp = sanitize_text(_display_agents_path(rec["path"]), MAX_PATH_DISPLAY_CHARS)
            if rec["is_symlink"]:
                status_label = "symlink/shadowing"
            elif rec["provenance"] != "arcana":
                status_label = f"{rec['relation']}/unverified-name-collision"
            else:
                status_label = f"{rec['relation']}/shadowing"
            print(
                f"WARNING: Duplicate skill '{rec['name']}' at {disp} ({status_label}).",
                file=sys.stderr,
            )
        print(
            "WARNING: Run ./install-antigravity.sh --prune-agents-skills to remove "
            "Arcana-managed duplicates from ~/.agents/skills/ (unrecognized collisions and "
            "symlinks are never deleted).",
            file=sys.stderr,
        )

    for w in warnings:
        print(f"WARNING: {w}", file=sys.stderr)


def _strip_internal_fields(records: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
    public: List[Dict[str, Any]] = []
    for rec in records:
        public.append(
            {
                k: v
                for k, v in rec.items()
                if k not in ("spec_mtime_ns", "spec_size", "handoff_mtime_ns")
            }
        )
    return public


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Discover Arcana specs/handoffs and inspect duplicate standalone skills."
    )
    sub = parser.add_subparsers(dest="command")

    st = sub.add_parser("status", help="List specs and colocated handoff status")
    st.add_argument("--root", default=".", help="Workspace root directory to scan")
    st.add_argument("--json", action="store_true", help="Emit JSON output")
    st.add_argument(
        "--max-depth", type=int, default=DEFAULT_MAX_DEPTH, help="Max directory depth"
    )
    st.add_argument(
        "--stale-after",
        type=int,
        default=DEFAULT_STALE_AFTER_SEC,
        help="Seconds after which a newer spec marks its handoff stale",
    )
    st.add_argument(
        "--limit", type=int, default=0, help="Max specs to output (0 = unlimited)"
    )
    st.add_argument(
        "--exclude",
        action="append",
        default=[],
        help="Additional directory name to exclude (repeatable)",
    )
    st.add_argument(
        "--check-duplicates",
        action="store_true",
        help="Also inspect ~/.agents/skills/ for shadowed Arcana skills",
    )
    st.add_argument(
        "--agents-skills-dir",
        default=str(Path.home() / ".agents" / "skills"),
        help="Path to standalone skills directory",
    )
    st.add_argument(
        "--plugin-skills-dir",
        default=None,
        help="Path to Arcana plugin skills directory",
    )
    st.add_argument("--verbose", action="store_true", help="Log scan stats to stderr")

    dp = sub.add_parser(
        "duplicates", help="Detect or prune duplicate Arcana skills in ~/.agents/skills"
    )
    dp.add_argument(
        "--agents-skills-dir",
        default=str(Path.home() / ".agents" / "skills"),
        help="Path to standalone skills directory",
    )
    dp.add_argument(
        "--plugin-skills-dir",
        default=None,
        help="Path to Arcana plugin skills directory",
    )
    dp.add_argument(
        "--prune",
        action="store_true",
        help="Delete only non-symlink Arcana-provenance-verified duplicates",
    )
    dp.add_argument(
        "--dry-run",
        action="store_true",
        help="With --prune, report what would be removed without deleting",
    )
    dp.add_argument("--json", action="store_true", help="Emit JSON output")
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    raw_args = list(sys.argv[1:] if argv is None else argv)
    known_commands = {"status", "duplicates", "-h", "--help"}
    if not raw_args or raw_args[0] not in known_commands:
        raw_args = ["status"] + raw_args

    parser = build_parser()
    args = parser.parse_args(raw_args)

    if args.command == "duplicates":
        agents_dir = Path(args.agents_skills_dir).expanduser()
        plugin_dir = (
            Path(args.plugin_skills_dir).expanduser()
            if args.plugin_skills_dir
            else default_plugin_skills_dir()
        )
        dups, pruned_count, warnings, had_error = detect_duplicate_skills(
            agents_dir, plugin_dir, prune=args.prune, dry_run=args.dry_run
        )
        if args.json:
            payload = {
                "schema_version": SCHEMA_VERSION,
                "agents_skills_dir": str(agents_dir),
                "plugin_skills_dir": str(plugin_dir),
                "prune_requested": bool(args.prune),
                "dry_run": bool(args.dry_run),
                "duplicates": dups,
                "pruned_count": pruned_count,
                "warnings": warnings,
            }
            print(json.dumps(payload, indent=2))
        else:
            _print_duplicates_text(
                dups, pruned_count, warnings, prune=args.prune, dry_run=args.dry_run
            )
        return 1 if had_error else 0

    root = Path(args.root).expanduser()
    if not root.exists() or not root.is_dir():
        print(f"ERROR: --root is not a directory: {root}", file=sys.stderr)
        return 2

    records, truncated, warnings, stats = discover_specs(
        root,
        max_depth=max(0, args.max_depth),
        stale_after_sec=max(0, args.stale_after),
        limit=max(0, args.limit),
        extra_excludes=args.exclude,
    )
    duplicates: List[Dict[str, Any]] = []
    if args.check_duplicates:
        agents_dir = Path(args.agents_skills_dir).expanduser()
        plugin_dir = (
            Path(args.plugin_skills_dir).expanduser()
            if args.plugin_skills_dir
            else default_plugin_skills_dir()
        )
        duplicates, _pruned, dup_warnings, _err = detect_duplicate_skills(
            agents_dir, plugin_dir, prune=False
        )
        warnings.extend(dup_warnings)

    if args.json:
        payload = {
            "schema_version": SCHEMA_VERSION,
            "root": os.path.realpath(str(root)),
            "total_specs": len(records) + truncated,
            "truncated": truncated,
            "specs": _strip_internal_fields(records),
            "duplicates": duplicates,
            "warnings": warnings,
        }
        print(json.dumps(payload, indent=2))
    else:
        _print_status_text(
            root, records, truncated, warnings, duplicates, stats, args.verbose
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
