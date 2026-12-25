"""Unit tests for scripts/spec_status.py."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import spec_status  # noqa: E402


def _write_skill(base: Path, name: str, source: str | None, body: str = "# Skill\n") -> Path:
    d = base / name
    d.mkdir(parents=True, exist_ok=True)
    fm = [f"name: {name}", "description: test skill"]
    if source is not None:
        fm.append("metadata:")
        fm.append(f"  source: {source}")
    content = "---\n" + "\n".join(fm) + "\n---\n" + body
    md = d / "SKILL.md"
    md.write_text(content, encoding="utf-8")
    return md


class TestSpecDiscovery(unittest.TestCase):
    def test_discovers_nested_and_gitignored_specs(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / ".gitignore").write_text("docs/\n", encoding="utf-8")
            (root / "specs").mkdir()
            (root / "docs" / "specs").mkdir(parents=True)
            (root / "specs" / "SPEC-001-alpha.md").write_text(
                "# SPEC-001\n- **Status**: Approved\n", encoding="utf-8"
            )
            (root / "docs" / "specs" / "SPEC-002-beta.md").write_text(
                "# SPEC-002\n- **Status**: Review\n", encoding="utf-8"
            )
            # Companion files must not appear as standalone specs.
            (root / "docs" / "specs" / "SPEC-002-tasks.md").write_text("# Tasks\n", encoding="utf-8")
            (root / "docs" / "specs" / "SPEC-002-review.md").write_text("# Review\n", encoding="utf-8")
            # Excluded directories must be skipped.
            (root / "node_modules" / "pkg").mkdir(parents=True)
            (root / "node_modules" / "pkg" / "SPEC-999-fixture.md").write_text(
                "# SPEC-999\n- **Status**: Draft\n", encoding="utf-8"
            )
            (root / ".git").mkdir()
            (root / ".git" / "SPEC-998-internal.md").write_text(
                "# SPEC-998\n- **Status**: Draft\n", encoding="utf-8"
            )

            records, truncated, warnings, _stats = spec_status.discover_specs(root)
            ids = {r["spec_id"] for r in records}
            self.assertEqual(ids, {"SPEC-001", "SPEC-002"})
            self.assertEqual(truncated, 0)
            self.assertEqual(warnings, [])

    def test_colocated_pairing_ok_missing_stale(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            sdir = root / "docs" / "specs"
            sdir.mkdir(parents=True)

            # ok pair
            spec1 = sdir / "SPEC-001-ok.md"
            h1 = sdir / "SPEC-001-handoff.md"
            spec1.write_text("# SPEC-001\n- **Status**: Approved\n", encoding="utf-8")
            h1.write_text(
                "# Handoff\n- **Phase**: 5 — Implementation\n- **Phase state**: In progress\n\n"
                "## Next Action\nFinish backend endpoint.\n",
                encoding="utf-8",
            )
            now = time.time()
            os.utime(spec1, (now, now))
            os.utime(h1, (now, now))

            # missing pair
            spec2 = sdir / "SPEC-002-missing.md"
            spec2.write_text("# SPEC-002\n- **Status**: Draft\n", encoding="utf-8")

            # stale pair (> 60s newer)
            spec3 = sdir / "SPEC-003-stale.md"
            h3 = sdir / "SPEC-003-handoff.md"
            spec3.write_text("# SPEC-003\n- **Status**: Review\n", encoding="utf-8")
            h3.write_text("# Handoff\n## Next Action\nOld action.\n", encoding="utf-8")
            os.utime(h3, (now - 120, now - 120))
            os.utime(spec3, (now, now))

            records, _trunc, _warns, _stats = spec_status.discover_specs(root)
            by_id = {r["spec_id"]: r for r in records}
            self.assertEqual(by_id["SPEC-001"]["handoff_state"], "ok")
            self.assertEqual(by_id["SPEC-001"]["next_action"], "Finish backend endpoint.")
            self.assertEqual(by_id["SPEC-002"]["handoff_state"], "missing")
            self.assertEqual(by_id["SPEC-002"]["handoff_path"], "docs/specs/SPEC-002-handoff.md")
            self.assertEqual(by_id["SPEC-003"]["handoff_state"], "stale")

    def test_symlink_escape_and_sensitive_files_skipped(self) -> None:
        with tempfile.TemporaryDirectory() as outer, tempfile.TemporaryDirectory() as td:
            outside = Path(outer) / "SPEC-777-secret.md"
            outside.write_text("# SPEC-777\n- **Status**: Approved\n", encoding="utf-8")

            root = Path(td)
            (root / "specs").mkdir()
            os.symlink(str(outer), str(root / "specs" / "escape_dir"))
            os.symlink(str(outside), str(root / "specs" / "SPEC-777-link.md"))
            (root / ".env").write_text("SECRET=should_never_be_read\n", encoding="utf-8")

            records, _trunc, _warns, stats = spec_status.discover_specs(root)
            self.assertEqual(records, [])
            self.assertGreaterEqual(stats.symlinks_skipped, 2)

    def test_empty_workspace_cli_exit_zero(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            proc = subprocess.run(
                [sys.executable, "-B", str(ROOT / "scripts" / "spec_status.py"), "--root", td],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0)
            self.assertIn("No specs found", proc.stdout)

    def test_max_depth_cap(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            deep = root / "a" / "b" / "c" / "d" / "e" / "f" / "g"
            deep.mkdir(parents=True)
            (deep / "SPEC-100-too-deep.md").write_text("# SPEC-100\n- **Status**: Draft\n", encoding="utf-8")
            shallow = root / "a" / "b"
            (shallow / "SPEC-101-ok.md").write_text("# SPEC-101\n- **Status**: Draft\n", encoding="utf-8")

            records, _trunc, _warns, _stats = spec_status.discover_specs(root, max_depth=6)
            self.assertEqual([r["spec_id"] for r in records], ["SPEC-101"])

    def test_latency_budget_10k_files(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            # Create 100 dirs x 100 files = 10,000 files
            for i in range(100):
                d = root / f"pkg_{i // 10}" / f"mod_{i % 10}"
                d.mkdir(parents=True, exist_ok=True)
                for j in range(100):
                    (d / f"file_{j}.ts").write_bytes(b"")
            (root / "docs" / "specs").mkdir(parents=True)
            (root / "docs" / "specs" / "SPEC-001-perf.md").write_text(
                "# SPEC-001\n- **Status**: Approved\n", encoding="utf-8"
            )
            start = time.monotonic()
            records, _trunc, _warns, _stats = spec_status.discover_specs(root)
            elapsed = time.monotonic() - start
            self.assertEqual(len(records), 1)
            self.assertLess(elapsed, 2.0, f"10k-file scan took {elapsed:.2f}s (> 2.0s)")


class TestDuplicateSkills(unittest.TestCase):
    def test_detect_warn_and_opt_in_prune_with_provenance(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            plugin_skills = base / "plugin" / "skills"
            agents_skills = base / "agents" / "skills"
            target_dir = base / "outside_target"
            target_dir.mkdir(parents=True)
            (target_dir / "SKILL.md").write_text("do not delete\n", encoding="utf-8")

            _write_skill(plugin_skills, "spec-driver", "https://github.com/Htunn/Arcana", "new\n")
            _write_skill(plugin_skills, "code-reviewer", "https://github.com/Htunn/Arcana", "new\n")
            _write_skill(plugin_skills, "qa-engineer", "https://github.com/Htunn/Arcana", "new\n")

            # Stale Arcana duplicate (should be warned, then pruned)
            old_sd = _write_skill(agents_skills, "spec-driver", "https://github.com/Htunn/Arcana", "old\n")
            now = time.time()
            os.utime(old_sd, (now - 86400, now - 86400))

            # Name collision with no Arcana provenance (must NOT be pruned)
            _write_skill(agents_skills, "code-reviewer", "https://example.com/custom", "custom\n")

            # Symlinked skill directory (must NOT be pruned or followed)
            os.symlink(str(target_dir), str(agents_skills / "qa-engineer"))

            # Unrelated custom skill (must NOT be reported or pruned)
            _write_skill(agents_skills, "my-custom-skill", None, "mine\n")

            # Non-pruning check
            dups, pruned, _warns, had_error = spec_status.detect_duplicate_skills(
                agents_skills, plugin_skills, prune=False
            )
            self.assertFalse(had_error)
            self.assertEqual(pruned, 0)
            self.assertEqual({d["name"] for d in dups}, {"spec-driver", "code-reviewer", "qa-engineer"})
            by_name = {d["name"]: d for d in dups}
            self.assertEqual(by_name["spec-driver"]["provenance"], "arcana")
            self.assertEqual(by_name["spec-driver"]["relation"], "stale")
            self.assertEqual(by_name["code-reviewer"]["provenance"], "unknown")
            self.assertTrue(by_name["qa-engineer"]["is_symlink"])
            self.assertTrue((agents_skills / "spec-driver").exists())

            # Pruning check
            dups2, pruned2, _warns2, had_error2 = spec_status.detect_duplicate_skills(
                agents_skills, plugin_skills, prune=True
            )
            self.assertFalse(had_error2)
            self.assertEqual(pruned2, 1)
            self.assertFalse((agents_skills / "spec-driver").exists())
            self.assertTrue((agents_skills / "code-reviewer").exists())
            self.assertTrue(os.path.islink(str(agents_skills / "qa-engineer")))
            self.assertTrue((target_dir / "SKILL.md").exists())
            self.assertTrue((agents_skills / "my-custom-skill").exists())
            by_name2 = {d["name"]: d for d in dups2}
            self.assertTrue(by_name2["spec-driver"]["pruned"])
            self.assertEqual(by_name2["code-reviewer"]["skipped_reason"], "missing_arcana_provenance")
            self.assertEqual(by_name2["qa-engineer"]["skipped_reason"], "symlink_refused")

    def test_json_output_schema(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "specs").mkdir()
            (root / "specs" / "SPEC-001-demo.md").write_text(
                "# SPEC-001\n- **Status**: Draft\n", encoding="utf-8"
            )
            proc = subprocess.run(
                [sys.executable, "-B", str(ROOT / "scripts" / "spec_status.py"), "status", "--root", td, "--json"],
                capture_output=True,
                text=True,
                check=True,
            )
            data = json.loads(proc.stdout)
            self.assertEqual(data["schema_version"], 1)
            self.assertEqual(data["total_specs"], 1)
            self.assertEqual(data["specs"][0]["handoff_state"], "missing")


if __name__ == "__main__":
    unittest.main()
