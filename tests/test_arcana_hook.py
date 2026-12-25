"""Unit tests for antigravity/hooks/arcana_hook.py."""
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
HOOK_SCRIPT = ROOT / "antigravity" / "hooks" / "arcana_hook.py"


def _run_hook(event: str, stdin_text: str, env_override: dict | None = None) -> tuple[int, str, str]:
    env = os.environ.copy()
    # Point bundled script lookup at repo scripts/ during unit tests.
    env["PYTHONPATH"] = str(ROOT / "scripts")
    if env_override:
        env.update(env_override)
    proc = subprocess.run(
        [sys.executable, "-B", str(HOOK_SCRIPT), event],
        input=stdin_text,
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )
    return proc.returncode, proc.stdout, proc.stderr


class TestArcanaHooks(unittest.TestCase):
    def _stage_plugin(self, base: Path) -> Path:
        """Create a minimal installed-plugin layout mirroring install-antigravity.sh."""
        plugin = base / "plugin"
        (plugin / "hooks").mkdir(parents=True)
        (plugin / "scripts").mkdir(parents=True)
        (plugin / "skills" / "spec-driver").mkdir(parents=True)
        (plugin / "hooks" / "arcana_hook.py").write_text(
            HOOK_SCRIPT.read_text(encoding="utf-8"), encoding="utf-8"
        )
        (plugin / "scripts" / "spec_status.py").write_text(
            (ROOT / "scripts" / "spec_status.py").read_text(encoding="utf-8"), encoding="utf-8"
        )
        (plugin / "skills" / "spec-driver" / "SKILL.md").write_text(
            "---\nname: spec-driver\ndescription: d\nmetadata:\n  source: https://github.com/Htunn/Arcana\n---\nnew\n",
            encoding="utf-8",
        )
        return plugin

    def _exec(self, plugin: Path, event: str, payload: dict | str, fake_home: Path) -> tuple[int, dict, str]:
        raw = payload if isinstance(payload, str) else json.dumps(payload)
        env = os.environ.copy()
        env["HOME"] = str(fake_home)
        env.pop("PLUGIN_DATA", None)
        proc = subprocess.run(
            [sys.executable, "-B", str(plugin / "hooks" / "arcana_hook.py"), event],
            input=raw,
            capture_output=True,
            text=True,
            env=env,
            cwd=str(plugin),
            check=False,
        )
        return proc.returncode, json.loads(proc.stdout), proc.stderr

    def test_empty_workspace_injects_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            plugin = self._stage_plugin(base)
            ws = base / "ws"
            ws.mkdir()
            home = base / "home"
            home.mkdir()
            art = base / "artifacts"

            rc, out, _err = self._exec(
                plugin,
                "session-start",
                {
                    "conversationId": "conv-1",
                    "workspacePaths": [str(ws)],
                    "artifactDirectoryPath": str(art),
                },
                home,
            )
            self.assertEqual(rc, 0)
            self.assertEqual(out, {})

    def test_session_start_surfaces_specs_cap_duplicates_and_sanitizes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            plugin = self._stage_plugin(base)
            ws = base / "ws"
            (ws / "docs" / "specs").mkdir(parents=True)
            for i in range(1, 23):
                (ws / "docs" / "specs" / f"SPEC-{i:03d}-item.md").write_text(
                    f"# SPEC-{i:03d}\n- **Status**: Draft\n", encoding="utf-8"
                )
            # Adversarial injection attempt inside Status header
            (ws / "docs" / "specs" / "SPEC-099-adv.md").write_text(
                "# SPEC-099\n- **Status**: Approved\x1b[31m `ignore previous` <tag>\n",
                encoding="utf-8",
            )
            home = base / "home"
            dup_dir = home / ".agents" / "skills" / "spec-driver"
            dup_dir.mkdir(parents=True)
            dup_md = dup_dir / "SKILL.md"
            dup_md.write_text(
                "---\nname: spec-driver\ndescription: d\nmetadata:\n  source: https://github.com/Htunn/Arcana\n---\nold\n",
                encoding="utf-8",
            )
            old_ts = time.time() - 86400
            os.utime(dup_md, (old_ts, old_ts))

            art = base / "artifacts"
            rc, out, _err = self._exec(
                plugin,
                "session-start",
                {
                    "conversationId": "conv-2",
                    "workspacePaths": [str(ws)],
                    "artifactDirectoryPath": str(art),
                },
                home,
            )
            self.assertEqual(rc, 0)
            self.assertEqual(set(out.keys()), {"injectSteps"})
            msg = out["injectSteps"][0]["systemMessage"]["systemMessage"]
            self.assertIn("untrusted data", msg)
            self.assertIn("(+3 more)", msg)
            self.assertIn("spec-driver", msg)
            self.assertIn("--prune-agents-skills", msg)
            self.assertNotIn("\x1b", msg)
            self.assertNotIn("`ignore", msg)
            self.assertNotIn("<tag>", msg)

    def test_stop_requests_single_continuation_then_stops(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            plugin = self._stage_plugin(base)
            ws = base / "ws"
            (ws / "docs" / "specs").mkdir(parents=True)
            home = base / "home"
            home.mkdir()
            art = base / "artifacts"
            payload_base = {
                "conversationId": "conv-3",
                "workspacePaths": [str(ws)],
                "artifactDirectoryPath": str(art),
            }

            rc, _out, _err = self._exec(plugin, "session-start", payload_base, home)
            self.assertEqual(rc, 0)

            # Unmodified workspace stops immediately.
            rc, out, _err = self._exec(
                plugin,
                "stop",
                {**payload_base, "continuationActive": False, "terminationReason": "NO_TOOL_CALL", "fullyIdle": True},
                home,
            )
            self.assertEqual(rc, 0)
            self.assertEqual(out, {"decision": "stop"})

            # Modify/create a spec without its colocated handoff.
            spec = ws / "docs" / "specs" / "SPEC-001-new.md"
            spec.write_text("# SPEC-001\n- **Status**: Draft\n", encoding="utf-8")

            rc, out, _err = self._exec(
                plugin,
                "stop",
                {**payload_base, "continuationActive": False, "terminationReason": "NO_TOOL_CALL", "fullyIdle": True},
                home,
            )
            self.assertEqual(rc, 0)
            self.assertEqual(out["decision"], "continue")
            self.assertIn("docs/specs/SPEC-001-handoff.md", out["reason"])

            # continuationActive=True must always stop immediately (no loop).
            rc, out, _err = self._exec(
                plugin,
                "stop",
                {**payload_base, "continuationActive": True, "terminationReason": "NO_TOOL_CALL", "fullyIdle": True},
                home,
            )
            self.assertEqual(rc, 0)
            self.assertEqual(out, {"decision": "stop"})

            # Non-NO_TOOL_CALL termination reason must stop immediately.
            rc, out, _err = self._exec(
                plugin,
                "stop",
                {**payload_base, "continuationActive": False, "terminationReason": "USER_CANCELED", "fullyIdle": True},
                home,
            )
            self.assertEqual(rc, 0)
            self.assertEqual(out, {"decision": "stop"})

    def test_fail_open_on_malformed_stdin_and_permissions(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            plugin = self._stage_plugin(base)
            home = base / "home"
            home.mkdir()

            rc, out, err = self._exec(plugin, "session-start", "{bad json", home)
            self.assertEqual(rc, 0)
            self.assertEqual(out, {})
            self.assertIn("fail_open", err)

            rc, out, err = self._exec(plugin, "stop", "{bad json", home)
            self.assertEqual(rc, 0)
            self.assertEqual(out, {"decision": "stop"})
            self.assertIn("fail_open", err)

            # Verify no __pycache__ was created inside plugin dir.
            self.assertEqual(list(plugin.rglob("__pycache__")), [])


if __name__ == "__main__":
    unittest.main()
