# Verify observable behavior and the final change

## Choose checks before editing

Read project scripts, wrapper tasks, module instructions, CI and the local profile. Check the directory, runtime and available fixtures. Use project-native commands. Do not assume scripts exist because another module uses them.

For each material requirement choose an observation that would distinguish a correct result from the prior state. Include important behavior that must remain unchanged. Preserve known pre-existing failures when evidence is available.

| Change | Evidence to collect |
| --- | --- |
| UI interaction | Visibility and availability for the relevant role, exact handler arguments, destination, request timing |
| URL or query | Correct serialized identifier and change on navigation, invalid-input behavior per contract |
| Backend rule | Test fixture, entry point, response or persisted effect, a denied or boundary case |
| Multi-module export | Producer interface and checks, consumer resolution and checks, remaining live integration |
| Small automation | Representative input, filtered output, duplicate or empty case, observable side effects |
| Text or documentation | Target output, affected references and applicable formatting or docs build |

## Execute in the right place

1. Run focused tests during implementation. For behavior changes add coverage or explain the concrete obstacle. A render-only check cannot establish which dialog opened or what payload was sent.
2. Run each applicable module's normal test, build, type and lint tasks. Check what a composite task actually includes. A skipped suite or zero matching tests is not a pass for that requirement.
3. In a UI package, confirm local scripts and package manager. Examples are `pnpm assemble`, `pnpm exec vitest run` and `pnpm lint`. Resolve runtime mismatches via an already available compatible local version limited to the process.
4. In a JVM module, inspect the Gradle wrapper, source sets, test tasks and database fixture lifecycle. Identify whether integration tests run through `test`, `check` or another task. Use the existing approved injection and fixture pattern. Run `./gradlew test` and `./gradlew build` when applicable.
5. For other stacks, use their actual repository checks. Never install a new toolchain, rewrite lockfiles or alter global settings merely to silence a failed check.
6. After corrections, rerun checks whose inputs have changed. Verify final combined changes, including relevant newly created files.

## Respond to failures

| Finding | Action |
| --- | --- |
| Caused by this change | Isolate the first relevant diagnostic, correct it and repeat the failing check |
| Present beforehand | Cite baseline evidence and distinguish impact on the requested result |
| Origin unknown | Say so. Do not label it pre-existing by assumption |
| Missing access, runtime or dependency | Try a permitted local equivalent and state its coverage. Keep the original result visible |
| Intermittent result | Compare repeat conditions and identify instability. A later pass alone does not establish a stable fix |

Never delete meaningful assertions, accept snapshots blindly, use unrelated suppressions or skip checks to manufacture a green result. Stop repetitive retries once there is no new discriminating evidence. Complete independent work.

## Report accurately

For each material check keep its command, module, latest result and limitation. Use passed, failed, blocked or not run. Distinguish an attempted failure from an unavailable prerequisite. Give a remaining manual check as precondition, action and expected outcome. Local compilation does not verify a deployment. Leave shared-environment publication and manual endpoint testing to the developer.

## Local check runner

Where permitted use the installed helper in continuity.md with arguments such as `verify --dir ui assemble vitest lint` or `verify gradle-test gradle-build`. Inspect the planned commands and trusted repository scripts first. Add `--run` to execute applicable checks. Never treat planned as passed. Read test counts and skipped tasks in the actual output. Inspect failures even on a partial run. The runner reports process exits only. Use the terminal directly for other checks, unavailable helpers and focused tests.
