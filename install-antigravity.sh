#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
AGY_DIR="$SCRIPT_DIR/antigravity"
SKILLS_DIR="$SCRIPT_DIR/copilot/skills"
HELPER_SRC="$SCRIPT_DIR/scripts/spec_status.py"

usage() {
  cat <<EOF
Usage: ./install-antigravity.sh [--project <repo-path>] [--prune-agents-skills]

Installs the Arcana Google Antigravity plugin (plugin.json, hooks.json,
rules/AGENTS.md, hooks/arcana_hook.py, scripts/spec_status.py, agents/*.md,
and skills/*/SKILL.md from copilot/skills/).

  (default)              User scope: \${ANTIGRAVITY_CONFIG_DIR:-~/.gemini/config}/plugins/arcana/
  --project <repo-path>  Project scope: <repo-path>/.agents/plugins/arcana/ (commit it to
                         share the plugin with everyone who clones the repo)
  --prune-agents-skills  Remove duplicate Arcana-managed skills from ~/.agents/skills/
                         (requires Arcana metadata.source provenance; symlinks and
                         unrecognized name collisions are never deleted)
EOF
}

PROJECT_DIR=""
PRUNE_AGENTS_SKILLS=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --project)
      [[ $# -ge 2 ]] || { usage >&2; exit 1; }
      PROJECT_DIR="$2"
      shift 2
      ;;
    --prune-agents-skills) PRUNE_AGENTS_SKILLS=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown option: $1" >&2; usage >&2; exit 1 ;;
  esac
done

if [[ -n "$PROJECT_DIR" ]]; then
  [[ -d "$PROJECT_DIR" ]] || { echo "Not a directory: $PROJECT_DIR" >&2; exit 1; }
  PROJECT_DIR="$(cd "$PROJECT_DIR" && pwd)"
  PLUGIN_DIR="$PROJECT_DIR/.agents/plugins/arcana"
  echo "Installing Arcana Antigravity plugin into project $PROJECT_DIR ..."
else
  AGY_CONFIG_DIR="${ANTIGRAVITY_CONFIG_DIR:-$HOME/.gemini/config}"
  PLUGIN_DIR="$AGY_CONFIG_DIR/plugins/arcana"
  echo "Installing Arcana Antigravity plugin globally for this user ..."
fi

rel_plugin_dir="${PLUGIN_DIR/#$HOME/~}"
mkdir -p "$PLUGIN_DIR/rules" "$PLUGIN_DIR/agents" "$PLUGIN_DIR/skills" "$PLUGIN_DIR/hooks" "$PLUGIN_DIR/scripts"

copy_file() {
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

echo ""
copy_file "$AGY_DIR/plugin.json" "$PLUGIN_DIR/plugin.json" "$rel_plugin_dir/plugin.json"
copy_file "$AGY_DIR/hooks.json" "$PLUGIN_DIR/hooks.json" "$rel_plugin_dir/hooks.json"
copy_file "$AGY_DIR/rules/AGENTS.md" "$PLUGIN_DIR/rules/AGENTS.md" "$rel_plugin_dir/rules/AGENTS.md"
copy_file "$AGY_DIR/hooks/arcana_hook.py" "$PLUGIN_DIR/hooks/arcana_hook.py" "$rel_plugin_dir/hooks/arcana_hook.py"
copy_file "$HELPER_SRC" "$PLUGIN_DIR/scripts/spec_status.py" "$rel_plugin_dir/scripts/spec_status.py"

agent_count=0
for f in "$AGY_DIR/agents/"*.md; do
  [[ -f "$f" ]] || continue
  name="$(basename "$f")"
  copy_file "$f" "$PLUGIN_DIR/agents/$name" "$rel_plugin_dir/agents/$name"
  agent_count=$((agent_count + 1))
done

skill_count=0
for skill_dir in "$SKILLS_DIR/"*/; do
  skill_src="$skill_dir/SKILL.md"
  [[ -f "$skill_src" ]] || continue
  skill_name="$(basename "$skill_dir")"
  mkdir -p "$PLUGIN_DIR/skills/$skill_name"
  copy_file "$skill_src" "$PLUGIN_DIR/skills/$skill_name/SKILL.md" "$rel_plugin_dir/skills/$skill_name/SKILL.md"
  skill_count=$((skill_count + 1))
done

echo ""
echo "Installed $agent_count agents, $skill_count skills, 1 rule, hooks, status helper, and plugin manifest into $rel_plugin_dir."

# Detect (and optionally prune) standalone duplicate Arcana skills in ~/.agents/skills/.
AGENTS_SKILLS_DIR="$HOME/.agents/skills"
if command -v python3 >/dev/null 2>&1; then
  echo ""
  if [[ "$PRUNE_AGENTS_SKILLS" -eq 1 ]]; then
    python3 -B "$HELPER_SRC" duplicates \
      --agents-skills-dir "$AGENTS_SKILLS_DIR" \
      --plugin-skills-dir "$SKILLS_DIR" \
      --prune
  else
    python3 -B "$HELPER_SRC" duplicates \
      --agents-skills-dir "$AGENTS_SKILLS_DIR" \
      --plugin-skills-dir "$SKILLS_DIR"
  fi
else
  if [[ "$PRUNE_AGENTS_SKILLS" -eq 1 ]]; then
    echo "ERROR: python3 is required for --prune-agents-skills to verify Arcana provenance safely." >&2
    exit 1
  fi
  echo ""
  echo "WARNING: python3 not found; skipping duplicate ~/.agents/skills/ check. Runtime lifecycle hooks also require python3." >&2
fi

echo ""
if [[ -n "$PROJECT_DIR" ]]; then
  echo "Commit .agents/plugins/arcana/ so everyone who clones the repo gets the plugin."
fi
echo "AI commit attribution: enforced by $rel_plugin_dir/rules/AGENTS.md."
echo "Hook opt-out: set \"enabled\": false in $rel_plugin_dir/hooks.json."
if command -v agy >/dev/null 2>&1; then
  echo "Validate locally with: agy plugin validate --strict \"$PLUGIN_DIR\""
fi
echo ""
echo "Done. Manage the plugin under Customizations / Plugins in Antigravity."
