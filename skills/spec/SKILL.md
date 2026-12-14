---
name: spec
description: Turn an ambiguous ticket, feature idea, defect or cross-repository change into an agreed engineering plan. Use for requirements interviews, acceptance criteria and scope decisions before implementation.
---

# Specify a change

Accept pasted text, earlier discussion, a task key with a record, or an accessible reference. A key alone does not imply access to a tracker. Keep application code, branches, external systems and PRs unchanged. The only optional write is the local task record.

## 1. Understand the intended change

- Read the applicable rules and `~/.harness-local/profile.md`. Use `~/.harness-local/core/context-discovery.md` for evidence. If access is unavailable, work from permitted project files and the conversation.
- Capture the user's outcome, current behavior, explicit constraints and excluded work. Preserve decisions already made. A requested technique may be a proposed solution to a broader problem.
- If the ticket depends on an unreadable screenshot, identify which missing detail changes the behavior. Ask only for that detail. Never claim to have seen the layout.
- Find a comparable implementation and the actual extension point. Verify wrapper APIs, producer and consumer versions, test fixtures and a realistic verification path. Record which module owns each decision.
- For a reported bug, use the investigation steps in `~/.harness-local/core/diagnosing-bugs.md`. Avoid planning a permanent fix around an unverified cause.

## 2. Choose the smallest useful plan

| Evidence | Produce |
| --- | --- |
| One understood change and one direct check | A short proposed change and check in chat. No task file. |
| One coherent feature with conditions or unclear requirements | One engineering plan with decisions, affected modules and acceptance checks. |
| Multiple independently testable outcomes, delivery boundaries or high regression risk | The same plan plus a state matrix or dependency order where useful. |

Use the complexity of the behavior. The number of files by itself is a poor guide. A lookup in another repository does not imply a change there.

## 3. Resolve decisions

Follow `~/.harness-local/core/grilling.md`. Answer technical questions from evidence first. Ask the user one numbered batch of remaining product questions. Give a recommended choice, reason and consequence for each. If a prior answer determines the available choices, resolve that dependency first.

Keep the decision at the exact scope supported by evidence. An analogue that hides a button says nothing about hiding the containing widget or its help dialog. Ask explicitly if that distinction matters.

When code and ticket conflict, show the current observable behavior and the proposed change. Never silently preserve an existing bug or treat a convention as a product requirement. If no decisions remain, proceed directly to the plan.

## 4. Design verifiable work

1. Name the user-visible outcome and non-goals.
2. State the agreed behavior and unresolved decisions separately. Include roles, inputs, conditions, requests and failure states only where relevant.
3. Identify the files or symbols that own each behavior, verified reusable components, contract changes and dependencies.
4. Group changes into independently demonstrable outcomes. Prefer one end-to-end path first. Separate a prerequisite contract change only when consumers genuinely depend on it.
5. For each outcome specify a precondition, action, observable result and check. Include a negative case for gated actions and a regression check for behavior that must survive.
6. Separate checks the agent can execute from checks requiring a stand, publication or manual UI inspection. State what evidence permits moving to the consumer repository.

### Example of a two-module feature

For a widget with four actions and a help dialog, start with one action reaching its real dialog through the exported widget. Verify that the host can supply the required arguments. Group the remaining actions if they share the same contract. Keep distinct parameter mappings visible in the matrix. Check that the help dialog uses its own strategy data. Include a host integration check even if publication is pending.

## 5. Handoff

Use `~/.harness-local/core/continuity.md` for standard and large tasks. Save an accessible record as draft or awaiting approval. If local storage is unavailable, put the plan and key in chat. Do not mark an unapproved proposal as agreed.

Apply `~/.harness-local/core/unslop.md`. Return either the blocking questions or a reviewable plan. Wait for explicit approval or IMPLEMENT referring to this plan. A reply clarifying a single requirement does not authorize code changes.
