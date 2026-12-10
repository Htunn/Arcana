# SPEC-NNN: {Feature Name}

## Metadata
- **Status**: Draft | Review | Approved | Implemented | Superseded | Deprecated
- **Authors**: Product Manager, Software Architect, Platform Architect, DevSecOps Architect
- **Date**: YYYY-MM-DD
- **Priority**: P0 | P1 | P2
- **Priority justification**: [one sentence on why this priority]
- **Epic**: [epic key, or "none"]
- **Budget**: [epic budget from planning, or "none" — a change needs a Design Review]
- **Design Review**: [DR-NNN | DesignReviewExempted | Pending — every Epic needs one unless Management exempts it]
- **Approver**: [the human who approves the spec at the review gate]
- **Superseded by**: [SPEC-NNN — only when Status is Superseded]

## Problem Statement
[Who is affected, what is their pain, what is the business or user cost of not solving it. No solution language.]

## Goals
- G-1: [Measurable outcome — not a feature]

## Non-Goals
- NG-1: [Explicit exclusion — why excluded]
- NG-2: [Explicit exclusion — why excluded]

## User Personas
### [Persona Name / Role]
- **Goal**: what they are trying to accomplish
- **Pain**: what currently blocks or frustrates them
- **Frequency**: how often they encounter this

## User Stories
- US-1: As a [persona], I want [action] so that [outcome].

## Acceptance Criteria
- AC-1 (US-1): Given [state] / When [action] / Then [observable outcome]

## Success Metrics
| Metric | Baseline | Target | Measurement method |
|--------|----------|--------|-------------------|
| | | | |

## Open Questions
[Must be empty before Status changes to Approved. Give each an owner and a due date.
Mark unresolved ambiguity inline as `[NEEDS CLARIFICATION: question — recommended: X]` — never guess.
Every question lists 2–4 options and one recommendation, prefilled as the default answer, so the human only confirms, picks another option, or writes a custom answer.]
- OQ-1: [question] — owner: [name], due: [date]
  - Options: (A) [option] · (B) [option] · (C) [option]
  - **Recommended**: (A) — [one-sentence reason]
  - **Answer**: (A) Recommended — pending human confirmation. Replace with another option or a custom answer to override.

## Technical Design
[To be completed by Software Architect]

### Architecture
[ASCII or Mermaid component diagram]

### Data Model
[Schema definitions with field names and types]

### API Contracts
[Endpoint / event definitions with request/response shapes and every error code]

### Sequence Diagram
[Key flows — use Mermaid `sequenceDiagram`]

### Dependencies
[External services, libraries, internal systems — with their SLAs if known]

### Rollout & Rollback
[How the change ships (phases, feature flags, migration) and how it is reverted, with the failure modes and how each is detected. Feeds the readiness check in the Design Review.]

### Research & Assumptions
[Facts the design relies on, each verified or marked as an assumption: library versions and compatibility, benchmarks, vendor limits, organisational standards. Cite the source.]

## Infrastructure & Operations
[To be completed by Platform Architect]

## Security Requirements
[To be completed by DevSecOps Architect]

## Decision Records
[List every ADR (`docs/adr/`), SDR (`docs/sdr/`), and Design Review record (`docs/design-review/`) this spec created or depends on, including any exception to the project constitution. An ADR records an architectural decision (security design choices included), an SDR a deviation from a security control or an accepted risk, and a Design Review record the review of the Epic and of each ADR. Write "None" if the design needs no significant decision. Status values: ADR and SDR `Proposed`, `Accepted`, `Deprecated`, `Superseded by …`; Design Review `Registered`, `DesignReviewed`, `DesignReviewExempted`. ADRs and SDRs stay `Proposed`, and Design Review records `Registered`, until the human approves the spec or reports the session outcome.]

| ID | Title | Status | Owner role | Expiry (SDR) / session date (DR) |
|----|-------|--------|------------|----------------------------------|
| | | | | |

## Declared Defaults
[Every value or behaviour an agent chose because the request did not state it: limits, timeouts, pagination, retention, session lifetime, error and retry behaviour, libraries and versions, formats. Write "None" only after the defaults sweep. Unconfirmed items block Phase 3 approval. Never record secrets here.]

| ID | Decision | Default chosen | Chosen by | Why | Alternatives | Reversibility | Status |
|----|----------|----------------|-----------|-----|--------------|---------------|--------|
| DF-1 | | | | | | Reversible / Costly / Irreversible | Unconfirmed / Confirmed / Changed / Promoted → ADR-NNN, SDR-NNN or OQ-N |

## Implementation Notes
[Filled in by engineers when they deviate from the spec — leave empty initially. Defaults engineers had to choose are added here as `DF-` rows.]

## Change Log
[Any edit after Status: Approved is recorded here and needs re-approval; a change to the Epic budget also needs a Design Review.]

| Date | Change | Reason | Approved by |
|------|--------|--------|-------------|
| | | | |
