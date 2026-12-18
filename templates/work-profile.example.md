# Work conventions

Use only approved internal tools and models. No external network or external models. Keep internal identifiers, server configuration and task state outside public Git. Accept pasted tickets. For unreadable screenshots ask about the missing behavior only.

Inspect the actual session tools and local profile. Use approved UI MCP for wrapper APIs and architecture MCP for module boundaries. Prefer the designated cross-repository reader to old clones. Check the revision. Do not unpack libraries or assume an upstream public API. If a worker cannot use the tool, the parent supplies verified facts.

Use the existing PostgreSQL skill only for approved read-only test queries. Do not save raw data. Scope PR review to reading the user's Bitbucket threads and preparing changes.

In the UI directory inspect scripts, existing runtime and test configuration. Check assemble, Vitest interactions and arguments, and lint where applicable. Use pnpm start for manual verification when needed. For JVM use Gradle integration fixtures and the relevant test and build tasks. Do not use @MockitoBean. Add meaningful tests for new behavior and update affected tests. Report any missing coverage.

Reuse the active worktree. Commit, push, PR publication, replies, resolve, merge, snapshots, stand checks and deployments belong to the developer.
