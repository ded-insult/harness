# Review the implementation against the agreed behavior

## Assemble evidence

Identify the correct comparison. For a local task isolate its delta from pre-existing changes. For a PR use the actual target and reviewed head. Inspect staged, unstaged and relevant new files. Do not assume the default branch, last commit or an empty tracked diff covers the task.

For a substantive change, delegate to the named read-only `harness_reviewer` when available and permitted. Use a fresh context. Give the worker the agreed outcomes, exclusions, relevant project rules, baseline, current diff including new files, verification results and confirmed contracts. Avoid a leading explanation that presupposes correctness.

If the worker cannot use Git, provide the diff directly. If it lacks MCP, obtain versioned evidence in the parent and pass only what it needs. A worker without adequate evidence must report the missing coverage. When delegation fails, complete a labeled self-review.

## Pass one. Does the behavior match the decision?

1. Map each criterion to the implementing path and an actual check. Look for an omitted state or a requirement implemented with the opposite precedence.
2. Trace user input or route parameters through transforms, wrappers, request construction, contracts and returned state. Check distinct roles, timing and identifiers when affected.
3. For each removed or replaced behavior, locate its new owner or the approved reason for removal. Check adjacent callers.
4. For cross-module changes compare the actual producer and consumed version. A match against an unpublished branch alone leaves an integration gap.

## Pass two. Is the change sound in this project?

- Check component and hook semantics, stale data and the failure path where relevant. Check backend mappings, transaction boundaries and fixture behavior only where touched.
- Verify actual wrapper contracts. Flag casts and defaults that conceal a missing required value.
- Ask whether the test would catch the reported problem. A test that passes with a swapped dialog or missing route identifier is weak evidence.
- Check simplicity and scope. Flag unnecessary new dependencies or unrelated edits. Avoid style-only findings without a project rule or concrete cost.

## Decide and return findings

| Impact | Treatment |
| --- | --- |
| Confirmed incorrect behavior or broken build | Show exact reproduction or decisive code evidence. Correct within scope and recheck |
| Plausible risk with missing evidence | Identify the discriminating observation. Do not claim a proven failure |
| Product conflict or scope expansion | Present the trade-off and seek a decision |
| Unrelated defect | Leave it untouched. Mention only when it blocks the requested result |

For each actionable finding include location, triggering condition, actual result, expected result and minimal remedy. Example: “With route id 42 the hook now receives undefined. The serializer builds /NaN. Restore the parameter mapping and assert the emitted URL.”

The reviewer reports findings only. The primary agent checks each claim before editing. Re-test corrections and revisit the affected review area. If no actionable issues remain, state what was checked and any missing evidence. Never imply that review replaces execution.
