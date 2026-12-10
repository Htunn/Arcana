# ADR-006: Declare agent-chosen defaults in the spec
- **Status**: Accepted
- **Date**: 2026-11-28
- **Deciders**: Maintainer
- **Related**: SPEC-001, ADR-002, ADR-003, ADR-004

## Context
Arcana v3 makes listed decisions easy to review: open questions carry a recommended answer, and ADRs and SDRs record significant choices. A decision nobody listed is invisible. When an agent picks a default (a timeout, page size, retention period, retry behaviour, library version) and moves on, the human review gate never shows it, and later phases catch it only by chance.

- G-1, G-2 of SPEC-001: every agent-chosen default is listed and confirmed before approval.
- The gate in ADR-003 is only as good as what it shows the reviewer.
- Enforcement that depends on agents remembering to flag things is the weakness being fixed.

## Decision
We will add a `## Declared Defaults` section to the spec template, with stable `DF-` rows (decision, default chosen, chosen by, why, alternatives, reversibility, status). Authoring roles add a row for every unstated choice; `spec-driver` runs a defaults sweep before the gate and refuses approval while any row is `Unconfirmed`; engineers add rows to Implementation Notes; `code-reviewer` and `qa-engineer` report undeclared defaults in code. `scripts/validate.py` checks the section and the role prompts exist. The phase list is unchanged. Why: a default the reviewer never sees cannot be confirmed.

## Consequences
### Positive
- The reviewer sees every default in one table and confirms, changes, or promotes each.
- Undeclared defaults found late are reported as deviations, not ignored.

### Negative
- One more section per spec and one more review step at the gate.
- Completeness still depends on the agents and the sweep; CI checks presence, not content.

### Long-term impacts
- Reversible: the section and its checks can be removed without touching shipped specs.
- `scripts/validate.py` checks the template section, that `product-manager`, `software-architect`, and `spec-driver` (agent and skill) carry it, and that `spec-driver` references `DF-`. Review owner: Maintainer; revisit after the first specs run through v4.

## Alternatives Considered
### Option: Prompt-only guidance with no template section
No place to list defaults and nothing for CI to check; it repeats the discipline-only gap.

### Option: Warn at the gate instead of blocking
A warning is easy to approve past, which is the failure this ADR exists to remove.

### Option: Static detection of magic constants in code
Noisy and language-specific; out of scope (SPEC-001 NG-2).
