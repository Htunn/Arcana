# ADR-008: Record a handoff checkpoint so any coding agent can resume a spec
- **Status**: Proposed
- **Date**: 2026-12-09
- **Deciders**: Maintainer
- **Related**: ADR-001, ADR-002, ADR-003, SDR-001, SDR-002
- **Reversibility**: Reversible — the handoff file is a derived artifact; removing it and its checks changes no spec

## Context
Users run more than one coding agent on the same feature: Claude Code to orchestrate, Copilot in the IDE, Codex, Gemini CLI, or a tool running another model such as Z.ai's GLM. They switch when a session ends, a usage limit runs out, or another tool suits a phase better. The state of the workflow lives in the previous conversation: which phase is running, which tasks are half done, and what the human still has to decide. The spec's Status separates only Draft, Review, Approved, and Implemented, so `Approved` covers Phases 4–7. Engineer roles track their progress in session todo lists that are lost when the session ends. The next agent re-reads everything and guesses, and may redo finished work, skip unfinished work, or restart Phase 0 on an approved spec.

## Decision Drivers
- A new agent, in any tool, finds the phase and the next action in one file read.
- Plain Markdown with no tool-specific syntax, readable by an agent that has never loaded an Arcana role.
- The spec stays the single approval target (ADR-002); recording progress must not edit an approved spec, because every such edit goes back through the gate (ADR-003).
- A file written by another tool must not become a way around the human gate or the pentest scope confirmation (SDR-001, SDR-002).

## Decision
We will add a derived artifact, `specs/SPEC-NNN-handoff.md`, beside each spec, from `templates/HANDOFF-template.md`. `spec-driver` embeds the template, creates the file in Phase 1, reads it before Phase 0 to resume, and updates it at every phase boundary, at every stop for a human decision, and before a session ends with work unfinished. The engineer roles and `qa-engineer` read it before they start and update it before they stop, or report to the orchestrator when one spawned them, so parallel agents never edit it at once. The file records progress only: the current phase and its state, one next action, in-flight tasks and who holds each, items waiting on the human (by ID), notes the spec does not hold, and a session log. It grants no approvals. It is always created, not opt-in. `scripts/validate.py` checks the template and the role prompts. The phase list is unchanged.

## Consequences
### Positive
- Switching tools costs one file read instead of a re-run or a guess.
- Agents working in parallel in different tools can see who holds which task.
- The Copilot skill's status check gets the exact phase instead of a range.

### Negative
- One more file per spec, and one more write at each phase boundary.
- A stale handoff file misleads. The spec wins on conflict, and the next agent checks the file against `git status` and the task list, but CI checks only that the prompts mention the file, not that agents keep it current.
- An agent with no Arcana role loaded follows only the rules written inside the file, so their wording carries the weight.

## Alternatives Considered
### Option: Track progress in the spec's Metadata
Every progress update would be an edit to an approved spec, which ADR-003 sends back through the gate, and in-flight detail does not belong in the approval target.

### Option: Rely on the task list (`SPEC-NNN-tasks.md`)
Covers Phase 5 only, and has no place for the next action, pending human decisions, or who holds a task.

### Option: Tool-specific memory (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, or session resume)
Each tool reads a different file or keeps its own history, and none of them follows the feature across tools.

### Option: Opt-in at Phase 0
Users rarely know in advance that they will switch tools; a usage limit or a crashed session is not planned. An opt-in checkpoint is missing exactly when it is needed.

## Confirmation
`scripts/validate.py` checks that the template exists, that `spec-driver` (agent and skill) embeds it verbatim, that its phase rows match the `spec-driver` phases, and that the engineer and `qa-engineer` roles reference the handoff file. Review owner: Maintainer; revisit after the first specs have been resumed across tools.
