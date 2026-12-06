# Передача backend-разработчику

Архив `codeguide-backend-handoff-v2.zip` содержит текущий репозиторий без `node_modules`, `frontend/dist`, `backend/.venv`, `backend/codeguide.db` и локальных кешей. Backend MVP уже реализован, frontend подключён к API.

## Что уже готово

- `backend/`: FastAPI, SQLite, mock-провайдер, SSE-стриминг, feedback, quiz и глоссарий;
- `frontend/`: рабочий интерфейс с редактором, чатом, историей, тёмной темой и демо-режимом;
- `docs/`: ТЗ, архитектура, план, оценка качества и этот контракт;
- `ml/`, `data/`, `tests/`: заготовки под ML, корпус и тесты;
- `.env.example`: переменные окружения;
- `shots/`: актуальные скриншоты и лист согласования.

## Что осталось

- подключить реальный LLM-провайдер вместо mock;
- собрать RAG-корпус и подключить Qdrant;
- расширить тесты и CI;
- проверить контракт на реальных ответах модели;
- при необходимости добавить в `GET /dialogues` уровень, режим и число сообщений, чтобы история была информативнее.

## Контракт первого спринта

Раздел ниже фиксирует договорённости по API. Все эндпоинты из списка уже реализованы в mock-режиме; примеры остаются источником истины для frontend и для будущих изменений.

Приоритет эндпоинтов:

1. `GET /api/v1/health`
2. `POST /api/v1/snippets`
3. `POST /api/v1/dialogues`
4. `POST /api/v1/dialogues/{id}/messages` с SSE и mock-провайдером
5. `GET /api/v1/dialogues/{id}`
6. `POST /api/v1/messages/{id}/feedback`
7. `POST /api/v1/dialogues/{id}/quiz`
8. `GET /api/v1/glossary/{term}`

Примеры ниже задают предлагаемую структуру ответов. Если backend хочет изменить поля, согласуйте это с frontend до реализации и обновите `docs/architecture.md`.

Базовый путь: `/api/v1`. Формат: JSON UTF-8. Ошибки: JSON с полями `code`, `message`, `request_id`.

Идентификаторы: UUID v4 в виде строки. Время: ISO 8601 UTC с суффиксом `Z`.

Номера строк: целые, нумерация с 1, диапазоны включают границы.

Коды языков: `python`, `javascript`, `typescript`, `java`, `cpp`, `go`, `unknown`.

Уровни: `school`, `student`, `beginner`.

Режимы: `lines`, `blocks`, `analogy`.

Оценка ответа: `rating` равен `1` или `-1`.

Не переименовывайте поля без согласования с frontend: на них будет опираться API-клиент и генерация типов из OpenAPI.

## Эндпоинты

### GET /api/v1/health

Ответ `200`:

```json
{
  "status": "ok",
  "version": "0.1.0",
  "providers": [
    { "name": "mock", "status": "up" }
  ]
}
```

### POST /api/v1/snippets

Запрос:

```json
{
  "content": "def average_grades(students):\n    ...",
  "language": "auto",
  "filename": "grades.py"
}
```

Правила:

- `content` не пустой, не бинарный, до 1 МБ и 800 строк;
- `language` равен `auto` или одному из кодов языков;
- при `auto` язык определяется по содержимому и расширению файла;
- пустой ввод и превышение лимита дают `422` с понятным сообщением.

Ответ `201`:

```json
{
  "id": "6f1c2a4e-7b1d-4f4b-9c2e-1a2b3c4d5e6f",
  "language": "python",
  "blocks": [
    {
      "start_line": 1,
      "end_line": 16,
      "kind": "function",
      "name": "average_grades"
    },
    {
      "start_line": 19,
      "end_line": 23,
      "kind": "assignment",
      "name": "students"
    }
  ]
}
```

`blocks` нужен для режима «По блокам» и для подсветки. Если парсер не смог выделить блоки, верните пустой массив, а не ошибку.

### POST /api/v1/dialogues

Запрос:

```json
{
  "snippet_id": "6f1c2a4e-7b1d-4f4b-9c2e-1a2b3c4d5e6f",
  "level": "student",
  "mode": "blocks"
}
```

Ответ `201`:

```json
{
  "id": "0d9a7c2b-4e6f-4a1b-8c3d-2e4f6a8b0c1d",
  "title": "Разбор grades.py",
  "status": "active",
  "created_at": "2026-12-05T10:00:00Z"
}
```

`title` можно построить из имени файла или первой строки. Если имя недоступно, используйте «Разбор кода».

### POST /api/v1/dialogues/{id}/messages

Запрос:

```json
{
  "content": "Почему здесь round(..., 1)?"
}
```

Ответ: `200` с `Content-Type: text/event-stream`.

Заголовки:

```text
Cache-Control: no-cache
Connection: keep-alive
X-Accel-Buffering: no
```

События идут в таком порядке:

```text
event: meta
data: {"message_id":"...","provider":"mock","model":"mock-v1","prompt_version":"1"}

event: delta
data: {"text":"Второй аргумент "}

event: delta
data: {"text":"задаёт количество знаков."}

event: line_refs
data: {"ranges":[{"start":5,"end":8},{"start":10,"end":14}]}

event: sources
data: {"title":"Python 3.13: dict.items()","url":"https://docs.python.org/3/library/stdtypes.html#dict.items","chunk_id":"..."}

event: done
data: {"tokens_in":1200,"tokens_out":340,"latency_ms":2100}
```

Правила:

- `meta` приходит первым и содержит `message_id`;
- `delta` можно отправлять любыми порциями, frontend склеивает текст;
- `line_refs` и `sources` необязательны, но если есть, приходят до `done`;
- `done` закрывает поток;
- при ошибке отправьте `event: error` с `{"code":"...","message":"...","retryable":true}` и закройте поток;
- если клиент отключился, прекратите генерацию и не пишите тело кода в логи;
- сохраняйте сообщение в SQLite после `done`, чтобы не хранить неполный ответ.

Ошибки: `404`, если диалог не найден; `422`, если сообщение пустое или длиннее 4000 символов; `429` при превышении лимита 30 запросов в минуту.

### GET /api/v1/dialogues/{id}

Ответ `200`:

```json
{
  "id": "0d9a7c2b-4e6f-4a1b-8c3d-2e4f6a8b0c1d",
  "snippet_id": "6f1c2a4e-7b1d-4f4b-9c2e-1a2b3c4d5e6f",
  "title": "Разбор grades.py",
  "level": "student",
  "mode": "blocks",
  "status": "active",
  "messages": [
    {
      "id": "3c5e7a9b-1d2f-4b4c-8e6a-0f1d2c3b4a59",
      "role": "assistant",
      "content": "Второй аргумент задаёт количество знаков.",
      "line_refs": [{ "start": 5, "end": 8 }],
      "sources": [],
      "rating": null,
      "created_at": "2026-12-05T10:00:05Z"
    }
  ],
  "quiz": [],
  "created_at": "2026-12-05T10:00:00Z",
  "updated_at": "2026-12-05T10:00:05Z"
}
```

`role`: `user` или `assistant`. `rating`: `null`, `1` или `-1`.

### POST /api/v1/messages/{id}/feedback

Запрос:

```json
{
  "rating": 1,
  "comment": "Понятно, спасибо"
}
```

Ответ: `204` без тела. Повторная оценка перезаписывает предыдущую.

### POST /api/v1/dialogues/{id}/quiz

Ответ `201`:

```json
{
  "items": [
    {
      "id": "q1",
      "question": "Что вернёт функция для пустого списка оценок?",
      "options": ["0", "None", "Ошибку", "Среднее по другим студентам"],
      "answer_index": 0,
      "explanation": "Ветка if not grades записывает 0."
    }
  ]
}
```

Нужно 3–5 вопросов. Схему ответа валидируйте, при битом JSON сделайте до двух повторов.

### GET /api/v1/glossary/{term}

Ответ `200`:

```json
{
  "term": "dict.items()",
  "definition": "Метод возвращает пары ключ-значение словаря.",
  "source": {
    "title": "Python 3.13: dict.items()",
    "url": "https://docs.python.org/3/library/stdtypes.html#dict.items"
  }
}
```

### GET /api/v1/dialogues

Ответ `200`:

```json
{
  "items": [
    {
      "id": "0d9a7c2b-4e6f-4a1b-8c3d-2e4f6a8b0c1d",
      "title": "Разбор grades.py",
      "status": "active",
      "updated_at": "2026-12-05T10:00:05Z"
    }
  ],
  "next_cursor": null
}
```

История привязана к анонимному `client_token` в cookie. Если cookie нет, создайте её при первом запросе: `HttpOnly`, `SameSite=Lax`, срок 90 дней. CORS должен разрешать credentials для `FRONTEND_ORIGIN`.

## Модель данных

Четыре таблицы из `docs/architecture.md`:

| Таблица | Поля |
|---|---|
| `snippets` | `id`, `language`, `content`, `content_hash`, `created_at`, `expires_at` |
| `dialogues` | `id`, `client_token`, `snippet_id`, `level`, `mode`, `title`, `status`, `quiz`, `created_at`, `updated_at` |
| `messages` | `id`, `dialogue_id`, `role`, `content`, `line_refs`, `sources`, `provider`, `model`, `tokens_in`, `tokens_out`, `latency_ms`, `rating`, `rating_comment`, `created_at` |
| `llm_requests` | `id`, `request_id`, `provider`, `model`, `status`, `tokens_in`, `tokens_out`, `latency_ms`, `error_code`, `created_at` |

Индексы: `messages(dialogue_id, created_at)`, `dialogues(client_token, updated_at)`, `snippets(content_hash)`.

Сроки хранения: диалоги и фрагменты 90 дней, журнал вызовов 30 дней. Удаление диалога каскадно удаляет сообщения.

## Mock-провайдер

Mock-режим нужен для тестов, демо и разработки frontend без ключей.

Требования:

- не ходит в сеть;
- возвращает детерминированный ответ для одного и того же запроса;
- отдаёт те же SSE-события, что и реальный провайдер;
- поддерживает три сценария: первичное объяснение, уточняющий вопрос, проверочные вопросы;
- задержку между `delta` можно задать переменной окружения, по умолчанию 30–50 мс;
- в `meta` пишет `provider: "mock"`, `model: "mock-v1"`.

## Окружение и запуск

Скопируйте `.env.example` в `.env` и заполните значения. Для mock-режима ключи провайдеров не нужны.

Минимальный набор:

```text
APP_ENV=demo
# DATABASE_URL можно не задавать: по умолчанию backend/codeguide.db
FRONTEND_ORIGIN=http://localhost:5173
API_PORT=8000
LLM_TIMEOUT_SECONDS=60
RATE_LIMIT_PER_MINUTE=30
```

Запуск одной командой:

```bash
cp .env.example .env
./start.sh
```

API: `http://localhost:8000`, Swagger: `http://localhost:8000/docs`, frontend: `http://localhost:5173`. На Windows используется `start.bat`.

Запуск только backend:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

SQLite не требует установки, Docker и отдельного пользователя БД. Файл `backend/codeguide.db` создаётся автоматически, данные сохраняются между перезапусками. Включены WAL, `foreign_keys=ON` и индексы под историю и сообщения.

## Критерии приёмки

- `./start.sh` поднимает API и создаёт `backend/codeguide.db` без Docker и отдельного сервера БД.
- История диалогов сохраняется после перезапуска API.
- `GET /api/v1/health` отвечает `200` и показывает статус базы.
- Swagger открывается на `/docs`, схема OpenAPI соответствует примерам выше.
- `POST /api/v1/snippets` принимает код, определяет язык и возвращает блоки.
- `POST /api/v1/dialogues` создаёт диалог и возвращает `id`.
- SSE-поток отдаёт `meta`, `delta`, `line_refs`, `sources`, `done` в стабильном порядке.
- CORS разрешает запросы с `http://localhost:5173` с credentials.
- Ошибки имеют поля `code`, `message`, `request_id`.
- Mock-режим работает без интернета.
- Тесты покрывают snippets, dialogues и SSE.
- `ruff check`, `mypy`, `pytest` проходят.
- Тело пользовательского кода не попадает в логи.

## Что нужно от frontend

Frontend сейчас работает на mock-данных в `frontend/src/data/mockCode.ts`. После первого эндпоинта нужно:

- получить от backend OpenAPI-схему или стабильные примеры ответов;
- подключить API-клиент и типы из OpenAPI;
- заменить mock-код на загрузку фрагмента;
- подключить SSE через `fetch` и `ReadableStream`;
- добавить состояния загрузки, ошибки и пустого диалога.

Пока backend не готов, frontend не вызывает API. Это сделано намеренно, чтобы не привязываться к неустойчивому контракту.

## Связь и порядок работы

- Ветки: `feat/...`, `fix/...`, `docs/...`, `test/...`.
- Один PR решает одну задачу, нужен ревьюер.
- Перед PR: `ruff check`, `mypy`, `pytest`.
- Секреты только в `.env`, в репозитории лежит `.env.example`.
- При изменении полей ответа сначала обновите `docs/architecture.md` и пришлите контракт frontend-разработчику.
