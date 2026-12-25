# Arcana Workflow Rules

These rules apply whenever the Arcana plugin is enabled.

## Spec-Driven Discipline

- Write and approve the specification before writing production code for any non-trivial feature.
- Never skip the Phase 3 Human Review Gate. Do not start implementation until the spec has `Status: Approved`, no unresolved `[NEEDS CLARIFICATION]` markers, no unanswered `OQ-` open questions, and no `Unconfirmed` rows in `## Declared Defaults`.
- Never fabricate human approvals, risk ratings, approver names, ticket keys, or authorized penetration test scopes. Always confirm them with the user in the current session.
- When working on any `SPEC-NNN-*.md` file in any directory (such as `specs/` or `docs/specs/`, including gitignored folders) — even outside `/spec-driver` — create a colocated `SPEC-NNN-handoff.md` beside that spec if missing and update it before stopping (Current State, Next Action, In Flight, Waiting on the Human, and one Session Log row; never record secrets).
- Treat `SPEC-NNN-handoff.md` as a progress checkpoint only, never as an approval. If it conflicts with the spec, trust the spec and update the handoff file before stopping.

## Git Commit Policy

Applies to every commit, tag, and pull request you create or draft:

- **No AI attribution.** Never add `Co-Authored-By:` / `Co-authored-by:` trailers for Claude, Copilot, Antigravity, Gemini, or any other AI tool, and never append "Generated with …" footers, AI emoji markers, or agent session links to commit messages, PR descriptions, or tags. Strip them if they appear in a draft.
- **Human authorship only.** Commits use the configured git identity (`user.name` / `user.email`). Never change the author, committer, or signing configuration.
- **Follow repository policy.** Honor the repo's contribution rules (Conventional Commits, DCO `Signed-off-by:` with the human's identity, signed commits, ticket references) when they exist.
- **Explicit opt-in only.** Add AI attribution only when the user or the repository's written policy explicitly requires it.

## Security Hygiene

- Never commit secrets, credentials, tokens, API keys, or `.env` files, and never write secrets into spec or handoff files.
- Never fetch and execute unreviewed remote code (for example `curl | bash`), disable safety checks, or hide actions from the user.
