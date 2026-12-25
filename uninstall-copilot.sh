#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
COPILOT_DIR="$SCRIPT_DIR/copilot"

PROJECT_DIR=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --project)
      [[ $# -ge 2 ]] || { echo "Usage: ./uninstall-copilot.sh [--project <repo-path>]" >&2; exit 1; }
      PROJECT_DIR="$2"
      shift 2
      ;;
    -h|--help) echo "Usage: ./uninstall-copilot.sh [--project <repo-path>]"; exit 0 ;;
    *) echo "Unknown option: $1" >&2; exit 1 ;;
  esac
done

rmdir_if_empty() {
  local dir="$1"
  local label="$2"
  if [[ -d "$dir" ]] && [[ -z "$(ls -A "$dir")" ]]; then
    rmdir "$dir"
    echo "  removed  $label (empty)"
  fi
}

if [[ -n "$PROJECT_DIR" ]]; then
  [[ -d "$PROJECT_DIR" ]] || { echo "Not a directory: $PROJECT_DIR" >&2; exit 1; }
  PROJECT_DIR="$(cd "$PROJECT_DIR" && pwd)"
  SKILL_DIRS=(
    "$PROJECT_DIR/.github/skills"
    "$PROJECT_DIR/.claude/skills"
  )
  echo "Removing Agent Skills from project $PROJECT_DIR ..."
else
  SKILL_DIRS=(
    "$HOME/.copilot/skills"
    "${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills"
    "$HOME/.agents/skills"
  )
  echo "Removing Agent Skills from the user profile ..."
fi

for skills_dir in "${SKILL_DIRS[@]}"; do
  rel_dir="${skills_dir/#$HOME/~}"
  for skill_dir in "$COPILOT_DIR/skills/"*/; do
    skill_name="$(basename "$skill_dir")"
    target_skill="$skills_dir/$skill_name/SKILL.md"
    target_skill_dir="$skills_dir/$skill_name"
    if [[ -f "$target_skill" ]]; then
      rm "$target_skill"
      echo "  removed  $rel_dir/$skill_name/SKILL.md"
    fi
    rmdir_if_empty "$target_skill_dir" "$rel_dir/$skill_name/"
  done
  rmdir_if_empty "$skills_dir" "$rel_dir/"
done

if [[ -n "$PROJECT_DIR" ]]; then
  if [[ -f "$PROJECT_DIR/.github/instructions/arcana-handoff.instructions.md" ]]; then
    rm "$PROJECT_DIR/.github/instructions/arcana-handoff.instructions.md"
    echo "  removed  .github/instructions/arcana-handoff.instructions.md"
  fi
  rmdir_if_empty "$PROJECT_DIR/.github/instructions" ".github/instructions/"

  for f in \
    "$PROJECT_DIR/.github/hooks/arcana-handoff.json" \
    "$PROJECT_DIR/.github/hooks/scripts/handoff_hook.py" \
    "$PROJECT_DIR/.github/hooks/scripts/spec_status.py"; do
    if [[ -f "$f" ]]; then
      rm "$f"
      echo "  removed  ${f#"$PROJECT_DIR/"}"
    fi
  done
  if [[ -d "$PROJECT_DIR/.github/hooks/scripts/__pycache__" ]]; then
    rm -rf "$PROJECT_DIR/.github/hooks/scripts/__pycache__"
  fi
  rmdir_if_empty "$PROJECT_DIR/.github/hooks/scripts" ".github/hooks/scripts/"
  rmdir_if_empty "$PROJECT_DIR/.github/hooks" ".github/hooks/"
fi

echo ""
echo "Done."
