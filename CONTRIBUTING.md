# Contributing to Arcana

Thanks for your interest in contributing to Arcana — the spec-driven
development framework for AI agents.

## Ways to contribute

- **Fix a bug** in `install.sh`, `uninstall.sh`, `install-copilot.sh`,
  `uninstall-copilot.sh`, `install-antigravity.sh`, or `uninstall-antigravity.sh`.
- **Improve an existing agent or skill** in `agents/` or `copilot/skills/`
  (and re-sync `antigravity/agents/`).
- **Propose a new role** (agent + matching Copilot skill) if it fills a real
  gap in the spec-driven workflow.
- **Improve documentation** in [README.md](README.md).

## Before you start

For anything beyond a trivial fix (typo, one-line bug fix), please open an
issue first describing the problem or proposal. This avoids duplicate work
and lets maintainers weigh in on direction before you invest time.

## Development workflow

1. Fork the repository and create a branch from `main`.
2. Make your changes.
3. If you touched any `.sh` file, run [ShellCheck](https://www.shellcheck.net/)
   locally and fix any warnings:
   ```bash
   shellcheck install.sh uninstall.sh install-copilot.sh uninstall-copilot.sh install-antigravity.sh uninstall-antigravity.sh
   ```
4. If you touched any file in `agents/`, run the Antigravity agent sync script
   to regenerate `antigravity/agents/*.md`:
   ```bash
   python3 scripts/sync_antigravity.py
   ```
5. If you touched an agent, skill, Antigravity file, template, or the README,
   run the validator (needs `pip install pyyaml`) and fix any errors:
   ```bash
   python3 scripts/validate.py
   ```
   It checks front-matter, that every agent has a matching skill and synced
   Antigravity agent (via `scripts/sync_antigravity.py --check`), that
   `antigravity/plugin.json` and `antigravity/rules/AGENTS.md` follow
   Antigravity's constraints, that the spec template sections appear in
   `software-architect` and `product-manager`, that the ADR, SDR, and Design
   Review templates appear in `software-architect` and `devsecops-architect`
   (ADR and Design Review in the former, SDR in the latter), that every record
   under `docs/adr/`, `docs/sdr/`, and `docs/design-review/` is well-formed,
   that the record templates do not name the tool, that `spec-driver` and the
   engineer, `code-reviewer`, and `qa-engineer` roles carry the Declared
   Defaults (`DF-`) rules, that `spec-driver` embeds the handoff template and
   the engineer and `qa-engineer` roles reference the handoff file, and that
   the `spec-driver` phases match across the agent, skill, handoff template,
   and README.
   Significant changes to Arcana itself get an ADR in `docs/adr/`; changes to
   its security posture get an SDR in `docs/sdr/` only when they are a
   deviation or accepted risk.
6. If you touched an agent, skill, or Antigravity file, manually run the
   relevant install script against a scratch directory and confirm the files
   land where expected:
   ```bash
   ./install.sh --project /tmp/scratch              # agents → /tmp/scratch/.claude/agents/
   ./install-copilot.sh --project /tmp/scratch      # skills → /tmp/scratch/.github/skills/, .claude/skills/
   ./install-antigravity.sh --project /tmp/scratch  # plugin → /tmp/scratch/.agents/plugins/arcana/
   ```
7. Update [CHANGELOG.md](CHANGELOG.md) under `[Unreleased]` describing your
   change (Added / Changed / Removed).
8. Open a pull request with a clear description of the change and why it's
   needed.

## Adding a new role (agent + skill)

Each role needs **two** hand-maintained files kept in sync, plus its generated
Antigravity copy:

- `agents/<role>.md` — Claude Code agent (YAML frontmatter + body)
- `copilot/skills/<role>/SKILL.md` — GitHub Copilot Agent Skill
- `antigravity/agents/<role>.md` — generated via `python3 scripts/sync_antigravity.py`

All install scripts (`install.sh`, `install-copilot.sh`,
`install-antigravity.sh`) discover files dynamically by globbing their source
directories — you do not need to edit the scripts themselves to register a new
role. You do need to add the new role to the roles table and relevant workflow
sections in [README.md](README.md).

Every new role must also:

- Use valid YAML frontmatter. Quote any `description` that contains `: `,
  otherwise the file fails to parse and the client silently skips it.
- Agents: set `model: inherit` and list only the `tools` the role needs.
- Skills: keep `name` equal to the directory name (lowercase, hyphens,
  max 64 chars), keep `description` under 1024 characters, and include
  `license` and `metadata` as in the existing skills.
- End with the shared `## Git Commit Policy` section (no AI co-author
  trailers or attribution), copied verbatim from an existing role.

## Security

Agent and skill files are loaded as instructions by AI coding agents — please
review [SECURITY.md](SECURITY.md) before contributing changes to `agents/` or
`copilot/skills/`, and never add instructions that fetch/execute remote code
or attempt to exfiltrate data.

## Code of conduct

Be respectful and constructive. Assume good intent, and focus feedback on the
change, not the contributor.

## License

By contributing, you agree that your contributions will be licensed under the
project's [MIT License](LICENSE).
