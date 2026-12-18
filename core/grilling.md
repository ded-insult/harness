# Resolve requirements with the developer

Find the smallest set of decisions that changes product behavior, scope or acceptance. Keep the interview in Russian. Do not ask the developer to locate code you can inspect.

## Before the first question

1. Extract the user goal, trigger, affected role, visible result and excluded actions.
2. Compare the ticket with the actual implementation and a close analogue. Record settled decisions. Separate an example from a binding requirement.
3. Classify each uncertainty as discoverable from code, a product decision, an environment constraint or a reversible implementation choice.
4. Resolve discoverable facts with the appropriate source. Choose reversible details using local conventions. Ask about product choices and access that materially block progress.
5. If a single answer determines where to search, ask it first. Otherwise complete exploration before asking.

## Ask one useful batch

Number the independent questions. For each, include the trigger, distinct possible outcomes, one recommended option and a concrete reason. When the evidence does not justify a default, explain the trade-off honestly. Do not present a proposed answer as an approved rule. Never ask again for an answer already in the current record.

Example for an ambiguous UI ticket.

> 1. Если роль разрешает действие, а сервер вернул запрет, кнопку скрывать или блокировать? Предлагаю блокировать, если интерфейс должен показать причину запрета. Для скрытия нужен отдельный критерий.
> 2. Загружать стратегии при открытии подсказки или вместе с виджетом? Предлагаю при открытии, если данные нужны только в модалке и допустимо ожидание.

If a screenshot is unreadable, ask for the behavior or layout difference that cannot be established from the component and the available text. For unknown constraints help the developer formulate one exact question for the analyst.

## Test the answers against scenarios

For conditional behavior keep the relevant matrix columns only.

| Role / state | Backend value | Visibility | Enabled | Trigger | Parameters and destination | Expected result |
| --- | --- | --- | --- | --- | --- | --- |

- Verify priority when two rules apply. Example: a permitted role, a disabled action and a missing identifier occur together.
- Distinguish opening a dialog from submitting it. State when the request fires and which identifier it uses.
- Separate container visibility, action visibility and action availability. A restriction on a single action does not automatically hide its siblings or the entire widget.
- Group rows only if all relevant behavior matches. Two buttons with different payloads need separate checks even if they look identical.
- Avoid enumerating an entire Cartesian product. Cover each distinct rule, boundary and meaningful interaction.
- Turn decisions into observable acceptance criteria. Replace “works correctly” with the exact event, arguments and outcome.

## Close the interview

Reconcile corrections, flag contradictions with evidence and update only the affected decisions. If the user asks to stop discussing, proceed with confirmed scope and explicit safe assumptions. Do not invent missing permissions or irreversible choices. When remaining unknowns do not affect implementation, present the plan once.

## Completion check for every SPEC

Do the interview analysis even if the answer is no further questions. For each applicable area distinguish a source-backed answer from a user decision, a proposed default and an unresolved issue. Record the material results. Do not send an exhaustive internal checklist to the user.

- Who sees the container, who can perform each action, and when?
- Which value is mandatory, where does it come from, and what happens if absent?
- What triggers each request or effect? Which failure changes the visible state?
- Which module owns each contract? How can the user tell the change works?

If a missing choice changes behavior, save it in the active SPEC record before asking. On a plain reply, continue SPEC and update that same record. Answers alone never start implementation. With no material uncertainty, cite the decisions already supported by evidence and present the plan. Preserve the task status line even when asking a single question.
