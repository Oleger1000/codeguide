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
│   └── repositories/    # PostgreSQL, Redis
├── migrations/          # Alembic
├── tests/               # тесты бэкенда
├── pyproject.toml
└── Dockerfile
```

Правило зависимостей: `api → services → llm / rag / code_analysis → repositories`. Обратные импорты запрещены.

Контракты и эндпоинты: [../docs/05-architecture.md](../docs/05-architecture.md).
Требования: [../docs/03-tz.md](../docs/03-tz.md).
