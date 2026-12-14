# Diagnose a defect at the first incorrect boundary

Use only the observational steps for research. Make changes only when the user requested a fix. For a report from a shared environment, keep raw payloads and private values out of persisted notes.

## Establish a failing observation

- Name the expected behavior, actual behavior, triggering input, environment and revision where known.
- Find a comparable successful path. Choose the smallest repeatable check that distinguishes the two.
- Prefer an existing focused test, isolated fixture or harmless local reproduction. Do not mutate a shared environment to reproduce an incident.
- If the live path is inaccessible, state which boundary can be observed. A local reproduction verifies only the tested condition.

## Trace and discriminate

Follow the input in execution order. At each relevant boundary compare the received value, transformation and output. Stop at the first divergence. Include data dependencies, conditional execution, route changes and stale cached results where applicable.

For each plausible cause, identify a prediction and a check that could disprove it. Start with the check that separates competing explanations most cheaply. Update the hypothesis after a contradictory result. Avoid stacking several speculative fixes before retesting.

### Example of a malformed request

Observed path ends in `/NaN`. The user opened a valid route with id 42.

| Observation | Next check |
| --- | --- |
| Route has 42, component receives undefined | Verify parameter name, route binding and removal of the parameter hook |
| Component has 42, query arguments omit it | Trace mapping, destructuring and wrapper signature |
| Arguments have 42, serialized URL contains NaN | Isolate coercion and URL construction |
| First route works, next route still uses 42 | Check query key, captured values and refresh on navigation |

Restoring valid identifier propagation and guarding a genuinely missing identifier are separate decisions. Never choose zero as a fallback without a contract. Blocking all invalid calls can hide that a valid page no longer loads.

## Correct and verify

- Fix the earliest incorrect behavior owned by the task. Respect upstream contracts. Add a defensive check only where the expected invalid-input behavior is established.
- Add a regression assertion for the original failure. Demonstrate that it distinguishes the broken path if possible without disturbing existing edits. Test-first ordering is optional.
- Verify a valid case and a meaningful nearby case. For a route bug, test the actual identifier in the outgoing request and a route change if relevant. Assert missing-id handling only when its contract is known.
- Remove temporary probes. Re-run affected checks. Record any observation that still requires the user's stand.

If the same symptom returns with a new response, compare the deployed revision, request and response with the last passing case. Treat a different failing boundary as new evidence. Report the verified cause or the narrowest remaining hypothesis.
