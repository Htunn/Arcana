#!/usr/bin/env python3
"""Generate Antigravity custom agent definitions from agents/*.md.

Usage:
  python3 scripts/sync_antigravity.py          # write antigravity/agents/*.md
  python3 scripts/sync_antigravity.py --check  # fail if generated files drift
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "agents"
OUT_DIR = ROOT / "antigravity" / "agents"

# Maps Claude Code frontmatter tool names to verified Antigravity built-in tool names.
# Grep/Glob run via run_command; WebFetch and TodoWrite have no dedicated built-in equivalents.
TOOL_MAP: dict[str, list[str]] = {
    "Read": ["read_file"],
    "Write": ["write_file"],
    "Edit": ["edit_file"],
    "Bash": ["run_command"],
    "Grep": ["run_command"],
    "Glob": ["run_command"],
    "WebSearch": ["search_web"],
    "WebFetch": [],
    "TodoWrite": [],
    "Agent": ["invoke_subagent", "send_message"],
}

ALLOWED_ANTIGRAVITY_TOOLS = {
    "read_file",
    "write_file",
    "edit_file",
    "run_command",
    "search_web",
    "invoke_subagent",
    "send_message",
    "ask_question",
}

# Explicit, audited body replacements for Claude Code-specific phrasing.
BODY_REPLACEMENTS: list[tuple[str, str]] = [
    (
        "Spawn three architect agents simultaneously using the Agent tool:",
        "Spawn three architect agents simultaneously using `invoke_subagent`:",
    ),
    (
        "Plan with TodoWrite.",
        "Plan the tasks first.",
    ),
    (
        "use Read, Grep, and Glob to load the relevant files.",
        "use `read_file` and `run_command` to load the relevant files.",
    ),
]

# Roles that may be selected directly as a primary agent in Antigravity.
MAIN_AGENTS = {"spec-driver"}

# Roles that ask structured clarifying/approval questions to the user.
INTERACTIVE_AGENTS = {"spec-driver"}


def parse_agent(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    if not m:
        raise ValueError(f"{path.relative_to(ROOT)}: missing YAML front-matter")
    fm = yaml.safe_load(m.group(1))
    if not isinstance(fm, dict):
        raise ValueError(f"{path.relative_to(ROOT)}: front-matter must be a mapping")
    return fm, m.group(2)


def map_tools(role: str, raw_tools: object) -> list[str]:
    if isinstance(raw_tools, str):
        names = [t.strip() for t in raw_tools.split(",") if t.strip()]
    elif isinstance(raw_tools, list):
        names = [str(t).strip() for t in raw_tools if str(t).strip()]
    else:
        raise ValueError(f"agents/{role}.md: invalid 'tools' value: {raw_tools!r}")

    mapped: list[str] = []
    seen: set[str] = set()

    def add(tool: str) -> None:
        if tool not in seen:
            seen.add(tool)
            mapped.append(tool)

    for name in names:
        if name not in TOOL_MAP:
            raise ValueError(
                f"agents/{role}.md: unmapped tool '{name}'; update TOOL_MAP in scripts/sync_antigravity.py"
            )
        for target in TOOL_MAP[name]:
            add(target)

    if role in INTERACTIVE_AGENTS:
        add("ask_question")

    # Every subagent needs send_message to reply/report back to its parent agent.
    add("send_message")
    return mapped


def transform_body(body: str, counts: dict[str, int] | None = None) -> str:
    result = body
    for old, new in BODY_REPLACEMENTS:
        occurrences = result.count(old)
        if counts is not None:
            counts[old] = counts.get(old, 0) + occurrences
        result = result.replace(old, new)
    return result


def render_agent(path: Path, counts: dict[str, int] | None = None) -> str:
    fm, body = parse_agent(path)
    role = path.stem
    if fm.get("name") != role:
        raise ValueError(
            f"{path.relative_to(ROOT)}: name '{fm.get('name')}' does not match file name"
        )
    out_fm = {
        "name": role,
        "description": str(fm["description"]),
        "model": str(fm.get("model", "inherit")),
        "subagent": True,
        "mainAgent": role in MAIN_AGENTS,
        "commandExecutionPolicy": "sandbox",
        "tools": map_tools(role, fm.get("tools", "")),
    }
    header = yaml.safe_dump(
        out_fm,
        sort_keys=False,
        allow_unicode=True,
        width=1000,
    ).strip()
    return f"---\n{header}\n---\n{transform_body(body, counts)}"


def expected_outputs() -> dict[str, str]:
    outputs: dict[str, str] = {}
    counts: dict[str, int] = {}
    for src in sorted(SRC_DIR.glob("*.md")):
        outputs[src.name] = render_agent(src, counts)
    unused = [old for old, _ in BODY_REPLACEMENTS if counts.get(old, 0) == 0]
    if unused:
        raise ValueError(
            "BODY_REPLACEMENTS matched 0 files in agents/: "
            + ", ".join(repr(u) for u in unused)
        )
    return outputs


def check_drift() -> list[str]:
    issues: list[str] = []
    expected = expected_outputs()
    existing = {p.name: p for p in sorted(OUT_DIR.glob("*.md"))} if OUT_DIR.exists() else {}

    for name, content in expected.items():
        path = existing.get(name)
        if path is None:
            issues.append(f"antigravity/agents/{name}: missing (run python3 scripts/sync_antigravity.py)")
            continue
        actual = path.read_text(encoding="utf-8")
        if actual != content:
            issues.append(f"antigravity/agents/{name}: out of sync with agents/{name} (run python3 scripts/sync_antigravity.py)")

    for name in sorted(set(existing) - set(expected)):
        issues.append(f"antigravity/agents/{name}: stale file with no matching agents/{name} (run python3 scripts/sync_antigravity.py)")

    return issues


def sync_all() -> int:
    expected = expected_outputs()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, content in expected.items():
        dest = OUT_DIR / name
        if not dest.exists() or dest.read_text(encoding="utf-8") != content:
            dest.write_text(content, encoding="utf-8")
    for path in sorted(OUT_DIR.glob("*.md")):
        if path.name not in expected:
            path.unlink()
    return len(expected)


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync Antigravity agents from agents/*.md")
    parser.add_argument(
        "--check",
        action="store_true",
        help="verify antigravity/agents/*.md match agents/*.md without writing",
    )
    args = parser.parse_args()

    if args.check:
        issues = check_drift()
        if issues:
            for issue in issues:
                print(f"ERROR: {issue}", file=sys.stderr)
            return 1
        print(f"ok: {len(list(OUT_DIR.glob('*.md')))} antigravity agents in sync")
        return 0

    count = sync_all()
    print(f"synced {count} antigravity agents to {OUT_DIR.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
