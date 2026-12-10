# SDR-002: Treat agent and skill files as executable instructions
- **Status**: Accepted
- **Date**: 2026-11-08
- **Type**: Risk Acceptance
- **Finding source**: Other
- **Raised by**: Maintainer
- **Security Champion**: Maintainer
- **Risk owner**: Maintainer
- **Approver**: Maintainer (security approver)
- **Remediation ticket**: none — no automated scanner exists for the residual risk
- **Related**: ADR-001
- **Expiry**: 2027-11-08

## Context
Files under `agents/` and `copilot/skills/` are loaded by AI hosts as instructions, and the install scripts copy them into user configuration. A malicious change is a prompt-injection or supply-chain vector. `SECURITY.md` already puts these files in scope; this record fixes the controls and accepts the risk that remains.

## Finding
| Finding ID (CVE / CWE / rule ID) | Source | Severity (CVSS score or tool rating) | Affected asset (account / service) | Exposure (e.g. internet-facing, exploit known) |
|----------------------------------|--------|--------------------------------------|------------------------------------|------------------------------------------------|
| n/a (tooling) | Internal threat review | Medium | Agent and skill instructions; user secrets reachable by the host agent; the local user account running install scripts | Every installation |

## Justification
1. **Why remediation is not feasible**: no reliable scanner exists for natural-language prompt injection, so a subtly worded instruction can pass human review.
2. **Alternative or compensating approach**: diffs to agents, skills, and install scripts are reviewed like executable code; instructions must not fetch and run remote code, disable safety checks, hide actions from the user, or exfiltrate data; install scripts keep `set -euo pipefail`, quoted expansions, and ShellCheck in CI.
3. **Realistic timeline for resolution**: none — revisit at expiry in case scanning matures.

## Risk Assessment
- **Method**: likelihood and impact matrix (ISO/IEC 27005 style)
- **Risk statement**: a malicious or subtly worded instruction passes review and is installed into user configuration.
- **Treatment**: Accept — review reduces the risk but cannot remove it; automated scanning cannot replace it.
- **Likelihood / Impact**: Low / High
- **Inherent rating**: High
- **Residual rating** (after the mitigations below): Medium

## Mitigation Actions
| Mitigation | Kind | Control mapping | Status | Owner | How it is verified |
|------------|------|-----------------|--------|-------|--------------------|
| Code review of instruction diffs | New | OpenSSF Scorecard: Code-Review | Implemented | Maintainer | Pull request review |
| ShellCheck on `*.sh` | New | CWE-78 hygiene | Implemented | Maintainer | `.github/workflows/shellcheck.yml` |
| Dependabot on GitHub Actions | New | OpenSSF Scorecard: Dependency-Update-Tool | Implemented | Maintainer | `.github/dependabot.yml` |
| Private vulnerability reporting (detective) | New | OpenSSF Scorecard: Security-Policy | Implemented | Maintainer | `SECURITY.md` reporting channel |

## Remediation Plan
- **Ticket**: none
- **Target date**: n/a
- **Closure rule**: the ticket is closed only when the finding is fixed or this SDR is approved.

## Decision
We will review diffs to agents, skills, and install scripts like executable code, and accept the residual risk that review misses a subtly worded instruction, for all files under `agents/`, `copilot/skills/`, and the install scripts until the expiry date. Contributors cannot add convenience instructions that run unreviewed remote content.

## Alternatives Considered
### Option: Automated scanning of instruction text only
- **Pros**: scales without reviewer time.
- **Cons**: no reliable scanner exists for natural-language prompt injection.
- **Why not chosen**: it may supplement review but cannot replace it.

## Review and Approval
| Stage | Owner | Date | Outcome |
|-------|-------|------|---------|
| Raise | Remediation engineer | 2026-11-08 | Raised |
| First-line review | Security Champion | 2026-11-08 | Reviewed |
| Risk assessment | Security team | 2026-11-08 | Rated Medium (residual) |
| Approve | Approver | 2026-11-08 | Accepted |
| Review at expiry | Security Champion and security team | 2027-11-08 | Due |

Re-evaluate before expiry if a prompt-injection incident involves these files or a compensating control is removed.

Security Champion first-line review:
- [x] Type matches the finding source
- [x] Finding is valid and not a duplicate or false positive
- [x] Justification explains why remediation is not feasible, the alternative, and the timeline
- [x] Mitigations include the relevant defense-in-depth controls, not only the one tied to this finding
- [x] A Critical vulnerability is not accepted without strong justification
- [x] Recurrence checked: not a recurring deviation
