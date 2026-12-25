#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
AGY_DIR="$SCRIPT_DIR/antigravity"
SKILLS_DIR="$SCRIPT_DIR/copilot/skills"

usage() {
  cat <<EOF
Usage: ./uninstall-antigravity.sh [--project <repo-path>]

Removes the Arcana Google Antigravity plugin files installed by ./install-antigravity.sh.
Never removes standalone skills in ~/.agents/skills/.

  (default)              User scope: \${ANTIGRAVITY_CONFIG_DIR:-~/.gemini/config}/plugins/arcana/
  --project <repo-path>  Project scope: <repo-path>/.agents/plugins/arcana/
EOF
}

PROJECT_DIR=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --project)
      [[ $# -ge 2 ]] || { usage >&2; exit 1; }
      PROJECT_DIR="$2"
      shift 2
      ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown option: $1" >&2; usage >&2; exit 1 ;;
  esac
done

if [[ -n "$PROJECT_DIR" ]]; then
  [[ -d "$PROJECT_DIR" ]] || { echo "Not a directory: $PROJECT_DIR" >&2; exit 1; }
  PROJECT_DIR="$(cd "$PROJECT_DIR" && pwd)"
  PLUGIN_DIR="$PROJECT_DIR/.agents/plugins/arcana"
else
  AGY_CONFIG_DIR="${ANTIGRAVITY_CONFIG_DIR:-$HOME/.gemini/config}"
  PLUGIN_DIR="$AGY_CONFIG_DIR/plugins/arcana"
fi

rel_plugin_dir="${PLUGIN_DIR/#$HOME/~}"
echo "Removing Arcana Antigravity plugin from $rel_plugin_dir ..."

remove_file() {
  local target="$1"
  local label="$2"
  if [[ -f "$target" ]]; then
    rm "$target"
    echo "  removed  $label"
  fi
}

rmdir_if_empty() {
  local dir="$1"
  local label="$2"
  if [[ -d "$dir" ]] && [[ -z "$(ls -A "$dir")" ]]; then
    rmdir "$dir"
    echo "  removed  $label (empty)"
  fi
}

remove_file "$PLUGIN_DIR/plugin.json" "$rel_plugin_dir/plugin.json"
remove_file "$PLUGIN_DIR/hooks.json" "$rel_plugin_dir/hooks.json"
remove_file "$PLUGIN_DIR/rules/AGENTS.md" "$rel_plugin_dir/rules/AGENTS.md"
rmdir_if_empty "$PLUGIN_DIR/rules" "$rel_plugin_dir/rules/"

remove_file "$PLUGIN_DIR/hooks/arcana_hook.py" "$rel_plugin_dir/hooks/arcana_hook.py"
if [[ -d "$PLUGIN_DIR/hooks/__pycache__" ]]; then
  rm -rf "$PLUGIN_DIR/hooks/__pycache__"
fi
rmdir_if_empty "$PLUGIN_DIR/hooks" "$rel_plugin_dir/hooks/"

remove_file "$PLUGIN_DIR/scripts/spec_status.py" "$rel_plugin_dir/scripts/spec_status.py"
if [[ -d "$PLUGIN_DIR/scripts/__pycache__" ]]; then
  rm -rf "$PLUGIN_DIR/scripts/__pycache__"
fi
rmdir_if_empty "$PLUGIN_DIR/scripts" "$rel_plugin_dir/scripts/"

for f in "$AGY_DIR/agents/"*.md; do
  [[ -f "$f" ]] || continue
  name="$(basename "$f")"
  remove_file "$PLUGIN_DIR/agents/$name" "$rel_plugin_dir/agents/$name"
done
rmdir_if_empty "$PLUGIN_DIR/agents" "$rel_plugin_dir/agents/"

for skill_dir in "$SKILLS_DIR/"*/; do
  [[ -f "$skill_dir/SKILL.md" ]] || continue
  skill_name="$(basename "$skill_dir")"
  remove_file "$PLUGIN_DIR/skills/$skill_name/SKILL.md" "$rel_plugin_dir/skills/$skill_name/SKILL.md"
  rmdir_if_empty "$PLUGIN_DIR/skills/$skill_name" "$rel_plugin_dir/skills/$skill_name/"
done
rmdir_if_empty "$PLUGIN_DIR/skills" "$rel_plugin_dir/skills/"
rmdir_if_empty "$PLUGIN_DIR" "$rel_plugin_dir/"

echo ""
echo "Done."
