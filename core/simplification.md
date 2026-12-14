# Simplify the current change

Work only on code required by the agreed behavior. Preserve existing user edits. Optimize for a reader who needs to verify the change in this repository.

## Walk the new diff

1. Search for an established component, helper, selector, fixture or query wrapper before introducing one. Verify semantics and version before reuse.
2. Trace each new value to a consumer. Remove dead transformations and redundant derived state introduced here. Preserve loading, denied, empty and error states when they have distinct meaning.
3. Compare a direct implementation with a proposed abstraction. Extract a shared rule when there is a stable shared invariant or a real test boundary. Do not introduce configuration solely for hypothetical future variants.
4. Check whether a new dependency is essential. Prefer existing capabilities when they meet the requirement. Surface meaningful dependency changes before expanding scope.
5. Remove accidental formatting churn from your own edits only. Do not reset whole files, rename adjacent modules or clean up unrelated defects.

## Examples

- Four buttons look alike. If each opens a different dialog with different permissions, keep those differences explicit. Share a small unchanged rendering detail only where it reduces duplication safely.
- A backend mapper receives a nullable field. Check the contract before adding a default. An empty value can silently change the meaning of the response.
- A script filters videos. Reuse an existing deterministic filter when sufficient. Add persistence only if the task requires carrying state across runs.

## Comments

Remove comments that narrate assignments, obvious branches or function names. Keep public contract documentation, non-obvious business constraints and reasons for a workaround with a real source. Preserve existing useful comments. If the change invalidates one, update it alongside the behavior.

## Stop condition

Keep a longer implementation when it makes exceptional behavior or ownership clearer. Re-run affected checks after simplification. Reject a shorter version that weakens tests, type information, error reporting or accessibility.
