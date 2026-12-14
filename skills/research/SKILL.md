---
name: research
description: Investigate an existing code path, business rule, service contract, defect or test-data example. Use for questions such as "where does this value come from?" or "find a case on the test stand". Return evidence without modifying state.
---

# Research

Work read-only. Answer the question even when it arrives as a pasted ticket. A report of a symptom alone does not authorize edits. Leave repositories, task notes, external records and PR discussions unchanged.

## Establish the question

1. Restate the requested decision internally. Identify the observable result that would settle it.
2. Check the current module, revision and any local changes relevant to the question. Distinguish the version in the worktree from a deployed or released version.
3. Read the applicable project rules, then `~/.harness-local/profile.md` and `~/.harness-local/core/context-discovery.md` when available. Resolve actual tool names from this session. A profile describes preferred sources, not permission to access them.
4. If one missing fact prevents choosing a target, ask for that fact. Otherwise investigate before asking questions. For a narrow lookup stop once the evidence answers it.

## Choose a path

### Trace a business rule or field

- Start at the closest observable boundary. For UI, find the rendering condition, selector or hook. For backend, find the endpoint, event handler or scheduled entry point.
- Follow actual values through transformations. Record where a field can be omitted, renamed, defaulted, cached or filtered by a role or flag.
- For each repository boundary, verify the consumed version and the producing contract. Prefer configured cross-repository tools. Name the last verified hop when the next is unavailable.
- Check a meaningful counterexample. If the code checks both role and status, a matching status alone is insufficient.
- For a question about history or intent, distinguish current behavior from a documented rationale. Do not invent a rationale from implementation details.

### Find a test case

1. Derive a predicate from the target scenario. Include relevant tenant or test scope, user prerequisites, status, effective date and feature flags. Distinguish conditions stored in the database from runtime checks.
2. Confirm the permitted test environment and the local database workflow. Use that workflow in read-only mode. If the environment is ambiguous, ask before querying.
3. Verify table relationships against mappings or schema. Limit scope and columns. Use a small result limit and the least information necessary to reproduce the case. Avoid broad exports.
4. Validate a candidate against every observable condition. Describe any remaining role, API or time checks. Never present database eligibility as proof that a button actually appears.
5. If there are no matches, identify the first unsatisfied condition when inexpensive and permitted. Keep the requested criteria intact. If access is missing, give the verified search criteria and name the missing source.
6. Return only permitted test references in chat. Exclude rows, personal data and payloads from notes and delegation.

### Explain a defect

Use the read-only steps in `~/.harness-local/core/diagnosing-bugs.md`. Trace the first divergence. Separate observations, likely cause and the next discriminating check. Offer a correction only as a proposal. Do not run a reproducer that mutates state.

## Delegate selectively

For a separate local question, use `harness_researcher` when available and permitted. Specify the target symbol, revision, question and evidence needed. If the worker lacks a required MCP tool, make the lookup in the main session and pass only the necessary facts. Do not claim that a delegated lookup occurred without a result.

## Deliver the answer

Lead with the finding. Cite paths and symbols, revisions or an approved source beside each important claim. Label contradictions and gaps. If a link is inaccessible, request only the missing excerpt after completing other useful research.

Example for an incomplete trace, in Russian.

> Кнопка доступна при статусе READY и праве EDIT. Оба условия проверяет canEdit. В тестовой БД нашёл подходящий статус. Право приходит из текущей сессии, его ещё нужно проверить под тестовой ролью.

Apply `~/.harness-local/core/unslop.md`. Preserve the distinction between confirmed and inferred behavior. Stop after the answer.
