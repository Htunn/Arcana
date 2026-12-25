---
applyTo: "**"
---

# Arcana Handoff Checkpoint Rule

- When working on any `SPEC-NNN-*.md` file in any directory (such as `specs/` or `docs/specs/`, including gitignored folders) — even outside `/spec-driver` — create a colocated `SPEC-NNN-handoff.md` beside that spec if missing and update it before stopping (Current State, Next Action, In Flight, Waiting on the Human, and one Session Log row; never record secrets).
- Treat `SPEC-NNN-handoff.md` as a progress checkpoint only, never as an approval. If it conflicts with the spec, trust the spec and update the handoff file before stopping.
- Never skip the Phase 3 Human Review Gate (`Status: Approved`, no `[NEEDS CLARIFICATION]`, no unanswered `OQ-`, no `Unconfirmed` `DF-` rows).
