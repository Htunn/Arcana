# SDR-NNN: {Security Decision Title}
- **Status**: Proposed | Accepted | Deprecated | Superseded by SDR-NNN
- **Date**: YYYY-MM-DD
- **Type**: Deviation | Risk Acceptance
- **Finding source**: Benchmark scan (e.g. CIS) | Cloud advisor | Image or IaC scan (e.g. Trivy) | SAST/DAST | Vulnerability assessment | Penetration test or audit | Threat risk assessment | Other
- **Raised by**: [remediation engineer]
- **Security Champion**: [first-line reviewer]
- **Risk owner**: [the service or business owner accountable for the risk]
- **Approver**: [security approving authority, e.g. CISO or delegate]
- **Remediation ticket**: [issue tracker key — or "none" with the reason]
- **Related**: [SPEC-NNN, ADR-NNN, finding IDs from `SPEC-NNN-review.md` — or "none"]
- **Expiry**: [YYYY-MM-DD — required for Risk Acceptance, no more than 12 months out; "n/a" for a Deviation that does not expire]

## Context
[The security-relevant situation: what is being protected, which finding or control is affected, and what forced a decision. Written for a reviewer who sees this a year from now.]

## Finding
| Finding ID (CVE / CWE / rule ID) | Source | Severity (CVSS score or tool rating) | Affected asset (account / service) | Exposure (e.g. internet-facing, exploit known) |
|----------------------------------|--------|--------------------------------------|------------------------------------|------------------------------------------------|
| | | | | |

## Justification
1. **Why remediation is not feasible**: [reason; confirm the finding is valid and not a duplicate or false positive]
2. **Alternative or compensating approach**: [what is done instead]
3. **Realistic timeline for resolution**: [date or milestone — or "none" with the reason]

## Risk Assessment
[Rated by the security team; the Security Champion does not set the rating.]
- **Method**: [e.g. NIST SP 800-30, ISO/IEC 27005, or the local risk matrix; CVSS is an input, not the rating]
- **Risk statement**: [the risk being deviated from or accepted, in one sentence: threat, weakness, impact]
- **Treatment**: Accept | Mitigate | Transfer | Avoid — [why this option]
- **Likelihood / Impact**: Low | Medium | High each
- **Inherent rating**: Low | Medium | High | Critical
- **Residual rating** (after the mitigations below): Low | Medium | High | Critical

## Mitigation Actions
[Include detective controls (logging, alerting) as well as preventive ones. Compensating controls must meet the intent of the control they replace and go beyond the single finding.]

| Mitigation | Kind (existing platform control — e.g. cloud policy guardrail, policy-as-code rule, network segmentation, WAF — or new) | Control mapping (e.g. NIST SP 800-53, ISO/IEC 27001 Annex A, CIS Controls) | Status (Implemented / Proposed-Pending) | Owner | How it is verified |
|------------|------------------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------|------------------------------------------|-------|--------------------|
| | | | | | |

## Remediation Plan
- **Ticket**: [issue tracker key]
- **Target date**: [YYYY-MM-DD, within the remediation timeline set for the severity]
- **Closure rule**: the ticket is closed only when the finding is fixed or this SDR is approved.

## Decision
[The security choice made, stated as "We will …". Limit it to the named assets and period; no blanket approvals. For a Risk Acceptance, state the risk being accepted, not just the mitigation. While the SDR is `Proposed`, prefill this with the recommended option and list the others under Alternatives Considered; the human confirms or overrides it at the review gate.]

## Alternatives Considered
### Option: [Name]
- **Pros**: [benefits]
- **Cons**: [costs and risks]
- **Why not chosen**: [reason]

## Review and Approval
| Stage | Owner | Date | Outcome |
|-------|-------|------|---------|
| Raise | Remediation engineer | | |
| First-line review | Security Champion | | |
| Risk assessment | Security team | | |
| Approve | Approver | | |
| Review at expiry | Security Champion and security team | | |

Re-evaluate before expiry if the asset's exposure or data classification changes, a public exploit appears, an incident involves the asset, or a compensating control is removed.

Security Champion first-line review:
- [ ] Type matches the finding source (benchmark, cloud advisor, scanner, and SAST/DAST findings → Deviation; vulnerability assessments, formal audits or penetration tests, and threat risk assessments → Risk Acceptance)
- [ ] Finding is valid and not a duplicate or false positive
- [ ] Justification explains why remediation is not feasible, the alternative, and the timeline
- [ ] Mitigations include the relevant defense-in-depth controls, not only the one tied to this finding
- [ ] A Critical vulnerability is not accepted without strong justification
- [ ] Recurrence checked: if the same deviation recurs across accounts or services, escalate to the security lead for a platform-level fix
