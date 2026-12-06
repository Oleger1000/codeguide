# HTTP API

Базовый адрес: `http://localhost:8000/api/v1`.
Swagger с интерактивными формами: `http://localhost:8000/docs`.

Сервер ставит анонимный `client_token` в cookie. Передавайте cookie между запросами, иначе диалоги не найдутся. В браузере это происходит само, в curl нужны `-c cookie.txt -b cookie.txt`.

Данные лежат в SQLite (`backend/codeguide.db` по умолчанию). Фрагменты, диалоги, сообщения, оценки, квизы и журнал вызовов сохраняются после перезапуска сервера. Файл создаётся автоматически при старте.

Ошибки возвращаются в одном формате:

```json
{
  "code": "INVALID_INPUT",
  "message": "Код не может быть пустым.",
  "request_id": "a11ff1a796bc4c988eeef4fa60c1c809"
}
```

| Код | Когда |
|---|---|
| 404 | Объект не найден или принадлежит другому клиенту |
| 422 | Некорректные данные: пустой код, длинное сообщение, лимиты |
| 429 | Превышен лимит запросов в минуту |

---

## GET /health

Проверка, что API поднялся.

```bash
curl http://localhost:8000/api/v1/health
```

```json
{
  "status": "ok",
  "version": "0.1.0",
  "database": { "engine": "sqlite", "status": "up" },
  "providers": [{ "name": "mock", "status": "up" }]
}
```

---

## POST /snippets

Принимает код, определяет язык и размечает блоки. Ограничения: 1 МБ и 800 строк.

Поля запроса:

| Поле | Тип | Обязательное | Комментарий |
|---|---|---|---|
| `content` | string | да | Исходный код |
| `language` | string | нет | `auto` по умолчанию, либо `python`, `javascript`, `typescript`, `java`, `cpp`, `go` |
| `filename` | string | нет | Помогает определить язык по расширению |

```bash
curl -c cookie.txt -H 'Content-Type: application/json' \
  -d '{"content":"def average(values):\n    return sum(values) / len(values)\n","filename":"grades.py"}' \
  http://localhost:8000/api/v1/snippets
```

```json
{
  "id": "fe42e62f-e1bd-4a56-900e-d2e4599aa4ef",
  "language": "python",
  "blocks": [
    {
      "start_line": 1,
      "end_line": 2,
      "kind": "function",
      "name": "average"
    }
  ]
}
```

---

## POST /dialogues

Создаёт диалог вокруг фрагмента.

| Поле | Тип | Обязательное | Значения |
|---|---|---|---|
| `snippet_id` | string | да | `id` из `POST /snippets` |
| `level` | string | нет | `school`, `student` (по умолчанию), `beginner` |
| `mode` | string | нет | `lines`, `blocks` (по умолчанию), `analogy` |

```bash
curl -c cookie.txt -b cookie.txt -H 'Content-Type: application/json' \
  -d '{"snippet_id":"fe42e62f-e1bd-4a56-900e-d2e4599aa4ef","level":"student","mode":"blocks"}' \
  http://localhost:8000/api/v1/dialogues
```

```json
{
  "id": "c8d25c5b-e9bd-42fa-8714-51f64e4de907",
  "title": "Разбор grades.py",
  "status": "active",
  "created_at": "2026-12-05T19:53:54.794418Z"
}
```

---

## POST /dialogues/{dialogue_id}/messages

Отправляет вопрос и возвращает ответ потоком SSE (`text/event-stream`).

```bash
curl -N -b cookie.txt -H 'Content-Type: application/json' \
  -d '{"content":"Почему здесь используется round?"}' \
  http://localhost:8000/api/v1/dialogues/c8d25c5b-e9bd-42fa-8714-51f64e4de907/messages
```

События идут по порядку:

| Событие | Данные |
|---|---|
| `meta` | `message_id`, `provider`, `model`, `prompt_version` |
| `delta` | `text` — очередной кусок ответа |
| `line_refs` | `ranges`: какие строки кода упомянуты |
| `sources` | `title`, `url`, `chunk_id` — источник из документации |
| `done` | `tokens_in`, `tokens_out`, `latency_ms` |
| `error` | `code`, `message`, `retryable` — вместо остальных событий |

Пример потока (куски `delta` сокращены):

```text
event: meta
data: {"message_id": "5611a250-a483-422f-b672-7428aa094f0f", "provider": "mock", "model": "mock-v1", "prompt_version": "1"}

event: delta
data: {"text": "Разберу по шагам, как это работает. В ко"}

event: delta
data: {"text": "де выделен блок average_grades, строки 1"}

event: line_refs
data: {"ranges": [{"start": 1, "end": 10}]}

event: sources
data: {"title": "Python 3: встроенные функции", "url": "https://docs.python.org/3/library/functions.html", "chunk_id": "python-builtins"}

event: done
data: {"tokens_in": 98, "tokens_out": 74, "latency_ms": 48}
```

---

## GET /dialogues

Последние 50 диалогов текущего клиента.

```bash
curl -b cookie.txt http://localhost:8000/api/v1/dialogues
```

```json
{
  "items": [
    {
      "id": "c8d25c5b-e9bd-42fa-8714-51f64e4de907",
      "title": "Разбор grades.py",
      "status": "active",
      "updated_at": "2026-12-05T19:53:55.013116Z"
    }
  ],
  "next_cursor": null
}
```

---

## GET /dialogues/{dialogue_id}

Диалог с сообщениями и квизом.

```bash
curl -b cookie.txt http://localhost:8000/api/v1/dialogues/c8d25c5b-e9bd-42fa-8714-51f64e4de907
```

```json
{
  "id": "c8d25c5b-e9bd-42fa-8714-51f64e4de907",
  "snippet_id": "fe42e62f-e1bd-4a56-900e-d2e4599aa4ef",
  "title": "Разбор grades.py",
  "level": "student",
  "mode": "blocks",
  "status": "active",
  "messages": [
    {
      "id": "a345f4be-409c-4ca2-8024-4311c07624e0",
      "role": "user",
      "content": "Почему здесь используется round?",
      "line_refs": [],
      "sources": [],
      "rating": null,
      "created_at": "2026-12-05T19:53:54.880512Z"
    },
    {
      "id": "5611a250-a483-422f-b672-7428aa094f0f",
      "role": "assistant",
      "content": "Разберу по шагам, как это работает…",
      "line_refs": [{ "start": 1, "end": 10 }],
      "sources": [
        {
          "title": "Python 3: встроенные функции",
          "url": "https://docs.python.org/3/library/functions.html",
          "chunk_id": "python-builtins"
        }
      ],
      "rating": null,
      "created_at": "2026-12-05T19:53:54.938514Z"
    }
  ],
  "quiz": [],
  "created_at": "2026-12-05T19:53:54.794418Z",
  "updated_at": "2026-12-05T19:53:54.934144Z"
}
```

---

## GET /dialogues/{dialogue_id}/export

Диалог в формате Markdown: заголовок, настройки, код, сообщения, проверочные вопросы и источники. Ответ приходит с `Content-Type: text/markdown` и заголовком `Content-Disposition: attachment`.

```bash
curl -b cookie.txt -OJ \
  http://localhost:8000/api/v1/dialogues/c8d25c5b-e9bd-42fa-8714-51f64e4de907/export
```

````markdown
# Разбор grades.py

- Уровень: студент
- Режим: по блокам
- Создан: 2026-12-05T19:53:54.794418Z
- Обновлён: 2026-12-05T19:53:54.934144Z

## Код

```python
def average(values):
    return sum(values) / len(values)
```

## Диалог

**Вы:**

Объясни этот код.

**КодГид:**

Разберу по шагам…

Строки: 1–2

## Источники

- [Python 3: встроенные функции](https://docs.python.org/3/library/functions.html)
````

---

## POST /messages/{message_id}/feedback

Оценка ответа ассистента. Возвращает `204` без тела.

```bash
curl -b cookie.txt -H 'Content-Type: application/json' \
  -d '{"rating":1,"comment":"Понятно"}' \
  http://localhost:8000/api/v1/messages/5611a250-a483-422f-b672-7428aa094f0f/feedback
```

`rating`: `1` — полезно, `-1` — нет. `comment` необязателен.

---

## POST /dialogues/{dialogue_id}/quiz

Создаёт проверочные вопросы по коду фрагмента.

```bash
curl -X POST -b cookie.txt \
  http://localhost:8000/api/v1/dialogues/c8d25c5b-e9bd-42fa-8714-51f64e4de907/quiz
```

```json
{
  "items": [
    {
      "id": "q1",
      "question": "Что делает блок «average»?",
      "options": [
        "Обрабатывает данные и возвращает результат",
        "Только выводит текст на экран",
        "Объявляет пустой список",
        "Запускает тесты"
      ],
      "answer_index": 0,
      "explanation": "Блок содержит основную логику обработки данных."
    }
  ]
}
```

`answer_index` — номер правильного варианта в `options`.

---

## GET /glossary/{term}

Короткое определение термина со ссылкой на документацию.

```bash
curl 'http://localhost:8000/api/v1/glossary/len%28%29'
```

```json
{
  "term": "len()",
  "definition": "Функция возвращает количество элементов в объекте.",
  "source": {
    "title": "Python 3: len()",
    "url": "https://docs.python.org/3/library/functions.html#len"
  }
}
```

Глоссарий пока статический. Доступны `len()`, `round()`, `dict.items()`, `list`, `return`.
