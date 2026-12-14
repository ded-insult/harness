# Example of a private work profile
Use only approved internal tools and models. Copy the relevant rules to your local profile. Keep concrete names, hosts and credentials out of Git. Do not put credentials in the profile.
- Related repository group: fill locally.
- Tickets arrive as text. For unavailable screenshots ask for the behavior and layout details that matter.
- Check wrapper contracts against installed sources and the designated UI tool. Use the architecture tool for module boundaries. Prefer the configured cross-repository lookup for source. Verify revisions.
- Use the existing PostgreSQL skill for authorized read-only test-data queries only.
- UI: check package scripts in the UI directory. Candidates are pnpm assemble, pnpm exec vitest run and pnpm lint. Use an existing compatible runtime. Test interactions and arguments. Manual checks may use pnpm start.
- JVM: prefer the repository's Gradle wrapper with test and, if applicable, build. Follow the local integration fixtures. Do not use @MockitoBean.
- Reuse the current worktree. Leave snapshot publishing, endpoint checks on the shared test stand and all remote changes to the developer.
