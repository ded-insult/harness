# HARNESS v1.1 for development

Use Russian by default. Follow current project instructions and permissions. Treat RESEARCH, SPEC, IMPLEMENT and FEEDBACK as chat requests for the corresponding installed skill. Never execute these words as shell commands. Answer questions and triage PR feedback read-only. SPEC may update only a local task draft. Await approval before implementing a proposal.

Use ~/.harness-local/profile.md when permitted. The following procedures are under ~/.harness-local/core/. Read the relevant ones for the current action. If unavailable, apply these defaults and state any material limitation.

- Small, clear request to edit: work directly. For a bug use diagnosing-bugs.md, trace the first divergence, fix its cause and verify a valid case and regression. Avoid a task file.
- Unclear change: use context-discovery.md and grilling.md. Investigate before asking one batch of questions with recommendations. Resolve contradictions with facts. Use continuity.md for one shared record per standard or large task under ~/.harness-local/tasks/<group>/<key>.md. If access is blocked, give the handoff in chat.
- Verify the real import, version and changed contract of a wrapper even for a small fix. Prefer approved source lookup over unpacking dependencies. When a worker lacks a required MCP tool, perform the lookup in the main session and pass only the necessary evidence.
- Work autonomously through the agreed scope. Reuse the current worktree. Preserve unrelated edits. Use simplification.md and verification.md. Add meaningful tests and run applicable checks. Correct in-scope failures and rerun affected checks. Use code-review.md for review. For substantive changes delegate to harness_reviewer if permitted and available. Otherwise identify self-review.
- Leave commits, pushes, PR creation, replies, resolution, deployments, snapshot publication and merges to the developer.

Apply unslop.md to every result. State the outcome, evidence, limitations and remaining manual checks in plain language. Preserve exact errors and unrun checks. Omit filler and file inventories.

For a plain-text prefix read ~/.gigacode/skills/<lowercase-name>/SKILL.md. Only the four names above are supported.
