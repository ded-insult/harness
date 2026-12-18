# Источники и решения

Здесь собраны ссылки для дальнейшего развития проекта. Комплект содержит собственные инструкции, основанные на обсуждённых подходах. Исходные репозитории и стенограммы в поставку не входят.

- [Matt Pocock, каталог Skills](https://www.aihero.dev/skills) и [его пример большой задачи](https://www.aihero.dev/watch-me-ship-a-21-000-line-feature-with-mattpocock-skills~ez95n). Исследование перед интервью, декомпозиция по поведению, согласование требований.
- [pstack](https://github.com/cursor/plugins/tree/main/pstack), [unslop](https://github.com/cursor/plugins/blob/main/pstack/skills/unslop/SKILL.md) и [доклад Lauren Tan](https://www.youtube.com/watch?v=O_zcc6Xl12g). Выбор глубины работы, проверка поведения, редактура сообщений.
- [Addy Osmani](https://github.com/addyosmani/agent-skills) и [Ponytail](https://github.com/dietrichgebert/ponytail). Проверки, диагностика и простота изменений.
- GigaCode CLI на GitVerse. [Память](https://gitverse.ru/docs/ai/ai-assistant-gigacode/gigacode-cli/memory), [скиллы](https://gitverse.ru/docs/ai/ai-assistant-gigacode/gigacode-cli/skills), [субагенты](https://gitverse.ru/docs/ai/ai-assistant-gigacode/gigacode-cli/subagents), [команды](https://gitverse.ru/docs/ai/ai-assistant-gigacode/gigacode-cli/commands), [MCP](https://gitverse.ru/docs/ai/ai-assistant-gigacode/gigacode-cli/mcp).
- Codex. [Инструкции](https://developers.openai.com/codex/guides/agents-md/), [скиллы](https://developers.openai.com/codex/skills/), [субагенты](https://developers.openai.com/codex/subagents/).
- [Изменения pstack в ноябре 2026](https://github.com/cursor/plugins/commit/2f87c854fe3e2fcda44ca86b46ede35aad3c46b7). Сокращение повторяющихся инструкций и выбор режима.
- [MCP, инициализация](https://modelcontextprotocol.io/specification/2025-11-25/basic/lifecycle) и [вызов инструментов](https://modelcontextprotocol.io/specification/2025-11-25/server/tools). Локальный сервер использует stdio.
