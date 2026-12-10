# DR-NNN: {Title or Epic}
- **Status**: Registered | DesignReviewed | DesignReviewExempted
- **Sprint**: [sprint the topic is presented in]
- **Duration**: [length of the work being reviewed, e.g. 2 weeks]
- **Presenter**: [name]
- **Reviewers**: [SMEs and stakeholders invited, including the decision owner]
- **Type**: For Info | Discussion | Decision
- **Session date**: [YYYY-MM-DD — register at least 2 days before]
- **Subject**: Epic | ADR | RFC | Design proposal
- **Related**: [SPEC-NNN, ADR-NNN, epic key — or "none"]

## Summary
[The problem, scope, and non-goals in a few sentences, so a reviewer who skims the pre-read has context.]

## Design Documents
- [Every artefact needed to support the discussions below: spec, ADR, diagrams, RFC. Circulate them when registering as the pre-read, and gather SME input beforehand so a decision can be reached in the session.]

## Key Discussions (To Present)
Write each as: `<Decision Taken> which impacts <Blast Radius> so that <Benefits Of Decision> at the cost of <Costs Of Decision>`. Cover impact on other services or initiatives, costs (man-hours, technical debt, financial), and risk of failing to deliver or of downtime. State the alternatives considered and the question for reviewers. Keep it concise: attendees read silently for about 5 minutes, then discuss for about 10.

| ID | Discussion | Alternatives considered | Question for reviewers |
|----|------------|-------------------------|------------------------|
| KD-1 | To … which impacts … so that … at the cost of … | | |

## Design Readiness
- [ ] Reliability: failure modes, rollback or migration plan, and dependencies identified
- [ ] Security and privacy: threats, data classification, and access control addressed
- [ ] Performance and scalability: expected load and limits stated
- [ ] Operability: observability, alerts, and on-call impact covered
- [ ] Cost: estimate for build and run
- [ ] Testing: strategy covers the acceptance criteria and failure paths

## Outcome (Post Design Review)
- **Outcome**: [decision taken, and any change to the design documents. Leave blank until after the session.]
- **Rationale and dissent**: [why this was chosen, and any unresolved objections, recorded rather than dropped]
- **Epic budget change**: [none, or the approved change — a budget change is only valid once reviewed here]
- **Exempted by**: [name and role of the Management approver — required only when Status is DesignReviewExempted]
- **Follow-up review**: [YYYY-MM-DD, or "none"]

| Action | Owner | Due |
|--------|-------|-----|
| | | |

## Session Checklist
- [ ] Registered at least 2 days before the session
- [ ] Quorum met: at least half of the engineering managers and the relevant SME, shown by invite acceptance; otherwise reschedule
- [ ] Outcome and action items recorded after the session, and the `DesignReviewed` or `DesignReviewExempted` label applied to the Epic or ADR
