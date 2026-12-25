# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [5.2.0] - 2026-12-25

### Added

- **Cross-host handoff enforcement for Claude Code and GitHub Copilot** (matching Antigravity's `SPEC-002` fix):
  - Shared pure Python 3.8+ stdlib hook adapter (`scripts/handoff_hook.py`) supporting `--host claude` and `--host copilot` for `SessionStart` and single-pass `Stop` checks (`stop_hook_active` loop guard, fail-open, `0600` state files).
  - Claude Code plugin hooks (`hooks/hooks.json`) and automatic hook install/uninstall in `install.sh` / `uninstall.sh` (opt out with `--no-hooks`).
  - GitHub Copilot always-on instruction (`copilot/instructions/arcana-handoff.instructions.md`) and Agent Hooks config (`copilot/hooks/arcana-handoff.json`) installed in project scope by `install-copilot.sh --project <repo>` and removed cleanly by `uninstall-copilot.sh` (opt out with `--no-hooks`).
  - Unit tests (`tests/test_handoff_hook.py`) and CI smoke tests covering Claude Code and GitHub Copilot hooks/instructions.
- **Reliable handoff enforcement & Antigravity lifecycle hooks** (`SPEC-002`, ADR-010, SDR-003):
  - Shared pure Python 3.8+ stdlib helper (`scripts/spec_status.py`) for recursive spec/handoff discovery across nested and gitignored directories (e.g. `specs/`, `docs/specs/`), staleness detection, and standalone `~/.agents/skills/` duplicate/provenance checks.
  - Enabled-by-default Antigravity plugin hooks (`antigravity/hooks.json` and `antigravity/hooks/arcana_hook.py`): `SessionStart` surfaces discovered specs, handoff states, and shadowed duplicate skills; `Stop` performs a single-pass continuation reminder (guarded by `continuationActive`) when a spec modified in the session lacks an updated handoff. Both hooks fail open and run with `-B`.
  - Opt-in `--prune-agents-skills` flag and automatic duplicate/stale-skill warnings in `install-antigravity.sh` (requires Arcana `metadata.source` provenance; never deletes symlinks or unrecognized collisions); `uninstall-antigravity.sh` cleans up hooks, helper, and any `__pycache__/`.
  - Unit tests (`tests/test_spec_status.py`, `tests/test_arcana_hook.py`) and expanded `scripts/validate.py` / `.github/workflows/validate.yml` checks (schema validation, stdlib-only AST check, static security bans, and installer smoke tests).
- `--skip-agents-skills` flag in `install-copilot.sh` for users who also use
  the Google Antigravity plugin and want to avoid duplicate skills in
  `~/.agents/skills/`.
- CI smoke tests for all three `install*.sh` / `uninstall*.sh` script pairs in
  `.github/workflows/validate.yml`, plus expanded triggers for
  `.claude-plugin/**`, `enterprise/**`, and `**/*.md`.
- Expanded checks in `scripts/validate.py`: `.claude-plugin/*.json` and
  `enterprise/*.json` schema/JSON checks, `CHANGELOG.md` version parity with
  `VERSION`, `antigravity/plugin.json` `logo` validation, stale `Review by`
  regression guard, and Claude-phrase leak guard for `antigravity/agents/`.

### Changed

- Added `## Handoff Checkpoint` to the remaining 7 roles (`code-reviewer`, `devsecops-architect`, `pentester`, `platform-architect`, `product-manager`, `release-engineer`, `software-architect`) in `agents/` and `copilot/skills/`, and re-synced `antigravity/agents/` so all 16 roles enforce colocated `SPEC-NNN-handoff.md` checkpoints.
- `scripts/validate.py` now checks all 16 roles for `-handoff.md`, validates `hooks/hooks.json`, `copilot/hooks/arcana-handoff.json`, and `copilot/instructions/arcana-handoff.instructions.md`, and runs stdlib-only AST/security checks on `scripts/handoff_hook.py`.
- Updated `SECURITY.md` and `README.md` for Claude Code and Copilot handoff hooks/instructions.
- Updated `antigravity/rules/AGENTS.md` to require creating and updating a colocated `SPEC-NNN-handoff.md` beside `SPEC-NNN-*.md` even outside `/spec-driver`.
- Updated `spec-driver`, engineer roles, and `qa-engineer` (and re-synced `antigravity/agents/*.md`) to use colocated `SPEC-NNN-handoff.md` paths instead of hardcoded `specs/`.
- Expanded `SECURITY.md` scope to include `antigravity/hooks.json`, `antigravity/hooks/arcana_hook.py`, and `scripts/spec_status.py`.
- Untracked `docs/` and ignored `docs/*` alongside `specs/*` in `.gitignore`
  (local files kept on disk); removed links to untracked `docs/` and `specs/`
  files from `README.md` and `CHANGELOG.md`.
- Hardened `install.sh` to update `settings.json` atomically with `mktemp` in
  the target directory and an `EXIT` cleanup trap.
- `scripts/sync_antigravity.py` now replaces `use Read, Grep, and Glob to load
  the relevant files.` with Antigravity tool names and fails if any
  `BODY_REPLACEMENTS` entry matches zero files.
- Normalized `## Git Commit Policy` and handoff host lists across `agents/`,
  `copilot/skills/`, `antigravity/agents/`, `templates/HANDOFF-template.md`,
  and `README.md` to include Google Antigravity and Gemini.
- Updated `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`
  descriptions to include AI engineering; updated `antigravity/plugin.json`
  example prompt to use `specs/SPEC-NNN-feature.md`.
- Renamed `README.md` comparison heading to `### Platform Capability Comparison`
  and added the `Validate` workflow badge.

### Fixed

- Removed the duplicate stale `Review by` Phase 8 check from
  `agents/spec-driver.md` (and synced `antigravity/agents/spec-driver.md`).

## [5.1.0] - 2026-12-23

### Added

- **Google Antigravity support** (`antigravity/`, `install-antigravity.sh`,
  `uninstall-antigravity.sh`, `scripts/sync_antigravity.py`, ADR-009):
  - Native plugin manifest (`antigravity/plugin.json`) and always-on rule
    (`antigravity/rules/AGENTS.md`) covering spec-first discipline, the Phase 3
    gate, no AI commit attribution, and security hygiene.
  - 16 custom subagents in `antigravity/agents/*.md`, generated from
    `agents/*.md` with Antigravity tool mappings and `spec-driver` marked
    `mainAgent: true`.
  - CI drift check (`scripts/sync_antigravity.py --check`) and manifest/rule/agent
    validation in `scripts/validate.py` and `.github/workflows/validate.yml`.
  - User-scope (`~/.gemini/config/plugins/arcana/`) and project-scope
    (`--project <repo>` → `.agents/plugins/arcana/`) install and uninstall
    scripts, keeping `copilot/skills/` in place.
- **Handoff checkpoint**: `specs/SPEC-NNN-handoff.md`, from the new
  `templates/HANDOFF-template.md`, records where the workflow stopped (phase
  and state, one Next Action, in-flight tasks and which tool holds each, IDs
  waiting on the human, notes, and a session log) so a different coding agent
  (Claude Code, Copilot, Codex, Gemini CLI, or another) can continue without the
  previous conversation. It records progress only and grants no approvals
  (ADR-008).
- `scripts/validate.py` checks the handoff template, that `spec-driver` embeds
  it verbatim, that its phase rows match the workflow, and that the engineer
  and `qa-engineer` roles reference the handoff file.

### Changed

- `spec-driver` (agent and skill): resumes from an existing handoff file before
  Phase 0, creates it in Phase 1, and updates it at every phase boundary, at the
  Phase 3 gate, and before a session ends with work unfinished. The skill's
  workflow status check reads the handoff file before falling back to the spec's
  Status. The phase list is unchanged.
- Engineer roles (`backend`, `frontend`, `mobile-app`, `data`, `ml`, `ai`,
  `platform`) and `qa-engineer`: read the handoff file before starting, claim
  tasks under In Flight, and update it before stopping (or report to the
  orchestrator that spawned them).
- README documents Google Antigravity setup and switching coding agents
  mid-feature.
- Cleaned up duplicated lines in `README.md` Files tree and `CONTRIBUTING.md`
  validator description.

## [5.0.0] - 2026-12-10

### Added

- **Design Review template** (`templates/DESIGN-REVIEW-template.md`) and records
  under `docs/design-review/DR-NNN-{slug}.md`: topic registration (sprint,
  duration, presenter, type), key discussions in the
  `<Decision> which impacts <Blast Radius> so that <Benefits> at the cost of
  <Costs>` form, outcome, and `DesignReviewed` / `DesignReviewExempted` status.
  `software-architect` registers one for every Epic and ADR.
- `scripts/validate.py` checks the three record templates, every record, that
  the templates do not name the tool, and that no Markdown file carries
  organisation-specific terms.
- **Spec template aligned with the record templates**: metadata gains `Epic`,
  `Budget`, `Design Review`, and `Approver`; Technical Design gains
  `### Rollout & Rollback`; the Decision Records table lists ADRs, SDRs, and
  Design Review records with SDR expiry and review session date; a budget change
  needs a Design Review.
- Industry practice in the templates: ADR decision drivers, confirmation, pros
  and cons per option; SDR risk owner, risk treatment, residual rating, CVSS and
  exposure, control-framework mapping, and early re-evaluation triggers; Design
  Review summary, design-readiness checklist, rationale and dissent, and action
  items with owners.

### Changed

- **BREAKING**: the ADR template follows the common ADR format (Nygard, MADR): Title,
  Status, Context with decision drivers, Decision (what and why), Consequences
  (positive, negative, long-term impacts, confirmation), Alternatives Considered
  with pros and cons. Reversibility is folded into long-term impacts.
- **BREAKING**: the SDR template follows a standard risk-exception format. Types are
  now Deviation and Risk Acceptance (Control and Exception are removed), with
  finding source, risk owner, approver, remediation ticket, expiry (at most 12
  months), justification, risk assessment (method, treatment, inherent and
  residual rating), mitigation actions mapped to a control framework, and a
  first-line review checklist. `Review by` is now `Expiry`. Security design choices (auth model,
  crypto) are ADRs.
- Existing records were migrated to the new formats; SDR-001 and SDR-002 are now
  Risk Acceptances. ADR-004 is superseded by ADR-007.
- Migration: forks that embed the ADR, SDR, or spec template in their own roles
  must adopt the new templates, rename `Review by` to `Expiry`, and replace SDR
  types Control and Exception with Deviation or Risk Acceptance (security design
  choices become ADRs), or `scripts/validate.py` fails.

## [4.0.0] - 2026-11-28

### Added

- **Declared Defaults**: a `## Declared Defaults` section in the spec template
  (`templates/SPEC-template.md`) with stable `DF-` rows (decision, default
  chosen, chosen by, why, alternatives, reversibility, status). It lists every
  value or behaviour an agent chose because the request did not state it
  (ADR-006, SPEC-001).
- `spec-driver` defaults sweep before the Phase 3 gate over fixed categories
  (limits and timeouts, pagination, retention, session lifetime, error and retry
  behaviour, rate limits, libraries and versions, formats, naming, locale).
- `scripts/validate.py` checks the template section, the `spec-driver` rules,
  and that engineer, `code-reviewer`, and `qa-engineer` roles mention `DF-`.

### Changed

- **BREAKING**: the spec template gains a required `## Declared Defaults`
  section, and the Phase 3 gate does not pass while any `DF-` row is
  `Unconfirmed`. Forks that embed the template or `spec-driver` must add the
  section and rules or `scripts/validate.py` fails. Existing specs gain the
  section the next time they pass through the gate.
- `product-manager`, `software-architect`, `platform-architect`,
  `devsecops-architect`: add a `DF-` row for every unstated choice (checklists
  updated).
- Engineer roles (`backend`, `frontend`, `mobile-app`, `data`, `ml`, `ai`,
  `platform`): record values the spec leaves undefined as `DF-` rows in
  Implementation Notes.
- `code-reviewer` and `qa-engineer` report constants, config defaults, and
  fallback behaviours with no source in the spec as "Undeclared default"
  findings and deviations.
- Phase 8 sign-off confirms no `DF-` row is `Unconfirmed`. The phase list is
  unchanged.
- README documents Declared Defaults and the updated gate.

## [3.0.0] - 2026-11-09

### Added

- **Security Decision Records (SDRs)**: `templates/SDR-template.md` and
  `docs/sdr/`. An SDR records a security control, a risk acceptance, or an
  exception, with threats addressed, standard mapping, residual risk, a named
  approver, and a `Review by` date. Owned by `devsecops-architect`.
- `templates/ADR-template.md`: canonical ADR shape (adds Deciders, Related,
  Reversibility, Decision Drivers, and Confirmation to the previous template).
- `docs/adr/` and `docs/sdr/` seeded with Arcana's own decisions (ADR-001–005,
  SDR-001–002).
- Spec template: `## Decision Records` table and `### Research & Assumptions`
  under Technical Design.
- `scripts/validate.py` checks the ADR and SDR templates, that the owning
  roles embed them verbatim, and that every record under `docs/adr/` and
  `docs/sdr/` has a valid name, title, sections, metadata, status, and (for SDR
  Risk Acceptance and Exception) a review date.

### Changed

- **BREAKING**: project renamed from CoreSpec to Arcana (ADR-005). The Claude Code
  plugin and marketplace ID is now `arcana` (install with
  `/plugin install arcana@arcana`); update any `corespec` entries in
  `extraKnownMarketplaces` and `enabledPlugins`. The repository moves to
  `Htunn/Arcana`. Agent and skill names are unchanged.
- `spec-driver`: drafts ADRs and SDRs as `Proposed` in Phase 2 and accepts them
  with the spec at the Phase 3 gate. Adds a requirements quality check before
  the consistency pass, a task-list coverage analysis at the start of Phase 5,
  and records Phase 6 risk acceptances as SDRs. Phase 8 confirms all records are
  `Accepted` and no SDR is past its `Review by` date. The phase list is
  unchanged.
- `software-architect`, `platform-architect`: ADR guidance covers when to write
  one, lifecycle, and supersession; constitution exceptions are now ADRs rather
  than a `## Constitution Exceptions` spec section.
- `code-reviewer` checks code against `Accepted` ADRs and SDRs and flags lapsed
  SDR review dates.
- Open questions (`OQ-` items, `[NEEDS CLARIFICATION]` markers, and questions
  `spec-driver` asks you) now list 2–4 options with one recommendation prefilled
  as the default answer; you confirm it, pick another option, or write a custom
  answer. Proposed ADRs and SDRs prefill their Decision with the recommendation.
- README documents SDRs and maps Arcana's phases to GitHub Spec Kit steps.

## [2.0.0] - 2026-10-28

### Added

- `templates/constitution.md`: optional `specs/CONSTITUTION.md` of
  non-negotiable project principles, checked by `spec-driver` and the
  architects, with a recorded-exception path.
- `templates/SPEC-template.md`: canonical spec shape.
- `scripts/validate.py` and `.github/workflows/validate.yml`: CI that checks
  front-matter, agent/skill pairing, the Git Commit Policy section, spec
  template sections, and that the `spec-driver` phases match across the agent,
  skill, and README.
- `mobile-app-engineer` agent and Copilot Agent Skill: implements iOS, Android,
  React Native, and Flutter apps from an approved spec — offline-first sync,
  push notifications, permissions, secure on-device storage, accessibility,
  and store release builds. Complements `frontend-engineer` (web). Wired into
  the `spec-driver` Implementation phase.

### Changed

- Spec template (`templates/SPEC-template.md`, mirrored in `software-architect`
  and `product-manager`): stable IDs (`G-`, `NG-`, `US-`, `AC-`, `OQ-`) with
  each criterion citing its story, `[NEEDS CLARIFICATION: …]` markers instead
  of guessing, `Superseded` / `Deprecated` statuses, and a `Change Log` for
  edits after approval. `qa-engineer` test plans and coverage tables cite `AC-`
  IDs.
- `spec-driver` adds a consistency pass before the human gate (contradictions
  between design, infrastructure, and security; unresolved markers), a task
  breakdown (`SPEC-NNN-tasks.md`, contracts → tests → implementation, `[P]`
  parallel markers) at the start of Phase 5, an existing-spec update path
  (Change Log, re-approval, `Superseded`), and an optional `spec/NNN-slug`
  branch-and-PR convention.
- **BREAKING**: `spec-driver` workflow is now ten phases (0–9) and identical across the
  Claude Code agent, the Copilot skill, and the README. New Phase 6
  (Security & Code Review) runs `code-reviewer` and, when the spec exposes a
  reachable surface and the user confirms an authorised scope, `pentester`
  before QA. QA, sign-off, and release prep move to Phases 7–9.
- `spec-driver` now delegates the business sections of the spec to
  `product-manager` (Phase 1) and no longer asks `software-architect` to
  rewrite them.

### Fixed

- `spec-driver` never spawned `ai-engineer`; AI/LLM work now has an
  Implementation-phase branch.
- `spec-driver` front-matter description listed only backend, frontend, and
  platform engineers; it now lists every role in the workflow.
- Phase counts disagreed across the agent (0–8), the Copilot skill ("eight
  phases"), and the README ("nine phases").

## [1.0.0] - 2026-10-18

### Added

- `data-engineer` agent and Copilot Agent Skill: implements data pipelines
  (batch and streaming), warehouse/lakehouse models, orchestration, data
  quality checks, and data contracts from an approved spec. Wired into the
  `spec-driver` Implementation phase.
- `ml-engineer` agent and Copilot Agent Skill: implements feature pipelines,
  reproducible training, evaluation gates, model registry, batch/online
  serving, and drift monitoring from an approved spec. Complements
  `ai-engineer` (LLM systems). Wired into the `spec-driver` Implementation
  phase.
- **Git Commit Policy** section in every agent and skill: no `Co-authored-by:`
  trailers or "Generated with …" footers for Claude, Copilot, or any AI tool;
  commits authored only by the configured git identity; repository rules
  (Conventional Commits, DCO, signed commits) respected.
- `install.sh` disables Claude Code AI commit/PR attribution by default
  (`attribution` + legacy `includeCoAuthoredBy` in `settings.json`, merged with
  `jq`); opt out with `--keep-attribution`.
- `--project <repo>` option for all install/uninstall scripts to install into a
  repository (`.claude/agents/`, `.github/skills/`, `.claude/skills/`).
- Installers honor `CLAUDE_CONFIG_DIR`.
- Claude Code plugin and marketplace manifests (`.claude-plugin/`) so the repo
  can be installed with `/plugin install corespec@corespec` or allow-listed
  through managed settings.
- `enterprise/managed-settings.json` and `enterprise/vscode-settings.json`
  templates for organization-wide rollout.
- Skill frontmatter aligned with the Agent Skills specification: `license`,
  `metadata`, and `argument-hint` on every skill.
- README sections on commit attribution policy and enterprise deployment.
- `LICENSE` — MIT License.
- `SECURITY.md` — vulnerability disclosure policy covering both the install
  shell scripts and the agent/skill definitions (prompt-injection scope).
- `CONTRIBUTING.md` — contribution workflow and guidance for adding new roles.
- `.gitignore` — excludes OS files, editor files, and common secret file
  patterns.
- `.github/workflows/shellcheck.yml` — CI lint for all shell scripts on every
  push/PR.
- `.github/dependabot.yml` — automated updates for GitHub Actions dependencies.
- License, Security, and Contributing sections in README, plus License and
  ShellCheck status badges.

### Fixed

- Invalid YAML frontmatter in `agents/pentester.md` and the `backend-engineer`,
  `frontend-engineer`, and `spec-driver` skills (unquoted `: ` in
  `description`), which caused clients to skip or mis-read those files.

### Changed

- All agents use `model: inherit` instead of `model: sonnet`, so they follow
  the session model and the organization's `availableModels` / provider policy.
- `release-engineer` skill no longer suggests a `Co-Authored-By:` footer.
- **BREAKING**: `install-copilot.sh` / `uninstall-copilot.sh` no longer take a
  project path argument and no longer write to `.github/skills/` in a target
  repo. Skills are now installed globally at the user-profile level — mirroring
  how `install.sh` already installs Claude agents to `~/.claude/agents` — to
  `~/.copilot/skills/`, `~/.claude/skills/`, and `~/.agents/skills/`, so they
  are available in every project without a per-repo install step. Run
  `./uninstall-copilot.sh` once with the previous version of the script to
  clean up any existing `.github/skills/` installs before upgrading.
  Repository installs are available through the explicit `--project <repo>`
  flag.

### Removed

- `linkedin-writer` and `blog-writer` agents (`agents/linkedin-writer.md`,
  `agents/blog-writer.md`) and their Copilot Agent Skills
  (`copilot/skills/linkedin-writer/`, `copilot/skills/blog-writer/`). The
  optional Phase 9 (Claude Code) / Phase 8 (Copilot) "Communication" step has
  been removed from the `spec-driver` workflow accordingly.

## [0.2.0] - 2026-09-14

### Added

- GitHub Copilot Agent Skills for all 16 roles (`copilot/skills/<role>/SKILL.md`).
  Each skill is invokable via `/<role-name>` slash commands in Copilot Agent Mode
  without loading any always-on context.
- Heavy-output roles — `software-architect`, `platform-architect`,
  `devsecops-architect`, `code-reviewer`, `pentester`, `ai-engineer`,
  `qa-engineer`, and `release-engineer` — declare `context: fork` in their skill
  frontmatter to run in an isolated subagent context, preventing context pollution
  across turns.
- Product Manager agent (`agents/product-manager.md`) for user story writing,
  acceptance criteria, backlog prioritisation, and RICE/MoSCoW scoring.
- Code Reviewer agent (`agents/code-reviewer.md`) with a structured review
  checklist across correctness, security, performance, and maintainability.
- AI Engineer agent (`agents/ai-engineer.md`) covering prompt engineering, RAG
  pipeline design, evaluation harnesses, and LLM cost/latency trade-off analysis.
- README workflow diagram, spec writing guide (how to write a good spec), and ADR
  (Architecture Decision Record) writing guide.

### Changed

- **BREAKING**: Copilot integration now uses Agent Skills exclusively. The
  always-on `.github/instructions/` context-injection layer has been removed.
  Any project that previously ran `install-copilot.sh` must re-run it after
  upgrading; the old `.github/instructions/` directory and
  `.github/copilot-instructions.md` will remain on disk until
  `uninstall-copilot.sh` is run.
- `install-copilot.sh` simplified: installs only `copilot/skills/` →
  `.github/skills/<role>/SKILL.md`. The previous instructions-install code path
  is removed.
- `uninstall-copilot.sh` simplified: removes only `.github/skills/`. The previous
  instructions-removal code path is removed.

### Removed

- `copilot/instructions/` — all 15 role instruction files superseded by Agent
  Skills.
- `copilot/copilot-instructions.md` — the global always-on instructions file.
- `copilot/vscode-settings-snippet.json` — no longer needed with the skills-only
  workflow.

## [0.1.0] - 2026-09-14

### Added

- Spec-driven development workflow with 13 Claude Code agents: `spec-driver`,
  `software-architect`, `platform-architect`, `devsecops-architect`,
  `backend-engineer`, `frontend-engineer`, `qa-engineer`, `release-engineer`,
  `platform-engineer`, `linkedin-writer`, `blog-writer`, `pentester`, and
  `software-architect`.
- `install.sh` and `uninstall.sh` scripts to symlink agent files into
  `.claude/agents/` for Claude Code multi-agent use.
- Release Engineer agent with Mermaid sequence diagram generation for release
  notes, migration guides, deployment flows, and rollback documentation.
- Senior Pentester agent covering OWASP Top 10, threat modelling, CVE triage, and
  structured penetration test reports.

[Unreleased]: https://github.com/Htunn/Arcana/compare/v5.2.0...HEAD
[5.2.0]: https://github.com/Htunn/Arcana/compare/v5.1.0...v5.2.0
[5.1.0]: https://github.com/Htunn/Arcana/compare/v5.0.0...v5.1.0
[5.0.0]: https://github.com/Htunn/Arcana/compare/v4.0.0...v5.0.0
[4.0.0]: https://github.com/Htunn/Arcana/compare/v3.0.0...v4.0.0
[3.0.0]: https://github.com/Htunn/Arcana/compare/v2.0.0...v3.0.0
[2.0.0]: https://github.com/Htunn/Arcana/compare/v1.0.0...v2.0.0
[1.0.0]: https://github.com/Htunn/Arcana/compare/v0.2.0...v1.0.0
[0.2.0]: https://github.com/htunn/spec-driven-development/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/htunn/spec-driven-development/releases/tag/v0.1.0
