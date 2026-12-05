# Датасет оценки

Формат: JSON Lines, один кейс на строку. Схема появится в `schema.json`, примеры в `samples.jsonl`.

Планируемые поля:

| Поле | Тип | Описание |
|---|---|---|
| `id` | string | стабильный идентификатор кейса |
| `language` | string | python, javascript, typescript, java, cpp, go |
| `difficulty` | string | basic, medium, advanced |
| `question_type` | string | what_does, why, what_if, find_bug |
| `code` | string | фрагмент кода |
| `level` | string | school, student, junior |
| `reference` | string | эталонное объяснение |
| `key_facts` | array | факты, которые обязаны присутствовать |
| `forbidden_claims` | array | типичные неверные утверждения |
| `split` | string | dev или test |
| `source` | object | URL, автор, лицензия |

Правила разметки и метрики: [../../docs/06-evaluation.md](../../docs/06-evaluation.md).
