# ADR-009: Support Google Antigravity via plugin bundle and synced custom agents
- **Status**: Proposed
- **Date**: 2026-12-23
- **Deciders**: Maintainer
- **Consulted / Informed**: none
- **Related**: ADR-001, ADR-008, SDR-002
- **Review date**: none

## Context
Arcana supports Claude Code (`agents/*.md`) and GitHub Copilot (`copilot/skills/*/SKILL.md`). Google Antigravity discovers skills from `~/.agents/skills/` as a fallback, so global skills installed by `install-copilot.sh` already load in Antigravity, but native support has four gaps:

- Project-scope installs (`install-copilot.sh --project`) write `.github/skills/` and `.claude/skills/`, not `.agents/plugins/arcana/`.
- Claude Code agent front-matter uses Claude tool names (`Read`, `Write`, `Edit`, `Bash`, `Grep`, `Glob`, `WebSearch`, `WebFetch`, `TodoWrite`, `Agent`), which do not match Antigravity custom agent tool names (`read_file`, `write_file`, `edit_file`, `run_command`, `search_web`, `invoke_subagent`, `send_message`, `ask_question`).
- Antigravity native plugins expect `plugin.json` (strictly limited top-level fields), `rules/AGENTS.md`, `agents/*.md`, and `skills/*/SKILL.md` at the plugin root rather than `.claude-plugin/plugin.json` pointing at `./copilot/skills/`.
- Hand-maintaining a third copy of all 16 role bodies would increase the drift risk noted in ADR-001.

### Decision drivers
- First-class Antigravity support including parallel subagent orchestration (`invoke_subagent`) and always-on workflow/commit-policy rules (`rules/AGENTS.md`).
- Keep `copilot/skills/` in place so existing paths, installers, and Claude Code plugin manifests remain backwards-compatible.
- Prevent drift between `agents/*.md` and `antigravity/agents/*.md` with automated CI verification.
- Keep shipped instruction files readable in pull request diffs for review under SDR-002.

## Decision
We will keep `copilot/skills/` as the canonical skills source, add an `antigravity/` directory containing `plugin.json` and `rules/AGENTS.md`, generate checked-in `antigravity/agents/*.md` files from `agents/*.md` with `scripts/sync_antigravity.py` (enforced by `--check` in CI and `scripts/validate.py`), and ship `install-antigravity.sh` / `uninstall-antigravity.sh` to assemble the self-contained plugin at `~/.gemini/config/plugins/arcana/` or `<repo>/.agents/plugins/arcana/`. Why: reviewers still see exact shipped text in git diffs (addressing ADR-001's concern), Antigravity gets native tool names and always-on rules, existing `copilot/skills/` consumers are unaffected, and CI rejects any agent drift automatically.

## Consequences
### Positive
- Antigravity gets full native support: plugin manifest, always-on `rules/AGENTS.md`, 16 skills, and 16 custom subagents with `invoke_subagent` parallel orchestration.
- Zero breaking path changes for Claude Code or GitHub Copilot users.
- Drift between `agents/*.md` and `antigravity/agents/*.md` fails both `scripts/sync_antigravity.py --check` and `scripts/validate.py`.
- Checking in generated `antigravity/agents/*.md` keeps the exact shipped instructions reviewable in pull requests.

### Negative
- Contributors changing `agents/*.md` must run `python3 scripts/sync_antigravity.py` before opening a pull request.
- `WebFetch` and `TodoWrite` have no dedicated Antigravity built-in tool equivalents and are omitted from generated agent `tools` lists.
- Users who run both `install-copilot.sh` and `install-antigravity.sh` globally can end up with Arcana skills in both `~/.agents/skills/` and `~/.gemini/config/plugins/arcana/`.
- This refines ADR-001 for the third host by using checked-in generated files instead of hand-copied files; `SDR-002` scope should be updated at maintainer review to explicitly cover `antigravity/` and `scripts/sync_antigravity.py`.

### Long-term impacts
- Reversible: removing `antigravity/`, `scripts/sync_antigravity.py`, and the Antigravity install scripts leaves Claude Code and GitHub Copilot intact.
- If a future host requires a third incompatible agent format, the same sync-and-check pattern can be generalized.
- Revisit when `agy` CLI validation is added to CI or when Antigravity's plugin or tool schema changes.

### Confirmation
`scripts/sync_antigravity.py --check` runs in `.github/workflows/validate.yml` and inside `scripts/validate.py`, which also validates `antigravity/plugin.json` (allowed top-level fields and version parity with `VERSION`), `antigravity/rules/AGENTS.md` (no front-matter, ≤ 24,000 bytes, commit policy present), and `antigravity/agents/*.md` (1:1 pairing and allowed tool names). ShellCheck lints `install-antigravity.sh` and `uninstall-antigravity.sh`. Owner: Maintainer.

## Alternatives Considered
### Option: Do nothing
- **Pros**: No new files or scripts to maintain.
- **Cons**: Project-level installs stay broken for Antigravity, no native subagents or parallel orchestration, and no always-on `rules/AGENTS.md`.
- **Why not chosen**: Leaves Antigravity as a degraded fallback only.

### Option: Hand-maintain `antigravity/agents/*.md` (literal ADR-001 copy)
- **Pros**: No generator script.
- **Cons**: Every role edit has to be applied three times (48 files), raising silent body-drift risk.
- **Why not chosen**: Generating checked-in files preserves diff reviewability while eliminating manual drift.

### Option: Move `copilot/skills/` to root `skills/`
- **Pros**: Cleaner multi-host directory layout with no copy step when packaging plugins.
- **Cons**: Breaking path change for forks, scripts, and external references to `copilot/skills/`.
- **Why not chosen**: Keeping `copilot/skills/` avoids unnecessary churn while `install-antigravity.sh` assembles the plugin layout cleanly.
