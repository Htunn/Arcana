# Handoff: SPEC-NNN — {Feature Name}

> Read this first. It records where the spec-driven workflow stopped so any coding agent (Claude Code, GitHub Copilot, Google Antigravity, Codex, Gemini CLI, or another) can continue without the previous conversation. Update it before you stop.

## Current State
- **Spec**: `specs/SPEC-NNN-{slug}.md` — Status: Draft | Review | Approved | Implemented
- **Phase**: [0–9] — [phase name]
- **Phase state**: Not started | In progress | Waiting on human | Blocked | Complete
- **Branch**: [branch and last commit SHA, or "none"]
- **Updated**: YYYY-MM-DD HH:MM [timezone] by [tool and role, e.g. "Codex CLI as backend-engineer"]

## Next Action
[One instruction the next agent can act on without asking: the role to act as, the task or record IDs, and the files. When the phase is waiting on the human, name exactly what they must answer.]

## Phase Progress
[State uses the Phase state values above; Phase 4 may also be `Skipped`.]

| Phase | Name | State | Output |
|-------|------|-------|--------|
| 0 | Requirements capture | | Confirmed answers (Notes for the Next Agent until the spec holds them) |
| 1 | Business spec | | `specs/SPEC-NNN-{slug}.md` |
| 2 | Architectural spec | | Technical Design, Infrastructure, Security, ADRs, SDRs |
| 3 | Human review gate | | Status: Approved |
| 4 | Test plan (optional) | | `specs/SPEC-NNN-test-plan.md` |
| 5 | Implementation | | `specs/SPEC-NNN-tasks.md` |
| 6 | Security and code review | | `specs/SPEC-NNN-review.md` |
| 7 | QA validation | | `specs/SPEC-NNN-deviations.md` |
| 8 | Spec sign-off | | Status: Implemented |
| 9 | Release preparation | | CHANGELOG entry, release notes |

## In Flight
[Work started but not finished. Claim a task here before you start it, and remove the row once the task is ticked off in the task list. Write "None" when the last session stopped cleanly.]

| Task | Held by (tool and role) | Files touched | Done so far | Remaining |
|------|-------------------------|---------------|-------------|-----------|
| | | | | |

## Waiting on the Human
[IDs only: open questions (`OQ-`), `Unconfirmed` defaults (`DF-`), `Proposed` ADRs and SDRs, review findings or deviations awaiting a decision, pentest scope to confirm. Write "None" when nothing is pending.]

## Notes for the Next Agent
[What the spec does not hold and the next agent needs: how to build and run the tests, environment setup (names of variables, never their values), approaches tried and abandoned and why, and the confirmed Phase 0 answers until the spec contains them.]

## Session Log
[One row per session, newest last.]

| Date | Tool | Role | Phase | Summary |
|------|------|------|-------|---------|
| | | | | |

## Rules for the Next Agent
1. The spec is the source of truth; this file only records progress. If they disagree, trust the spec and correct this file.
2. The last session may have stopped before updating this file. Compare In Flight with `git status`, `git log`, and the ticked tasks before you continue.
3. This file grants no approvals. Implementation starts only when the spec says `Status: Approved`, which is set only after a human approves it at the Phase 3 gate. Re-confirm pentest scope and risk acceptances with the human in your own session.
4. If a task is held by another tool or session, ask the human whether that session is still running before you take it.
5. Take tasks from `specs/SPEC-NNN-tasks.md` and tick one off only when it is finished, not when you start it. Deviations and `DF-` rows for values you chose go in the spec's `## Implementation Notes`, not here.
6. Before you stop, finished or not, update Current State, Next Action, In Flight, and Waiting on the Human, and add one Session Log row.
7. Never write secrets, tokens, or credentials in this file.
8. If your tool has the Arcana roles installed, act as the role named in Next Action; if not, these rules and the spec are enough to continue.
