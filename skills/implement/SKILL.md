---
name: implement
description: Build an approved plan, apply agreed PR fixes, or carry out a direct and clearly scoped feature or bug fix. Use for code changes, regression tests, local verification and review. Exclude requests for analysis alone.
---

# Implement a change

Own the full agreed change in the current worktree. Finish routine steps autonomously. Respect explicit limits on writes, tests, tools and delegation. Leave commits, pushes, PR creation, replies, thread resolution, snapshots, deployments and merges to the developer.

## Establish scope

Read applicable project instructions, `~/.harness-local/profile.md` and the relevant procedures under `~/.harness-local/core/` when available. When those files are inaccessible use the steps here and report material limitations.

| Input | Action |
| --- | --- |
| Clear direct fix | Implement and check it in the current worktree. Skip a formal plan and task record. |
| Approved plan in chat | Use the latest agreed decisions, including corrections made after the draft. |
| Task key | Use `continuity.md`. Match group, key, worktree and current stage. Stop if the record is ambiguous or missing and no scope is available. |
| Approved feedback | Recheck the PR revision. Restrict changes to accepted thread items and necessary tests. |
| Report of failure after a prior attempt | Reopen the affected criterion. Compare the user's runtime evidence with the last tested revision before changing code. |

An explicit IMPLEMENT request can approve the identified plan. Do not guess missing behavior or interpret a bare key as a complete specification. For a material conflict, show the evidence, recommend a choice and ask one focused question.

## Prepare a baseline

1. Inspect branch, worktree and current staged, unstaged and untracked changes. Identify pre-existing edits. Preserve them, including changes in files you must touch. Never reset, stash or reformat unrelated work.
2. Use `context-discovery.md` to verify the affected input path and consumer contract. Record which existing behavior must survive. For a small label-only edit, inspect the target and nearby checks.
3. For a defect follow `diagnosing-bugs.md`. Find the first wrong value, reproduce where possible, and define a failing observation. If a stand is unavailable, use a local test at the nearest meaningful boundary.
4. Choose checks from actual scripts and fixtures. Confirm working directory and runtime. For multi-repository work confirm dependency availability before editing the consumer.

## Implement and check each outcome

- Take the next unblocked behavior in the approved order. Reuse an existing implementation when it matches the contract. Keep one writer for the same worktree.
- Make the smallest complete change, including the corresponding test or documented manual check when automation is infeasible. Update existing tests only when the expected behavior actually changed.
- Check the path that must work and a related path that must remain unchanged. For conditional UI, verify the correct action, arguments and disabled or absent behavior. For backend, exercise real fixtures and observable response or persistence effects according to module conventions.
- Apply `simplification.md` to your own changes. Remove speculative helpers and comments that repeat the implementation. Preserve deliberate invariants.
- Use `verification.md` for focused checks. Update milestones for standard or large tasks. Continue without waiting between agreed slices. If one is blocked, finish independent approved work and explain the dependency.

## Verify the combined change

Run relevant build, test, type and lint checks on the final state. A passing test run does not establish that the package builds. Compare failures with the baseline. Fix related defects and repeat invalidated checks. Preserve full diagnostic evidence locally and include only the decisive details in the report.

If a retry repeats the same failure, change the diagnostic approach. Stop retrying when the next step requires new access, a product decision or an unrelated change. Never mask failures or substitute a successful partial command for the required check.

## Review and correct

1. Inspect the final diff and relevant new files using `code-review.md`. Trace removed behavior and altered contracts.
2. For substantive changes, ask the named `harness_reviewer` for an independent read-only review when available and permitted. Supply agreed requirements, relevant diff, base revision, verified external evidence and actual checks. Give it enough information even if it cannot run Git or access MCP.
3. Assess each finding against code. Fix confirmed in-scope issues. Re-run checks invalidated by corrections and obtain a focused recheck if the correction changed behavior materially. If review is unavailable, perform and label self-review.
4. Do not claim independent review, clean checks or integration without evidence. If the worktree changed during review, re-evaluate the affected findings before reporting.

## Finish

Refresh the task record using `continuity.md`. Record the current repository outcome, delivered interface, actual availability to the next repository and unverified steps separately. Do not claim that a local export is already deployed.

Apply `unslop.md`. In Russian explain what now happens, how data moves where useful, checks and limitations. Give the shortest manual scenario with preconditions, action and expected result. Identify the exact blocker for unfinished work. Omit file inventories unless requested.
