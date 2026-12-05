# Backend

Планируемая структура после первого спринта:

```
backend/
├── app/
│   ├── main.py          # сборка FastAPI
│   ├── config.py        # настройки из окружения
│   ├── api/             # роуты и SSE
│   ├── schemas/         # Pydantic-модели
│   ├── services/        # сценарии: explain, dialogue, quiz, feedback
│   ├── llm/             # шлюз и адаптеры провайдеров
│   ├── rag/             # клиент Qdrant и поиск
│   ├── code_analysis/   # tree-sitter и блоки
│   └── repositories/    # PostgreSQL, кэш в памяти
├── migrations/          # Alembic
├── tests/               # тесты бэкенда
├── pyproject.toml
└── Dockerfile
```

Правило зависимостей: `api → services → llm / rag / code_analysis → repositories`. Обратные импорты запрещены.

Контракты и эндпоинты: [../docs/architecture.md](../docs/architecture.md).
Требования: [../docs/tz.md](../docs/tz.md).
