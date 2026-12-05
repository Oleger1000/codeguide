# Frontend

Планируемая структура после первого спринта:

```
frontend/
├── src/
│   ├── app/          # провайдеры, роутер
│   ├── pages/        # главная, история, диалог
│   ├── widgets/      # чат, редактор, панель настроек
│   ├── entities/     # диалог, сообщение, фрагмент
│   ├── shared/       # API-клиент, UI-кит, утилиты
│   └── styles/
├── public/
├── package.json
└── vite.config.ts
```

Стек: React 18, TypeScript strict, Vite, Tailwind, shadcn/ui, TanStack Query, Zustand, CodeMirror 6, Shiki.

Типы API генерируются из OpenAPI, руками не дублируются. Стриминг через `fetch` и `ReadableStream`, без сторонних SSE-библиотек.

Макеты и сценарии: [../docs/05-architecture.md](../docs/05-architecture.md).
