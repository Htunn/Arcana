#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

PROJECT_DIR=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --project)
      [[ $# -ge 2 ]] || { echo "Usage: ./uninstall.sh [--project <repo-path>]" >&2; exit 1; }
      PROJECT_DIR="$2"
      shift 2
      ;;
    -h|--help) echo "Usage: ./uninstall.sh [--project <repo-path>]"; exit 0 ;;
    *) echo "Unknown option: $1" >&2; exit 1 ;;
  esac
done

if [[ -n "$PROJECT_DIR" ]]; then
  [[ -d "$PROJECT_DIR" ]] || { echo "Not a directory: $PROJECT_DIR" >&2; exit 1; }
  CLAUDE_DIR="$(cd "$PROJECT_DIR" && pwd)/.claude"
else
  CLAUDE_DIR="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
fi
AGENTS_DIR="$CLAUDE_DIR/agents"
HOOKS_DIR="$CLAUDE_DIR/hooks"
SETTINGS_FILE="$CLAUDE_DIR/settings.json"

echo "Removing spec-driven development agents from $AGENTS_DIR ..."

for f in "$SCRIPT_DIR/agents/"*.md; do
  name="$(basename "$f")"
  target="$AGENTS_DIR/$name"
  if [[ -f "$target" ]]; then
    rm "$target"
    echo "  removed  $name"
  fi
done

for hf in handoff_hook.py spec_status.py; do
  if [[ -f "$HOOKS_DIR/$hf" ]]; then
    rm "$HOOKS_DIR/$hf"
    echo "  removed  hooks/$hf"
  fi
done
if [[ -d "$HOOKS_DIR/__pycache__" ]]; then
  rm -rf "$HOOKS_DIR/__pycache__"
fi
if [[ -d "$HOOKS_DIR" ]] && [[ -z "$(ls -A "$HOOKS_DIR")" ]]; then
  rmdir "$HOOKS_DIR"
  echo "  removed  hooks/ (empty)"
fi

if [[ -f "$SETTINGS_FILE" ]] && command -v python3 >/dev/null 2>&1; then
  python3 -B - "$SETTINGS_FILE" <<'PY' || echo "  WARNING: could not remove Arcana hook entries from $SETTINGS_FILE" >&2
import json
import os
import sys
import tempfile
from pathlib import Path

p = Path(sys.argv[1])
raw = p.read_text(encoding="utf-8")
if not raw.strip():
    raise SystemExit(0)
data = json.loads(raw)
hooks = data.get("hooks")
if not isinstance(hooks, dict):
    raise SystemExit(0)

changed = False
for event in list(hooks.keys()):
    entries = hooks.get(event)
    if not isinstance(entries, list):
        continue
    cleaned = []
    for entry in entries:
        if isinstance(entry, dict) and isinstance(entry.get("hooks"), list):
            kept = [
                h for h in entry["hooks"]
                if not (isinstance(h, dict) and "handoff_hook.py" in str(h.get("command", "")))
            ]
            if len(kept) != len(entry["hooks"]):
                changed = True
            if kept:
                new_entry = dict(entry)
                new_entry["hooks"] = kept
                cleaned.append(new_entry)
        else:
            cleaned.append(entry)
    if cleaned:
        hooks[event] = cleaned
    else:
        del hooks[event]

if changed:
    if not hooks:
        del data["hooks"]
    fd, tmp_name = tempfile.mkstemp(prefix=".settings.", dir=str(p.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2)
            fh.write("\n")
        os.replace(tmp_name, str(p))
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise
    print(f"  updated  {p} (removed Arcana handoff hooks)")
PY
fi

echo ""
echo "Done. Restart Claude Code to apply changes."
echo "The attribution setting in settings.json is left in place; remove it manually if desired."
