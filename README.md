# Arcana

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Validate](https://github.com/Htunn/Arcana/actions/workflows/validate.yml/badge.svg)](https://github.com/Htunn/Arcana/actions/workflows/validate.yml)
[![ShellCheck](https://github.com/Htunn/Arcana/actions/workflows/shellcheck.yml/badge.svg)](https://github.com/Htunn/Arcana/actions/workflows/shellcheck.yml)
![Git Clones](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/Htunn/Arcana/badges/clones-badge.json)

**Arcana** — *The Spec-Driven Development Framework for AI Agents*

A set of shared role definitions implementing a spec-driven development workflow.
Supports three AI coding platforms: **Claude Code** (fully automated orchestration), **GitHub Copilot** (manual checklist workflow), and **Google Antigravity** (native plugin with parallel subagents and always-on rules).

## What is Spec-Driven Development?

Spec-Driven Development is a workflow discipline built on one rule: the specification is written and approved before a single line of production code is written.

The core idea is to separate the conversation about *what* to build from the act of *building it*. Before any engineer touches the codebase, three architects work in parallel to answer three different questions about the same feature:

- **Software architect** — What are the user stories, acceptance criteria, API contracts, and data model?
- **Platform architect** — How does this scale, where does it run, what are the SLOs, and what breaks under load?
- **DevSecOps architect** — What is the threat model, how is data classified, what compliance controls apply?

The result is a single spec file that captures all three views. A human reviews it and explicitly approves it. Only then do engineers implement — and QA validates against the spec, not against whatever was shipped.

This sequence matters because the cost of changing a spec is near zero; the cost of changing working code is not. The workflow forces the expensive decisions (scope, contracts, security posture, infrastructure choices) to happen when they are cheap to revisit.

## When to use it

**Use the full workflow when:**

- The feature touches more than one service, team, or codebase boundary. Parallel architects surface contradictions before they become bugs.
- There are security or compliance requirements. The devsecops-architect produces a structured threat model and compliance checklist as part of the spec, not as an afterthought.
- The feature involves new infrastructure — new cloud resources, containers, pipelines, or observability config. The platform-architect designs it alongside the software contract so the two are consistent.
- You need an audit trail. A signed-off spec file is a permanent record of what was agreed, who approved it, and what deviations were accepted during implementation.
- The work is non-trivial and will outlive the person who built it. Specs are the cheapest form of documentation because they are written before the implementation makes certain decisions feel obvious.

**Use individual agents directly when:**

- You need a quick architecture review, threat model, or test plan for an existing feature without running the full orchestrated flow.
- You have an approved spec and just want to hand it to a single engineer or QA agent.
- You want to generate a release changelog from a completed feature.

**Skip the workflow entirely when:**

- The change is a one-file fix, a typo, a dependency bump, or anything that takes less time to do than to specify. The workflow is not a gate for trivial changes — it is scaffolding for decisions that are hard to reverse.

## Roles

| Agent | Role | Responsibility |
|-------|------|----------------|
| `spec-driver` | Orchestrator | Runs the full workflow end-to-end |
| `product-manager` | Senior Product Manager | Problem statements, user personas, user stories, acceptance criteria, success metrics |
| `software-architect` | Software Architect | Feature specs, API contracts, ADRs, Design Review records, data models |
| `platform-architect` | Platform Architect | Infrastructure, SLOs, observability, deployment |
| `devsecops-architect` | DevSecOps Architect | Threat model, auth, compliance, CI/CD security gates, SDRs (deviations and risk acceptances) |
| `backend-engineer` | Senior Backend SE | Implements server-side from approved spec |
| `frontend-engineer` | Senior Frontend SE | Implements UI from approved spec |
| `mobile-app-engineer` | Senior Mobile App Engineer | iOS, Android, React Native, and Flutter apps: offline-first sync, push, permissions, secure on-device storage, store release builds, implemented from an approved spec |
| `qa-engineer` | Senior QA Engineer | Test plans, spec validation, deviation reports |
| `release-engineer` | Senior Release Engineer | Conventional commits, changelog, SemVer, release notes, docs |
| `data-engineer` | Senior Data Engineer | Data pipelines (batch and streaming), dbt/Spark/Airflow, dimensional modelling, data quality, data contracts, implemented from an approved spec |
| `ml-engineer` | Senior ML Engineer | Feature pipelines, reproducible training, evaluation gates, model registry, batch/online serving, drift monitoring, implemented from an approved spec |
| `platform-engineer` | Senior Platform Engineer | Shell/PowerShell, Docker, Kubernetes, Helm, AWS/Azure/GCP CLI, ArgoCD, Grafana, Prometheus |
| `pentester` | Senior Penetration Tester | CVSSv3-scored findings, PoC, remediation — web, API, OAuth/OIDC/SAML, JWT, Chrome extensions |
| `code-reviewer` | Senior Code Reviewer | Security vulnerabilities, refactoring opportunities, and maintainability audit with severity-rated findings |
| `ai-engineer` | Senior AI Engineer | LLM system design and debugging across four layers: Prompt, Context, Harness, and Loop Engineering |

## Claude Code

### Requirements

- [Claude Code](https://claude.ai/code) installed
- SSH access to this repository (for install/updates)

### Install

```bash
git clone git@github.com:Htunn/Arcana.git
cd Arcana
chmod +x install.sh
./install.sh
```

Restart Claude Code. The agents are now available in every project.

The installer also disables Claude Code's AI commit/PR attribution by merging this into `${CLAUDE_CONFIG_DIR:-~/.claude}/settings.json` (requires `jq` when the file already exists):

```json
{ "attribution": { "commit": "", "pr": "", "sessionUrl": false }, "includeCoAuthoredBy": false }
```

Pass `--keep-attribution` to skip attribution changes, or `--no-hooks` to skip installing the `SessionStart`/`Stop` handoff hooks (which discover colocated `SPEC-NNN-handoff.md` files and issue a single-pass `Stop` reminder when a spec modified in the session lacks a handoff update). To install into a repository instead of your user profile (so the whole team gets the agents and hooks when they clone it), run `./install.sh --project /path/to/repo` and commit `.claude/agents/`, `.claude/hooks/`, and `.claude/settings.json`.

### Update

```bash
cd Arcana
git pull
./install.sh
```

### Uninstall

```bash
./uninstall.sh
```

---

## GitHub Copilot

All roles are available as **GitHub Copilot Agent Skills** — invokable via `/skill-name` slash commands in Copilot Agent Mode. Skills are installed **globally** at the user-profile level, so they are available in every project without a per-repo install step. The install script writes each skill to the personal skill locations recognized across agent harnesses:

- `~/.copilot/skills/<name>/SKILL.md`
- `~/.claude/skills/<name>/SKILL.md`
- `~/.agents/skills/<name>/SKILL.md`

The `spec-driver` orchestrator (which auto-runs phases in Claude Code) becomes the `/spec-driver` skill — a phase-by-phase workflow guide you follow manually in Copilot Chat.

### Requirements

- GitHub Copilot subscription with Agent Mode enabled in VS Code

### Install

Run from the cloned repo — no project path needed, this installs once for your user account:

```bash
./install-copilot.sh
```

This creates `<name>/SKILL.md` for all 16 roles under each of the global skill directories listed above (`~/.claude` honors `CLAUDE_CONFIG_DIR`).

To install into a repository instead, run `./install-copilot.sh --project /path/to/repo`; skills are written to `.github/skills/` and `.claude/skills/`, along with the always-on handoff rule (`.github/instructions/arcana-handoff.instructions.md`) and Agent Hooks (`.github/hooks/arcana-handoff.json` + scripts — pass `--no-hooks` to skip hooks).

### Update

```bash
cd Arcana
git pull
./install-copilot.sh
```

### Uninstall

```bash
./uninstall-copilot.sh
```

### Usage

Invoke any role as a slash command in Copilot Agent Mode:

```
/spec-driver
Help me start a new feature.
```

```
/software-architect
#file:specs/SPEC-003-notifications.md
Fill in the full technical design for this feature.
```

```
/code-reviewer
Review src/auth/ for security vulnerabilities and maintainability issues.
```

```
/product-manager
I want to add a notification system. The affected users are...
```

```
/ai-engineer
#file:specs/SPEC-005-rag-pipeline.md
Diagnose why the retrieval recall is below 60%.
```

### Available skills

| Skill | Command | `context: fork` |
|-------|---------|----------------|
| Spec-Driven workflow guide | `/spec-driver` | No |
| Product Manager | `/product-manager` | No |
| Software Architect | `/software-architect` | Yes |
| Platform Architect | `/platform-architect` | Yes |
| DevSecOps Architect | `/devsecops-architect` | Yes |
| Backend Engineer | `/backend-engineer` | Yes |
| Frontend Engineer | `/frontend-engineer` | Yes |
| Mobile App Engineer | `/mobile-app-engineer` | Yes |
| QA Engineer | `/qa-engineer` | Yes |
| Data Engineer | `/data-engineer` | Yes |
| ML Engineer | `/ml-engineer` | Yes |
| Platform Engineer | `/platform-engineer` | No |
| Release Engineer | `/release-engineer` | No |
| Code Reviewer | `/code-reviewer` | Yes |
| AI Engineer | `/ai-engineer` | Yes |
| Pentester | `/pentester` | Yes |

Skills marked `context: fork` run in an isolated subagent — their output stays out of your main chat context, which keeps the session clean for heavy analysis or multi-file generation tasks.

Skill frontmatter follows the [Agent Skills specification](https://agentskills.io/specification) (`name`, `description`, `license`, `metadata`) plus two client extensions: `argument-hint` (VS Code and Claude Code) and `context: fork` (Claude Code). Strip the two extensions if you upload a skill to claude.ai or the Skills API, which accept only spec fields.

### Platform Capability Comparison

| Capability | Claude Code | GitHub Copilot | Google Antigravity |
|---|---|---|---|
| Parallel architect spawning | Automatic | Three manual `/skill` calls in separate tabs | Automatic (`invoke_subagent`) |
| Phase auto-progression | Automatic | Manual — one `/skill` call per phase | Automatic (`spec-driver` primary agent) |
| Enforced Phase 3 review gate | Orchestrator halts + `SessionStart`/`Stop` hooks | Developer-enforced + always-on `.github/instructions/` & hooks (project install) | Orchestrator halts + `rules/AGENTS.md` + `SessionStart`/`Stop` hooks |
| Per-role model selection | `model: inherit` (follows the session / org-allowed model) | Global VS Code setting only | `model: inherit` |
| Isolated subagent execution | `Agent` tool | `context: fork` in skills | `invoke_subagent` |

---

## Google Antigravity

Arcana ships a native **Google Antigravity plugin** that bundles:

- `plugin.json` — native Antigravity plugin manifest (`antigravity/plugin.json`)
- `hooks.json` & `hooks/arcana_hook.py` — enabled-by-default `SessionStart` and `Stop` lifecycle hooks (fail-open, single-pass `continuationActive` guard; opt out by setting `"enabled": false` in `hooks.json`)
- `scripts/spec_status.py` — pure Python stdlib helper for recursive spec/handoff discovery (`status`) and duplicate-skill checks (`duplicates`)
- `rules/AGENTS.md` — always-on workflow guardrails (spec-first, colocated `SPEC-NNN-handoff.md` creation/update even outside `/spec-driver`, Phase 3 gate, no AI commit attribution, security hygiene)
- `agents/*.md` — 16 custom subagents synced from `agents/*.md` (`antigravity/agents/`, generated by `scripts/sync_antigravity.py` with CI drift checking)
- `skills/*/SKILL.md` — all 16 skills assembled from `copilot/skills/`

### Requirements

- Google Antigravity (App, IDE, or `agy` CLI)

### Install

User scope (installs to `~/.gemini/config/plugins/arcana/`, honors `ANTIGRAVITY_CONFIG_DIR`):

```bash
./install-antigravity.sh
```

Project scope (installs to `<repo>/.agents/plugins/arcana/` so you can commit it for the whole team):

```bash
./install-antigravity.sh --project /path/to/repo
```

> **Note:** `install-copilot.sh` also writes Arcana skills into `~/.agents/skills/` (which Antigravity scans as a cross-tool fallback and can shadow newer plugin copies). `install-antigravity.sh` warns about duplicates without deleting them; pass `--prune-agents-skills` to remove Arcana-provenance-verified duplicates (symlinks and unrecognized custom skills are never deleted), or pass `--skip-agents-skills` to `./install-copilot.sh`.

To inspect all specs and colocated handoffs across nested or gitignored folders (such as `specs/` or `docs/specs/`):

```bash
python3 -B scripts/spec_status.py status --root . --check-duplicates
```

If the `agy` CLI is installed, you can validate the installed plugin locally:

```bash
agy plugin validate --strict ~/.gemini/config/plugins/arcana
```

### Update

```bash
cd Arcana
git pull
./install-antigravity.sh
```

### Uninstall

```bash
./uninstall-antigravity.sh
# or for a project install:
./uninstall-antigravity.sh --project /path/to/repo
```

### Usage

Enable or manage the plugin under **Customizations / Plugins** in Antigravity. Select `spec-driver` directly (it sets `mainAgent: true`) or invoke any skill via `/<skill-name>`:

```
Use spec-driver to start a spec for [feature description]
```

## Workflow (Claude Code)

### Full spec-driven flow (start here for any non-trivial feature)

Tell Claude in any project:

```
Use spec-driver to implement [feature description]
```

The `spec-driver` orchestrator will run through these phases automatically:

```
Phase 0  Requirements capture           — spec-driver asks you clarifying questions
Phase 1  Spec file created              — product-manager writes specs/SPEC-NNN-{slug}.md business sections
Phase 2  Architects work in parallel    — software + platform + devsecops
Phase 3  Human review gate             — you approve before any code is written
Phase 4  Test plan (optional)           — qa-engineer creates test cases from criteria
Phase 5  Implementation                 — backend + frontend + mobile + data + ml + ai + platform engineers in parallel
Phase 6  Security & code review         — code-reviewer always; pentester when the spec exposes a reachable surface
Phase 7  QA validation                  — qa-engineer produces deviation report
Phase 8  Spec signed off               — Status: Implemented
Phase 9  Release preparation            — release-engineer: SemVer, changelog, commit message, release notes
```

### Use individual agents directly

```
# Frame a problem and write the business sections of a spec
Use product-manager to gather requirements for the new notifications feature

# Write or update a spec
Use software-architect to design the authentication feature

# Review infrastructure requirements for an existing spec
Use platform-architect to review specs/SPEC-003-notifications.md

# Security review before implementation
Use devsecops-architect to threat-model specs/SPEC-003-notifications.md

# Implement from an approved spec
Use backend-engineer to implement specs/SPEC-003-notifications.md

# Implement data pipelines and models from an approved spec
Use data-engineer to implement specs/SPEC-006-events-pipeline.md

# Implement model training, evaluation, and serving from an approved spec
Use ml-engineer to implement specs/SPEC-007-churn-model.md

# Implement an iOS/Android app from an approved spec
Use mobile-app-engineer to implement specs/SPEC-008-mobile-checkout.md

# Validate implementation against spec
Use qa-engineer to validate the implementation against specs/SPEC-003-notifications.md

# Review code for security, refactoring needs, and maintainability
Use code-reviewer to review src/auth/

# Build or debug an LLM feature using the four-layer framework
Use ai-engineer to implement specs/SPEC-005-rag-pipeline.md
```

## Spec directory convention

```
{project-root}/
  specs/
    CONSTITUTION.md             # optional: non-negotiable project principles (see templates/constitution.md)
    SPEC-001-{slug}.md          # feature spec (all architect sections)
    SPEC-001-tasks.md           # task breakdown derived from the approved spec
    SPEC-001-test-plan.md       # test cases mapped to acceptance criteria
    SPEC-001-review.md          # code-review (and pentest) findings
    SPEC-001-deviations.md      # QA deviation report
    SPEC-001-handoff.md         # where the workflow stopped and what to do next, for whichever agent picks it up
  docs/
    adr/
      ADR-001-{slug}.md         # Architecture Decision Records (software + platform architects)
    sdr/
      SDR-001-{slug}.md         # Security Decision Records: deviations and risk acceptances (devsecops-architect)
    design-review/
      DR-001-{slug}.md          # Design Review records for Epics and ADRs (software-architect)
```

The spec itself follows [templates/SPEC-template.md](templates/SPEC-template.md). Every goal, non-goal, story, criterion, and open question has a stable ID (`G-`, `NG-`, `US-`, `AC-`, `OQ-`); tasks, test cases, and deviations cite the `AC-` IDs, so any criterion can be traced to its tasks and tests. The spec's `## Decision Records` table lists the ADRs, SDRs, and Design Review records it created or depends on, with each SDR's expiry and each review's session date. Its metadata carries the `Epic`, `Budget`, `Design Review` status, and `Approver`, and its Technical Design includes a `### Rollout & Rollback` section that feeds the Design Review readiness check. Its `## Declared Defaults` table lists every value or behaviour an agent chose because the request did not state it (see [Declared defaults](#declared-defaults)).

### How this maps to GitHub Spec Kit

Arcana keeps the same spec-first discipline as [GitHub Spec Kit](https://github.com/github/spec-kit) but uses a single spec file and a mandatory human gate (ADR-002).

| Spec Kit step | Arcana equivalent |
|---------------|---------------------|
| Constitution | Optional `specs/CONSTITUTION.md` (Phase 0), exceptions recorded as ADR/SDR |
| Specify | Phases 0–1: `product-manager`, with `[NEEDS CLARIFICATION]` markers |
| Clarify | Phase 0 questions and the open-questions loop before the gate |
| Plan (research, data model, contracts) | Phase 2: Technical Design with `### Research & Assumptions`, plus ADRs, SDRs, and Design Review records |
| Checklist ("unit tests" for requirements) | Requirements quality check in Phase 2 |
| Analyze | Consistency pass before the gate; coverage analysis of the task list at the start of Phase 5 |
| Tasks | `SPEC-NNN-tasks.md`, contracts → tests → implementation, `[P]` for parallel |
| Implement | Phase 5, then review (6), QA (7), sign-off (8), release (9) |

## How the Workflow Works

The workflow has ten phases (0–9). The first four exist to make the rest cheaper and more predictable: define the problem, write the spec, and get a human to approve it before any code exists.

```
┌──────────────────────────────────────────────────────────────────┐
│  DEFINE                                                          │
│                                                                  │
│  Phase 0 ── Requirements capture (spec-driver asks you)          │
│  Phase 1 ── Spec stub created    (product-manager)               │
│  Phase 2 ── Architects in parallel                               │
│               software-architect   (technical design)            │
│               platform-architect   (infrastructure & SLOs)       │
│               devsecops-architect  (threat model & compliance)   │
│  Phase 3 ── ⛔ HUMAN REVIEW GATE — spec approved or rework       │
├──────────────────────────────────────────────────────────────────┤
│  BUILD                                                           │
│                                                                  │
│  Phase 4 ── Test plan (qa-engineer, optional)                    │
│  Phase 5 ── Implementation in parallel                           │
│               backend-engineer      (API, DB, business logic)    │
│               frontend-engineer     (UI, state, API wiring)      │
│               mobile-app-engineer   (iOS/Android, offline)       │
│               data-engineer         (pipelines, models, quality) │
│               ml-engineer           (training, eval, serving)    │
│               ai-engineer           (RAG, agents, LLM features)  │
│               platform-engineer     (infra, containers, CI/CD)   │
│  Phase 6 ── Security & code review (code-reviewer, pentester)    │
│  Phase 7 ── QA validation against spec (qa-engineer)             │
│  Phase 8 ── Spec signed off — Status: Implemented                │
├──────────────────────────────────────────────────────────────────┤
│  SHIP                                                            │
│                                                                  │
│  Phase 9 ── Release prep (release-engineer)                      │
└──────────────────────────────────────────────────────────────────┘
```

### What each role owns

| Phase | Role | Output |
|-------|------|--------|
| 0 | spec-driver | Asks the discovery questions and confirms them with you |
| 1 | product-manager | Problem statement, user personas, user stories, acceptance criteria, success metrics |
| 2 | software-architect | Technical design, API contracts, data model, sequence diagrams, research & assumptions, ADRs |
| 2 | platform-architect | Infrastructure & Operations section: compute, SLOs, observability, deployment; ADRs for costly-to-reverse infrastructure choices |
| 2 | devsecops-architect | Security Requirements section: STRIDE, auth, data classification, CI/CD gates; SDRs for deviations and accepted risk |
| 3 | **You** | Review the completed spec, its decision records, and its declared defaults, then explicitly approve (records become `Accepted`, defaults `Confirmed`) |
| 4 | qa-engineer | Test plan mapping every acceptance criterion to test cases |
| 5 | backend / frontend / mobile / data / ml / ai / platform engineers | Implementation that matches the spec exactly |
| 6 | code-reviewer (+ pentester when in scope) | `SPEC-NNN-review.md` — severity-rated security, refactoring, and maintainability findings |
| 7 | qa-engineer | Deviation report — Pass/Fail/Gap per acceptance criterion, plus undeclared defaults |
| 8 | **You** | Sign off: Status → Implemented |
| 9 | release-engineer | Conventional commit, CHANGELOG entry, SemVer bump, release notes |

### Why Phase 3 is non-negotiable

The review gate exists because this is the last moment when changes are cheap. Once engineers start, every contradiction in the spec becomes a context switch, a re-review, or a production incident. The gate is not bureaucracy — it is the point where the cost curve bends.

A spec that passes Phase 3 must have:
- No open questions and no `[NEEDS CLARIFICATION]` markers
- All acceptance criteria in testable Given/When/Then form, each citing its user story
- Infrastructure section present
- Security section present (threat model + auth + data classification)
- A clean consistency pass: no contradictions between design, infrastructure, and security, and no conflict with the project constitution (or a recorded exception)
- Every significant decision recorded as an ADR or SDR, and every Epic and ADR registered for Design Review, all listed under Decision Records, with costly-to-reverse choices and accepted risk named for your approval
- Every row in Declared Defaults confirmed, changed, or promoted; none left `Unconfirmed`

If any of these are missing, the spec goes back. It does not proceed.

Open questions follow the ADR style: each lists 2–4 options with one recommendation prefilled as the default answer, so you only confirm it, pick another option, or write a custom answer. A recommendation is not an answer until you confirm it.

### Declared defaults

Open questions cover decisions someone noticed. Declared Defaults covers the rest: a timeout, page size, retention period, retry rule, or library version an agent picked because nobody said otherwise (ADR-006).

- Every authoring role adds a `DF-` row (decision, default chosen, chosen by, why, alternatives, reversibility, status) for each unstated choice.
- Before the gate, `spec-driver` runs a defaults sweep over fixed categories (limits and timeouts, pagination, retention, session lifetime, error and retry behaviour, rate limits, libraries and versions, formats, naming, locale) and adds any rows the roles missed.
- At the gate you go through each row and confirm it, change it, or promote it to an ADR, SDR, or open question. A general "approved" does not pass the gate while any row is `Unconfirmed`.
- Engineers add `DF-` rows to Implementation Notes for values the spec left undefined. `code-reviewer` and `qa-engineer` report constants, config defaults, and fallbacks with no source in the spec as "Undeclared default" deviations.

`scripts/validate.py` checks the section and the role prompts exist; it cannot check that the list is complete, so the sweep, reviewer, and QA remain the safety net.

Before the gate, `spec-driver` runs a requirements quality check (measurable goals, runnable criteria, no implementation terms in business sections), then reads the whole spec once and reports contradictions and gaps (for example an SLO the design cannot meet, or an error code with no matching criterion). After the gate, Phase 5 starts by deriving a task list from the approved spec: contracts first, then tests, then implementation, with parallel-safe tasks marked `[P]`. The task list is checked for coverage of every acceptance criterion, security requirement, and accepted decision before work begins.

### Switching coding agents

A feature can start in one coding agent and finish in another: Claude Code, GitHub Copilot, Google Antigravity, Codex, Gemini CLI, or a tool running a different model. `specs/SPEC-NNN-handoff.md` records where the workflow stopped, so the next agent does not need the previous conversation (ADR-008).

- `spec-driver` creates it in Phase 1 from [templates/HANDOFF-template.md](templates/HANDOFF-template.md) and updates it at every phase boundary, at every stop for your decision, and before a session ends with work unfinished.
- It holds the current phase and its state, one Next Action, the in-flight tasks and which tool holds each, the IDs waiting on you, notes the spec does not hold (how to run the tests, approaches already abandoned), and one log line per session.
- Engineers and `qa-engineer` read it before they start and update it before they stop. Agents working in parallel claim tasks under In Flight, so two tools do not take the same task.
- It records progress only. The spec stays the source of truth, and the file never stands in for your Phase 3 approval, a pentest scope, or a risk acceptance.

To continue in another tool, point it at the file:

```
Read specs/SPEC-003-handoff.md and continue from its Next Action.
```

With Arcana's skills installed in that tool, `/spec-driver` finds the file on its own. Without them, the rules at the end of the file are enough for the agent to continue.

---

## How to Write a Spec

A spec is not a requirements dump. It is a contract between the person who defines the problem and the people who build the solution. A good spec makes implementation boring — engineers know exactly what to build and QA knows exactly what to verify.

### Step 1: Start with the problem, not the solution

The worst specs begin with "we need to build X." The best specs begin with "users are experiencing Y, which costs Z."

Write the Problem Statement first. A valid problem statement:
- Names the affected user and their context
- States the pain, gap, or unmet need
- Contains no proposed solution
- Is specific enough that you could validate or disprove it with real user data

**Bad:** "We need a reporting dashboard."
**Good:** "Admins export CSVs and process them in spreadsheets to track activity because no in-product reporting exists. This takes ~3 hours/week per admin and the data is already 24 hours stale by the time they use it."

### Step 2: Write goals as outcomes, not outputs

Goals answer "what changes in the world?" not "what do we ship?"

**Bad:** "Build a reporting dashboard with charts."
**Good:** "Reduce admin reporting time from ~3 hours/week to under 20 minutes. Deliver data that is no more than 5 minutes stale."

Write at least two explicit Non-Goals alongside each goal. Non-goals protect engineering scope. If you cannot write non-goals, your problem statement is too narrow.

### Step 3: Write acceptance criteria that QA can run without reading source code

Every user story needs at least one Given/When/Then criterion:

```
Given the user is logged in as an admin
When they open the Reports page
Then they see activity data no older than 5 minutes, confirmed by a "Last updated" timestamp
```

Rules:
- One observable outcome per criterion — no "and" compound criteria
- Use exact values where applicable ("within 2 seconds", "error reads exactly: …")
- If a QA engineer cannot verify the criterion from the UI or API alone, rewrite it

### Step 4: Fill in the spec in order — business first, then technical

```
1. product-manager fills:    Problem Statement, Goals, Non-Goals,
                             User Personas, User Stories,
                             Acceptance Criteria, Success Metrics

2. software-architect fills: Technical Design (component diagram,
                             data model, API contracts, sequence diagrams)

3. platform-architect fills: Infrastructure & Operations
                             (compute, SLOs, observability, deployment)

4. devsecops-architect fills: Security Requirements
                              (STRIDE, auth/authz, data classification,
                              compliance controls, CI/CD security gates)
```

Never fill in the technical sections before the business sections are complete. Technical decisions made before the problem is understood are guesses.

### Step 5: Resolve every open question before marking Approved

Open questions are debts. Each one is a decision deferred to the worst possible time — mid-implementation. The spec's `## Open Questions` section must be empty before Status changes to `Approved`.

When something is undefined, write `[NEEDS CLARIFICATION: question]` inline instead of guessing a plausible answer. A spec with any marker left is not ready for approval.

Assign each open question an owner and a deadline. If a question cannot be resolved before the gate, scope it out as a Non-Goal and track it as a separate future spec.

Anything you decide without being told (a timeout, a limit, a library) is not an open question; it is a default. Add it to `## Declared Defaults` rather than leaving it implicit.

### Step 6: The spec is the source of truth — always

After approval, any change to scope, API contracts, or acceptance criteria goes back through the review gate: set `Status: Review`, record the edit in the spec's `## Change Log`, and get approval again. A newer spec that replaces this one marks it `Superseded` (with `Superseded by`); a retired feature marks it `Deprecated`. Production incidents and missed success metrics enter the same way — as a spec change, not as an untracked hotfix. Engineers document deviations in `## Implementation Notes`. QA validates against the approved spec, not against what was built. A working implementation that contradicts the spec is a deviation — not a success.

---

## How to Write an ADR

An Architecture Decision Record (ADR) captures a significant technical decision: what was chosen, why it was chosen, and what was explicitly rejected. ADRs exist so future engineers understand the *why* behind the system, not just the *what*.

### When to write an ADR

Write an ADR for any decision that is:
- **Hard to reverse** — changing it later would require significant rework (database choice, auth mechanism, messaging pattern, deployment target)
- **Non-obvious** — a reasonable engineer would look at the code and ask "why did they do it this way?"
- **Disputed** — multiple approaches were considered and one was chosen over objections
- **Cross-cutting** — the decision affects more than one service, team, or codebase

Do not write an ADR for implementation details, library version bumps, or decisions that can be freely changed without architectural impact.

Best practices: one decision per ADR; keep it to a page or two; rank the decision drivers; give every considered option, including doing nothing, its pros and cons; say how compliance will be verified; record who was consulted; and never rewrite an accepted ADR, supersede it instead.

### ADR file location and naming

```
docs/adr/ADR-001-{kebab-slug}.md
docs/adr/ADR-002-{kebab-slug}.md
```

The number is sequential. The slug describes the decision, not the system: `use-postgres-for-primary-store`, not `database`.

### ADR template

The canonical copy is [templates/ADR-template.md](templates/ADR-template.md); `software-architect` embeds the same text.

```markdown
# ADR-NNN: {Decision Title}
- **Status**: Proposed | Accepted | Deprecated | Superseded by ADR-NNN
- **Date**: YYYY-MM-DD
- **Deciders**: [names or roles accountable for the decision]
- **Consulted / Informed**: [people or teams whose input was sought, and who must be told — or "none"]
- **Related**: [SPEC-NNN, ADR-NNN, SDR-NNN, DR-NNN (Design Review) or DesignReviewExempted; "Supersedes ADR-NNN" when it replaces one — or "none"]
- **Review date**: [YYYY-MM-DD to revisit the decision — or "none"]

## Context
[The problem and the circumstances and constraints behind it — technical, business, team. State facts neutrally and cite evidence. Written so a reader two years from now, without the original conversations, can see why a decision was needed. One decision per ADR.]

### Decision drivers
- [A requirement, constraint, or quality attribute (security, cost, latency, operability, team skills) that shaped the choice, most important first. Cite `AC-`, `G-`, or constitution principle IDs where they exist.]

## Decision
[**What**: the architectural decision, in one or two sentences, in the active voice: "We will …". **Why**: the reasons behind it, including the trade-offs weighed against the drivers. While the ADR is `Proposed`, prefill this with the recommended option and list the others under Alternatives Considered; the human confirms or overrides it at the review gate.]

## Consequences
### Positive
- [What becomes easier or better]

### Negative
- [What becomes harder or constrained, including new risks and technical debt — every ADR has at least one]

### Long-term impacts
- [Effects that outlast this release: how costly the decision is to reverse, what may age out and when to revisit it]

### Confirmation
- [How compliance with the decision is verified: a test, fitness function, CI check, or review step, and who owns it — or "none — judgement call"]

## Alternatives Considered
### Option: Do nothing
- **Pros**: [what the status quo gives]
- **Cons**: [what it costs]
- **Why not chosen**: [reason]

### Option: [Name]
- **Pros**: [benefits]
- **Cons**: [costs and risks]
- **Why not chosen**: [reason]
```

### Writing a good Context section

The Context section is the most important part of the ADR. It must explain the situation well enough that someone reading it two years later — without access to the original conversations — can understand why the decision made sense at the time.

Include:
- The specific constraints that were true then (team size, scale, budget, deadline)
- The problem the decision was solving
- Any prior decisions that constrained the options

Do not include: speculation about future requirements, rationale for the decision (that belongs in the Decision section), or options considered (that belongs in Alternatives Considered).

### Writing a good Consequences section

Most ADRs only list the positive consequences. This is the most common way ADRs become useless. The negative consequences are what future engineers actually need to know — they are the tradeoffs that future decisions will have to navigate. Use Long-term impacts for what outlasts the release: how costly the decision is to reverse and when to revisit it.

Be specific: "we accept vendor lock-in to this managed service" is more useful than "there may be some lock-in concerns."

### ADR status lifecycle

```
Proposed  →  Accepted  →  Deprecated
                       →  Superseded by ADR-NNN
```

- **Proposed**: written but not yet agreed. In the spec workflow, ADRs start here in Phase 2
- **Accepted**: the team has agreed this is the current approach. Approving the spec at the Phase 3 gate accepts its ADRs
- **Deprecated**: no longer relevant (the system it described no longer exists)
- **Superseded**: a later ADR replaces this one — link to it. Never edit the decision of an `Accepted` ADR; write a new one

Always update the status. A stale ADR marked `Proposed` for two years is worse than no ADR because it implies nothing was ever decided.

### Example: good vs bad ADR title

| Bad | Good |
|-----|------|
| `database.md` | `ADR-001-use-postgres-as-primary-store.md` |
| `auth-decision.md` | `ADR-004-use-jwt-over-session-cookies.md` |
| `microservices.md` | `ADR-007-split-billing-into-separate-service.md` |

The title should describe the decision, not the topic. Someone scanning a list of ADRs should be able to understand the decision without opening the file.

---

## How to Write an SDR

A Security Decision Record (SDR) is a formal, documented security decision for a finding that cannot be immediately remediated or that needs an alternative approach. It captures the context, justification, risk assessment, and mitigation actions, and gives an audit trail for compliance and annual reviews. SDRs are owned by `devsecops-architect`, live in `docs/sdr/SDR-NNN-{slug}.md`, and use [templates/SDR-template.md](templates/SDR-template.md).

### Types and when to write one

| Type | When to use | Finding sources |
|------|-------------|-----------------|
| **Deviation** | A security control, hardening standard, or best practice cannot be fully implemented and an alternative or exception is required | Benchmark scans (e.g. CIS), cloud advisor checks, image and IaC scans (e.g. Trivy), SAST/DAST tool findings |
| **Risk Acceptance** | A known vulnerability or risk is formally accepted with defined mitigations and an expiry date | Vulnerability assessments, formal audits and penetration tests, threat risk assessments |

Mis-categorising causes rework and delays approval; when in doubt, consult the security team before raising. Routine hardening already covered by the Security Requirements section does not need an SDR. Security design choices (auth model, token design, crypto) and other architecture choices are ADRs.

### Purpose

1. **Formal accountability**: every exception or accepted risk is documented, justified, owned by a named risk owner, and approved by the security approving authority (for example the CISO or a delegate)
2. **Risk visibility**: leadership sees accepted risks and deviations and can prioritise
3. **Audit trail**: a traceable record for compliance and annual reviews
4. **Time-bound governance**: Risk Acceptances carry an `Expiry` date of at most 12 months and are renewed rather than forgotten
5. **Remediation tracking**: each SDR links to a remediation ticket in the issue tracker, so raise, assess, approve, and review are trackable end to end

### What the template adds to an ADR

- **Finding, Justification**: the finding (with CVE, CWE, or rule ID, CVSS score, and exposure), why remediation is not feasible, the alternative, and a realistic timeline
- **Risk Assessment**: method (for example NIST SP 800-30 or ISO/IEC 27005), treatment option (accept, mitigate, transfer, avoid), and inherent and residual ratings, set by the security team
- **Mitigation Actions**: defense-in-depth controls mapped to a framework (NIST SP 800-53, ISO/IEC 27001 Annex A, CIS Controls), including existing platform controls and detective controls such as logging and alerting; controls not yet in place are `Proposed-Pending`
- **Remediation Plan**: the ticket, a target date within the remediation timeline for the severity, and the rule that a ticket is closed only when the finding is fixed or the SDR is approved
- **Review and Approval**: the Security Champion's first-line review before the security team, and the triggers for early re-evaluation (changed exposure, a public exploit, an incident, a removed compensating control)

### Best practices

- Scope each record to named assets and a period; no blanket approvals.
- Validate the finding first; discard duplicates and false positives.
- Treat CVSS as an input to the risk rating, not the rating itself; weigh exposure and known exploitation.
- Compensating controls must meet the intent of the control they replace.
- Keep the risk owner (accountable for the risk) separate from the approver.

### Security Champion role in the SDR process

| Activity | What it covers |
|----------|----------------|
| Guide SDR type selection | Deviation for benchmark, cloud advisor, scanner, and SAST/DAST findings; Risk Acceptance for vulnerability assessments, formal audits or penetration tests, and threat risk assessments |
| First-line review | Context, justification, and mitigation actions are complete and proportionate before the SDR reaches the security team. The Champion does not set the risk rating |
| Ensure defense-in-depth mitigations | Platform controls count as compensating controls; proposed controls can be recorded as pending |
| Monitor risk acceptance expiry | Flag upcoming expiries so each is remediated or renewed with updated justification; a Critical vulnerability is not recommended for continued acceptance without strong justification |
| Identify systemic patterns | A deviation raised repeatedly across accounts or services goes to the security lead for a platform-level fix, and is shared with other Champions |

### SDR lifecycle

Raise, first-line review, risk assessment, approval, review at expiry. Statuses match an ADR: `Proposed` in Phase 2, `Accepted` when the human approves the spec, `Superseded by SDR-NNN` when replaced. The agents never set a rating or an approval date, and a Critical or High risk is never accepted on the human's behalf; it is named at the Phase 3 gate. Findings that Phase 6 defers become Risk Acceptance SDRs. `code-reviewer` flags code that contradicts an `Accepted` SDR and any Risk Acceptance past its `Expiry` date.

---

## How to Run a Design Review

A Design Review is a regular session (for example weekly) where a technical design is evaluated and refined before or during implementation. All Epics and ADRs must go through one unless Management exempts them; they are labelled `DesignReviewed` or `DesignReviewExempted` accordingly. RFCs and design proposals that affect the overall architecture may be brought too. Work on an Epic can begin before its review, and any change to an Epic's budget must be approved in a session. A quorum, for example at least half of the engineering managers plus the relevant SME, shown by invite acceptance, is needed; otherwise reschedule.

Records live in `docs/design-review/DR-NNN-{slug}.md`, use [templates/DESIGN-REVIEW-template.md](templates/DESIGN-REVIEW-template.md), and are owned by `software-architect`.

### Presenter's guide

1. **Register** at least 2 days before the session. Fill in every field except Outcome, circulate every artefact that supports the discussion as a pre-read, and gather SME input beforehand so a decision can be reached.
2. **Prepare the key discussions**, the most important part. Write each as: `<Decision Taken> which impacts <Blast Radius> so that <Benefits Of Decision> at the cost of <Costs Of Decision>`. Cover impact on other services or initiatives, costs (man-hours, technical debt, financial), and risk of failing to deliver or of downtime. State the alternatives considered and the question for reviewers.
3. **Check design readiness**: reliability, security and privacy, performance and scalability, operability, cost, and testing, the pillars of a well-architected review.
4. **During the session**: about 5 minutes of silent reading, then about 10 minutes of discussion. More time is approved case by case.
5. **Afterwards**: record the outcome, the rationale and any unresolved dissent, and action items with an owner and due date, then apply the `DesignReviewed` or `DesignReviewExempted` label.

Example key discussion: *To utilise OAuth 2.0 for authentication which impacts all APIs to simplify API authentication at the expense of the convenience of static API keys.*

### Design Review lifecycle

`Registered` when the record is drafted in Phase 2, then `DesignReviewed` or `DesignReviewExempted` once the user reports the session outcome or the exemption and its approver. The agents never set the final status themselves, and the Phase 3 gate does not change it.

---

## Commit attribution policy

Every agent and skill ends with a **Git Commit Policy** section: no `Co-authored-by:` trailers for Claude, Copilot, Antigravity, Gemini, or any other AI tool, no "Generated with …" footers or session links, commits authored only by the configured git identity, and the repository's own rules (Conventional Commits, DCO sign-off, signed commits) respected. AI attribution is added only when the user or the repository's written policy explicitly asks for it.

The tools' own settings are disabled too, so attribution doesn't come back through the client:

| Client | Setting | How it is applied |
|---|---|---|
| Claude Code | `attribution.commit = ""`, `attribution.pr = ""`, `attribution.sessionUrl = false` (+ legacy `includeCoAuthoredBy = false`) | `install.sh` (user or project `settings.json`), or [enterprise/managed-settings.json](enterprise/managed-settings.json) |
| VS Code + Copilot | `"git.addAICoAuthor": "off"` (the default) | User/workspace settings — see [enterprise/vscode-settings.json](enterprise/vscode-settings.json) |
| Google Antigravity | Always-on `rules/AGENTS.md` | Bundled automatically by `install-antigravity.sh` inside the plugin |

## Enterprise deployment

Arcana is plain Markdown and JSON with no network calls or executables in the agents/skills, so it can be reviewed, mirrored to an internal Git server, and pinned like any other dependency. Choose the channel that matches how your organization manages AI tooling:

| Channel | Scope | How |
|---|---|---|
| **Repository** | Everyone who clones a repo | `./install.sh --project <repo>`, `./install-copilot.sh --project <repo>`, and/or `./install-antigravity.sh --project <repo>`, then commit `.claude/`, `.github/skills/`, and/or `.agents/plugins/arcana/` |
| **Claude Code plugin marketplace** | Org-wide, versioned via Git | This repo is a plugin marketplace ([.claude-plugin/](.claude-plugin/)). Users run `/plugin marketplace add Htunn/Arcana` (or your internal mirror) and `/plugin install arcana@arcana`. Agents and skills are namespaced as `arcana:<role>` |
| **Claude Code managed settings** | Every managed machine | Deploy [enterprise/managed-settings.json](enterprise/managed-settings.json) via MDM, `managed-settings.json`, or server-managed settings. It enforces no-attribution and registers/enables the plugin. Add `strictKnownMarketplaces` to restrict users to approved marketplaces, and point `repo` at your internal mirror |
| **Claude Code managed agents/skills** | Every managed machine | Copy `agents/*.md` to `.claude/agents/` and `copilot/skills/*` to `.claude/skills/` inside the [managed settings directory](https://code.claude.com/docs/en/managed-settings) |
| **GitHub Copilot / VS Code** | Per repo or per user | Repository channel above, or `./install-copilot.sh` on each machine; enforce `git.addAICoAuthor: off` through your settings management |
| **Google Antigravity** | Per repo or per user | `./install-antigravity.sh --project <repo>` (commits `.agents/plugins/arcana/`) or `./install-antigravity.sh` per machine (honors `ANTIGRAVITY_CONFIG_DIR`) |

Notes for regulated environments:

- Agents use `model: inherit`, so they run on whatever model the session uses and stay inside your organization's `availableModels` allowlist and provider (Anthropic API, Amazon Bedrock, Google Cloud, Microsoft Foundry, or an LLM gateway).
- Install one channel per machine — the plugin and the `install.sh` copies define the same roles, and running both shows each role twice.
- Installers honor `CLAUDE_CONFIG_DIR` and never use `sudo`.

---

## Files

```
agents/          # Claude Code agent definitions (YAML frontmatter + body)
copilot/
  skills/        # Agent Skills (SKILL.md per role directory) for Copilot, Claude Code, and other agents
    software-architect/SKILL.md
    platform-architect/SKILL.md
    devsecops-architect/SKILL.md
    product-manager/SKILL.md
    backend-engineer/SKILL.md
    frontend-engineer/SKILL.md
    mobile-app-engineer/SKILL.md
    qa-engineer/SKILL.md
    release-engineer/SKILL.md
    data-engineer/SKILL.md
    ml-engineer/SKILL.md
    platform-engineer/SKILL.md
    code-reviewer/SKILL.md
    ai-engineer/SKILL.md
    pentester/SKILL.md
    spec-driver/SKILL.md

install.sh                 # installs agents/ → ~/.claude/agents/ (or --project <repo>) and disables AI attribution
uninstall.sh               # removes agents from ~/.claude/agents/ (or --project <repo>)
install-copilot.sh         # installs copilot/skills/ → ~/.copilot, ~/.claude, ~/.agents skills dirs (--project <repo>, --skip-agents-skills)
uninstall-copilot.sh       # removes the installed skills (or --project <repo>)
install-antigravity.sh     # installs Antigravity plugin (plugin.json, rules, agents, skills) to ~/.gemini/config/plugins/arcana (or --project <repo>)
uninstall-antigravity.sh   # removes the installed Antigravity plugin (or --project <repo>)

antigravity/               # Google Antigravity plugin assets (plugin.json, rules/AGENTS.md, synced agents/*.md)
.claude-plugin/            # Claude Code plugin + marketplace manifests (agents/ and copilot/skills/)
enterprise/                # managed-settings.json and VS Code settings templates for org rollout
templates/                 # SPEC, ADR, SDR, Design Review, and HANDOFF templates (canonical shapes) and constitution.md (optional project principles)
specs/                     # local/untracked specs directory (ignored by git)
docs/                      # local/untracked ADR, SDR, and Design Review records (ignored by git)
scripts/sync_antigravity.py # generates antigravity/agents/*.md from agents/*.md and checks drift (--check)
scripts/validate.py        # CI check: front-matter, pairing, manifests, CHANGELOG parity, Antigravity drift, templates, workflow phases

LICENSE                    # MIT License
SECURITY.md                # vulnerability disclosure policy
CONTRIBUTING.md            # contribution guidelines
.github/workflows/         # CI: ShellCheck on *.sh; sync_antigravity.py --check and validate.py
```

To update a role, edit the source file in `agents/` (Claude Code) and `copilot/skills/<name>/SKILL.md` (Copilot), run `python3 scripts/sync_antigravity.py` to update `antigravity/agents/`, and re-run the relevant install script.

---

## Contributing

Contributions are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md) for the
development workflow, how to add a new role, and coding conventions for shell
scripts and agent/skill files.

## Security

This project takes security seriously for both its shell scripts and its
agent/skill definitions (which are loaded as instructions by AI coding
agents). See [SECURITY.md](SECURITY.md) for supported versions, scope, and
how to privately report a vulnerability. All shell scripts are linted with
[ShellCheck](https://www.shellcheck.net/) in CI.

## License

Arcana is licensed under the [MIT License](LICENSE).
