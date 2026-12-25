#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
HOOK_SRC="$SCRIPT_DIR/scripts/handoff_hook.py"
HELPER_SRC="$SCRIPT_DIR/scripts/spec_status.py"

usage() {
  cat <<EOF
Usage: ./install.sh [--project <repo-path>] [--keep-attribution] [--no-hooks]

Installs Arcana Claude Code agents and handoff lifecycle hooks.

  (default)              User scope: \${CLAUDE_CONFIG_DIR:-~/.claude}/agents/
  --project <repo-path>  Project scope: <repo-path>/.claude/agents/ (commit it to
                         share the agents with everyone who clones the repo)
  --keep-attribution     Do not disable Claude Code's Co-Authored-By commit trailer
                         and PR attribution in settings.json
  --no-hooks             Skip installing SessionStart/Stop handoff hooks into settings.json
EOF
}

PROJECT_DIR=""
DISABLE_ATTRIBUTION=1
INSTALL_HOOKS=1
while [[ $# -gt 0 ]]; do
  case "$1" in
    --project)
      [[ $# -ge 2 ]] || { usage >&2; exit 1; }
      PROJECT_DIR="$2"
      shift 2
      ;;
    --keep-attribution) DISABLE_ATTRIBUTION=0; shift ;;
    --no-hooks) INSTALL_HOOKS=0; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown option: $1" >&2; usage >&2; exit 1 ;;
  esac
done

if [[ -n "$PROJECT_DIR" ]]; then
  [[ -d "$PROJECT_DIR" ]] || { echo "Not a directory: $PROJECT_DIR" >&2; exit 1; }
  CLAUDE_DIR="$(cd "$PROJECT_DIR" && pwd)/.claude"
  HOOK_CMD_BASE=".claude/hooks"
else
  CLAUDE_DIR="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
  HOOK_CMD_BASE="$CLAUDE_DIR/hooks"
fi
AGENTS_DIR="$CLAUDE_DIR/agents"
HOOKS_DIR="$CLAUDE_DIR/hooks"
SETTINGS_FILE="$CLAUDE_DIR/settings.json"

echo "Installing spec-driven development agents to $AGENTS_DIR ..."

mkdir -p "$AGENTS_DIR"

for f in "$SCRIPT_DIR/agents/"*.md; do
  name="$(basename "$f")"
  dest="$AGENTS_DIR/$name"
  if [[ -f "$dest" ]]; then
    echo "  overwrite  $name"
  else
    echo "  install    $name"
  fi
  cp "$f" "$dest"
done

copy_atomic() {
  local src="$1"
  local dest="$2"
  local label="$3"
  local dest_dir
  dest_dir="$(dirname "$dest")"
  if [[ -f "$dest" ]]; then
    echo "  overwrite  $label"
  else
    echo "  install    $label"
  fi
  local tmp
  tmp="$(mktemp "$dest_dir/.arcana-copy.XXXXXX")"
  cp "$src" "$tmp"
  mv "$tmp" "$dest"
}

if [[ "$INSTALL_HOOKS" -eq 1 ]]; then
  echo ""
  mkdir -p "$HOOKS_DIR"
  copy_atomic "$HOOK_SRC" "$HOOKS_DIR/handoff_hook.py" "$HOOKS_DIR/handoff_hook.py"
  copy_atomic "$HELPER_SRC" "$HOOKS_DIR/spec_status.py" "$HOOKS_DIR/spec_status.py"
fi

# Merge attribution and/or handoff hook settings into settings.json atomically.
if [[ "$DISABLE_ATTRIBUTION" -eq 1 || "$INSTALL_HOOKS" -eq 1 ]]; then
  echo ""
  if command -v python3 >/dev/null 2>&1; then
    if python3 -B - "$SETTINGS_FILE" "$DISABLE_ATTRIBUTION" "$INSTALL_HOOKS" "$HOOK_CMD_BASE/handoff_hook.py" <<'PY'
import json
import os
import sys
import tempfile
from pathlib import Path

settings_path = Path(sys.argv[1])
disable_attr = sys.argv[2] == "1"
install_hooks = sys.argv[3] == "1"
hook_script = sys.argv[4]

data = {}
existed = settings_path.exists()
if existed:
    raw = settings_path.read_text(encoding="utf-8")
    if raw.strip():
        data = json.loads(raw)
        if not isinstance(data, dict):
            raise ValueError("settings.json root must be a JSON object")

if disable_attr:
    attr = data.get("attribution")
    if not isinstance(attr, dict):
        attr = {}
    attr.update({"commit": "", "pr": "", "sessionUrl": False})
    data["attribution"] = attr
    data["includeCoAuthoredBy"] = False

if install_hooks:
    hooks = data.get("hooks")
    if not isinstance(hooks, dict):
        hooks = {}

    def upsert(event: str, cmd: str) -> None:
        entries = hooks.get(event)
        if not isinstance(entries, list):
            entries = []
        # Remove any prior Arcana handoff_hook.py entry to stay idempotent.
        cleaned = []
        for entry in entries:
            if not isinstance(entry, dict):
                cleaned.append(entry)
                continue
            sub_hooks = entry.get("hooks")
            if isinstance(sub_hooks, list):
                kept = [
                    h for h in sub_hooks
                    if not (isinstance(h, dict) and "handoff_hook.py" in str(h.get("command", "")))
                ]
                if kept:
                    new_entry = dict(entry)
                    new_entry["hooks"] = kept
                    cleaned.append(new_entry)
            else:
                cleaned.append(entry)
        cleaned.append({
            "matcher": "",
            "hooks": [{"type": "command", "command": cmd, "timeout": 10}],
        })
        hooks[event] = cleaned

    upsert("SessionStart", f'python3 -B "{hook_script}" --host claude session-start')
    upsert("Stop", f'python3 -B "{hook_script}" --host claude stop')
    data["hooks"] = hooks

settings_path.parent.mkdir(parents=True, exist_ok=True)
fd, tmp_name = tempfile.mkstemp(prefix=".settings.", dir=str(settings_path.parent))
try:
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2)
        fh.write("\n")
    os.replace(tmp_name, str(settings_path))
except Exception:
    try:
        os.unlink(tmp_name)
    except OSError:
        pass
    raise

action = "updated" if existed else "created"
notes = []
if disable_attr:
    notes.append("AI commit/PR attribution disabled")
if install_hooks:
    notes.append("SessionStart/Stop handoff hooks registered")
print(f"  {action:<10} {settings_path} ({', '.join(notes)})")
PY
    then
      :
    else
      echo "  WARNING: could not parse or update $SETTINGS_FILE; update it manually." >&2
    fi
  elif [[ "$DISABLE_ATTRIBUTION" -eq 1 && ! -f "$SETTINGS_FILE" ]]; then
    ATTRIBUTION_JSON='{"attribution":{"commit":"","pr":"","sessionUrl":false},"includeCoAuthoredBy":false}'
    printf '%s\n' "$ATTRIBUTION_JSON" > "$SETTINGS_FILE"
    echo "  created    $SETTINGS_FILE (AI commit/PR attribution disabled)"
    echo "  NOTE: python3 not found; handoff hooks were copied but not registered in $SETTINGS_FILE."
  else
    echo "  NOTE: python3 not found; update $SETTINGS_FILE manually for attribution and hooks."
  fi
fi

echo ""
echo "Done. Restart Claude Code to pick up the new agents and hooks."
echo ""
echo "Agents installed:"
for f in "$SCRIPT_DIR/agents/"*.md; do
  name="$(basename "$f" .md)"
  echo "  - $name"
done
