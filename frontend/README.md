# Frontend

Каркас создан через `create-vue`, поэтому установка и сборка уже настроены.

Стек: Vue 3, TypeScript, Vite, Pinia, Vue Router, Tailwind CSS, Vitest, ESLint, Prettier.

## Команды

```bash
npm install
npm run dev        # http://localhost:5173
npm run build      # проверка типов и сборка
npm run test:unit
npm run lint
npm run format
```

## Структура

```
src/
├── assets/       # глобальные стили, Tailwind
├── router/       # маршруты
├── stores/       # Pinia
├── views/        # страницы
├── App.vue
└── main.ts
```

Дальше появятся `components/` для чата и редактора, `api/` для клиента и `types/` для моделей. Типы API генерируются из OpenAPI, руками не дублируются.

## Что дальше

- страница чата: редактор кода, панель настроек, лента сообщений;
- подсветка кода через CodeMirror 6 и Shiki;
- стриминг ответа через `fetch` и `ReadableStream`;
- история диалогов и переходы по строкам;
- адаптивная вёрстка от 360 px.

Контракты API: [../docs/architecture.md](../docs/architecture.md).
