#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
COPILOT_DIR="$SCRIPT_DIR/copilot"
HELPER_SRC="$SCRIPT_DIR/scripts/spec_status.py"
HOOK_SRC="$SCRIPT_DIR/scripts/handoff_hook.py"
INSTR_SRC="$COPILOT_DIR/instructions/arcana-handoff.instructions.md"
HOOK_CFG_SRC="$COPILOT_DIR/hooks/arcana-handoff.json"

usage() {
  cat <<EOF
Usage: ./install-copilot.sh [--project <repo-path>] [--skip-agents-skills] [--no-hooks]

Installs Arcana Agent Skills and handoff checkpoint rules/hooks.

  (default)              User scope: ~/.copilot/skills, \${CLAUDE_CONFIG_DIR:-~/.claude}/skills,
                         ~/.agents/skills
  --project <repo-path>  Project scope: <repo-path>/.github/skills, .claude/skills,
                         .github/instructions/arcana-handoff.instructions.md, and
                         .github/hooks/arcana-handoff.json (+ scripts/)
                         (commit them to share with everyone who clones the repo)
  --skip-agents-skills   Skip ~/.agents/skills in user scope (recommended when also using the
                         Google Antigravity plugin via ./install-antigravity.sh)
  --no-hooks             Skip installing .github/hooks/arcana-handoff.json in project scope
EOF
}

PROJECT_DIR=""
SKIP_AGENTS_SKILLS=0
INSTALL_HOOKS=1
while [[ $# -gt 0 ]]; do
  case "$1" in
    --project)
      [[ $# -ge 2 ]] || { usage >&2; exit 1; }
      PROJECT_DIR="$2"
      shift 2
      ;;
    --skip-agents-skills) SKIP_AGENTS_SKILLS=1; shift ;;
    --no-hooks) INSTALL_HOOKS=0; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown option: $1" >&2; usage >&2; exit 1 ;;
  esac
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

# See: https://code.visualstudio.com/docs/agent-customization/agent-skills
if [[ -n "$PROJECT_DIR" ]]; then
  [[ -d "$PROJECT_DIR" ]] || { echo "Not a directory: $PROJECT_DIR" >&2; exit 1; }
  PROJECT_DIR="$(cd "$PROJECT_DIR" && pwd)"
  SKILL_DIRS=(
    "$PROJECT_DIR/.github/skills"
    "$PROJECT_DIR/.claude/skills"
  )
  echo "Installing Agent Skills into project $PROJECT_DIR ..."
else
  SKILL_DIRS=(
    "$HOME/.copilot/skills"
    "${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills"
  )
  if [[ "$SKIP_AGENTS_SKILLS" -eq 0 ]]; then
    SKILL_DIRS+=("$HOME/.agents/skills")
  fi
  echo "Installing Agent Skills globally for this user ..."
fi
echo ""

for skills_dir in "${SKILL_DIRS[@]}"; do
  mkdir -p "$skills_dir"
  rel_dir="${skills_dir/#$HOME/~}"
  for skill_dir in "$COPILOT_DIR/skills/"*/; do
    skill_name="$(basename "$skill_dir")"
    skill_src="$skill_dir/SKILL.md"
    skill_dest_dir="$skills_dir/$skill_name"
    skill_dest="$skill_dest_dir/SKILL.md"
    if [[ ! -f "$skill_src" ]]; then
      continue
    fi
    mkdir -p "$skill_dest_dir"
    copy_atomic "$skill_src" "$skill_dest" "$rel_dir/$skill_name/SKILL.md"
  done
done

# Install always-on Copilot handoff instruction (and optional hooks) in project scope.
if [[ -n "$PROJECT_DIR" ]]; then
  mkdir -p "$PROJECT_DIR/.github/instructions"
  copy_atomic \
    "$INSTR_SRC" \
    "$PROJECT_DIR/.github/instructions/arcana-handoff.instructions.md" \
    ".github/instructions/arcana-handoff.instructions.md"

  if [[ "$INSTALL_HOOKS" -eq 1 ]]; then
    mkdir -p "$PROJECT_DIR/.github/hooks/scripts"
    copy_atomic \
      "$HOOK_CFG_SRC" \
      "$PROJECT_DIR/.github/hooks/arcana-handoff.json" \
      ".github/hooks/arcana-handoff.json"
    copy_atomic \
      "$HOOK_SRC" \
      "$PROJECT_DIR/.github/hooks/scripts/handoff_hook.py" \
      ".github/hooks/scripts/handoff_hook.py"
    copy_atomic \
      "$HELPER_SRC" \
      "$PROJECT_DIR/.github/hooks/scripts/spec_status.py" \
      ".github/hooks/scripts/spec_status.py"
  fi
fi

echo ""
if [[ -n "$PROJECT_DIR" ]]; then
  echo "Done. Commit the .github/ and .claude/ directories above so everyone who clones the repo gets them."
else
  echo "Done. Skills are invokable via /<skill-name> slash commands in every project —"
  echo "no per-project install step required."
  echo "Tip: run ./install-copilot.sh --project <repo-path> to add always-on handoff instructions and hooks to a repo."
fi
echo ""
echo "AI commit attribution: keep the VS Code setting \"git.addAICoAuthor\": \"off\""
echo "(the default) so commits don't get a Co-authored-by trailer for Copilot."
echo ""
echo "Skills installed:"
for skill_dir in "$COPILOT_DIR/skills/"*/; do
  skill_name="$(basename "$skill_dir")"
  if [[ -f "$skill_dir/SKILL.md" ]]; then
    echo "  - /$skill_name"
  fi
done
