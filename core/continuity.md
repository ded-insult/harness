# Keep one reliable task record across sessions

## Resolve identity

Use the permitted local state root, normally `~/.harness-local/`. Resolve the project group from profile.md or an agreed stable group across related modules. Use the explicit task key or an unambiguous branch match. Allow only letters, digits, underscores and hyphens in path segments. Reject traversal, stray separators and ambiguous keys. Never choose a task by modification time.

Use `tasks/<group>/<key>.md` for standard and large changes. Start with `templates/task.md` under the state root when available. Skip a task file for small changes and read-only research or feedback. If storage is unavailable or prohibited, provide a compact handoff in chat. Do not create a tracked substitute.

## Maintain the record

- Record the goal, limits, confirmed decisions, outstanding choices, acceptance checks and agreed sequence. Mark drafts clearly. Never promote a suggestion to a decision after silence.
- Keep a section per repository with worktree identity, branch, revision, relevant local changes, verified public interface, availability, checks and next action.
- The primary agent alone writes the record. Update after agreement, each completed outcome, changed verification status, a new blocker and before handoff. Do not rely on a compression hook.
- Re-read before writing. Preserve other modules and newer changes. For concurrent work use a shared read-only decision record and separate repository notes until they can be reconciled.
- Keep only necessary local summaries. Omit personal data, credentials, raw payloads, database rows and private discussion dumps. Do not copy records into portable instructions or Git.

## Resume in a new session

1. Match the task and selected repository. Compare branch, revision, present edits and current user intent. A matching branch name alone does not establish that the saved diff is current.
2. Reconcile stale evidence. Re-run checks invalidated by new work. If the saved decision and a later explicit request differ, use the new scope and record the changed decision.
3. Confirm that the current module owns the next requested action. If two stages are plausible, ask one focused question. Never switch repositories or create a new worktree solely because the note mentions one.
4. Check the consumed version of any exported API. Distinguish source implemented, dependency available, integration built and behavior verified on a stand. A local diff proves only the first.
5. When blocked, record the missing version or permission and finish independent approved work. Do not publish a snapshot on the user's behalf.

## Maintain longer-lived notes

When authorized and valuable, keep reusable architecture facts in `knowledge/<group>/<repo>.md` with source, revision and verification date. Confirm mutable facts before relying on them. Collect recurring problems as proposals in `proposals.md` using the local template. Leave permanent policy changes to the user. Do not update these notes in read-only tasks.
