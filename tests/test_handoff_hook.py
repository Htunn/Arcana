"""Unit tests for scripts/handoff_hook.py (Claude Code and GitHub Copilot)."""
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
HOOK_SCRIPT = ROOT / "scripts" / "handoff_hook.py"


def _run_hook(
    host: str,
    event: str,
    payload: dict | str,
    state_dir: Path,
    fake_home: Path,
) -> tuple[int, str, str]:
    raw = payload if isinstance(payload, str) else json.dumps(payload)
    env = os.environ.copy()
    env["ARCANA_HOOK_STATE_DIR"] = str(state_dir)
    env["HOME"] = str(fake_home)
    proc = subprocess.run(
        [sys.executable, "-B", str(HOOK_SCRIPT), "--host", host, event],
        input=raw,
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )
    return proc.returncode, proc.stdout, proc.stderr


class TestClaudeCodeHandoffHook(unittest.TestCase):
    def test_session_start_and_stop_single_pass(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            ws = base / "ws"
            (ws / "docs" / "specs").mkdir(parents=True)
            state_dir = base / "state"
            home = base / "home"
            home.mkdir()

            base_payload = {"session_id": "claude-s1", "cwd": str(ws)}

            # Clean workspace emits nothing on SessionStart
            rc, out, _err = _run_hook("claude", "session-start", base_payload, state_dir, home)
            self.assertEqual(rc, 0)
            self.assertEqual(out, "")

            # No touched spec -> Stop allows exit (empty stdout)
            rc, out, _err = _run_hook(
                "claude", "stop", {**base_payload, "stop_hook_active": False}, state_dir, home
            )
            self.assertEqual(rc, 0)
            self.assertEqual(out, "")

            # Create a spec under gitignored docs/specs without handoff
            (ws / ".gitignore").write_text("docs/\n", encoding="utf-8")
            (ws / "docs" / "specs" / "SPEC-001-api.md").write_text(
                "# SPEC-001\n- **Status**: Approved\n", encoding="utf-8"
            )

            # Stop blocks once with JSON decision=block
            rc, out, _err = _run_hook(
                "claude", "stop", {**base_payload, "stop_hook_active": False}, state_dir, home
            )
            self.assertEqual(rc, 0)
            data = json.loads(out)
            self.assertEqual(data["decision"], "block")
            self.assertIn("docs/specs/SPEC-001-handoff.md", data["reason"])

            # stop_hook_active=True allows exit immediately (no loop)
            rc, out, _err = _run_hook(
                "claude", "stop", {**base_payload, "stop_hook_active": True}, state_dir, home
            )
            self.assertEqual(rc, 0)
            self.assertEqual(out, "")

            # Creating colocated handoff allows exit even with stop_hook_active=False
            (ws / "docs" / "specs" / "SPEC-001-handoff.md").write_text(
                "# Handoff\n- **Phase**: 5\n\n## Next Action\nContinue.\n",
                encoding="utf-8",
            )
            rc, out, _err = _run_hook(
                "claude", "stop", {**base_payload, "stop_hook_active": False}, state_dir, home
            )
            self.assertEqual(rc, 0)
            self.assertEqual(out, "")

            # Subsequent SessionStart prints plain-text context to stdout
            rc, out, _err = _run_hook("claude", "session-start", base_payload, state_dir, home)
            self.assertEqual(rc, 0)
            self.assertIn("SPEC-001", out)
            self.assertIn("untrusted data", out)

    def test_fail_open_on_malformed_stdin(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            rc, out, err = _run_hook(
                "claude", "stop", "{not valid json", base / "state", base / "home"
            )
            self.assertEqual(rc, 0)
            self.assertEqual(out, "")
            self.assertIn("fail_open", err)


class TestCopilotHandoffHook(unittest.TestCase):
    def test_session_start_json_stop_block_and_stale_skill_warning(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            ws = base / "ws"
            (ws / "docs" / "specs").mkdir(parents=True)
            state_dir = base / "state"
            home = base / "home"

            # Seed matching ~/.copilot/skills/spec-driver and stale ~/.agents/skills/spec-driver
            cop_sd = home / ".copilot" / "skills" / "spec-driver"
            cop_sd.mkdir(parents=True)
            cop_md = cop_sd / "SKILL.md"
            cop_md.write_text(
                "---\nname: spec-driver\ndescription: new\nmetadata:\n  source: https://github.com/Htunn/Arcana\n---\nnew\n",
                encoding="utf-8",
            )
            ag_sd = home / ".agents" / "skills" / "spec-driver"
            ag_sd.mkdir(parents=True)
            ag_md = ag_sd / "SKILL.md"
            ag_md.write_text(
                "---\nname: spec-driver\ndescription: old\nmetadata:\n  source: https://github.com/Htunn/Arcana\n---\nold\n",
                encoding="utf-8",
            )
            old_ts = time.time() - 86400
            os.utime(ag_md, (old_ts, old_ts))

            base_payload = {"sessionId": "cop-s1", "cwd": str(ws)}
            rc, out, _err = _run_hook("copilot", "session-start", base_payload, state_dir, home)
            self.assertEqual(rc, 0)
            data = json.loads(out)
            self.assertIn("additionalContext", data)
            self.assertIn("spec-driver", data["additionalContext"])

            # Create a spec without handoff -> Stop emits block
            (ws / "docs" / "specs" / "SPEC-002-ui.md").write_text(
                "# SPEC-002\n- **Status**: Review\n", encoding="utf-8"
            )
            rc, out, _err = _run_hook(
                "copilot", "stop", {**base_payload, "stop_hook_active": False}, state_dir, home
            )
            self.assertEqual(rc, 0)
            stop_data = json.loads(out)
            self.assertEqual(stop_data["decision"], "block")
            self.assertIn("docs/specs/SPEC-002-handoff.md", stop_data["reason"])

            # Loop guard returns {}
            rc, out, _err = _run_hook(
                "copilot", "stop", {**base_payload, "stop_hook_active": True}, state_dir, home
            )
            self.assertEqual(rc, 0)
            self.assertEqual(json.loads(out), {})

    def test_fail_open_returns_empty_json(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            rc, out, err = _run_hook(
                "copilot", "session-start", "{bad json", base / "state", base / "home"
            )
            self.assertEqual(rc, 0)
            self.assertEqual(json.loads(out), {})
            self.assertIn("fail_open", err)


if __name__ == "__main__":
    unittest.main()
