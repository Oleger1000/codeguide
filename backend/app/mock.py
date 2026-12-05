from .code_utils import count_lines, parse_blocks

LEVEL_INTRO = {
    "school": "Объясню простыми словами, без сложных терминов.",
    "student": "Разберу по шагам, как это работает.",
    "beginner": "Покажу, что происходит в коде и на что обратить внимание.",
}

SOURCES = {
    "python": {
        "title": "Python 3: встроенные функции",
        "url": "https://docs.python.org/3/library/functions.html",
        "chunk_id": "python-builtins",
    },
    "javascript": {
        "title": "MDN: JavaScript",
        "url": "https://developer.mozilla.org/ru/docs/Web/JavaScript",
        "chunk_id": "mdn-javascript",
    },
    "typescript": {
        "title": "TypeScript: документация",
        "url": "https://www.typescriptlang.org/docs/",
        "chunk_id": "ts-docs",
    },
    "java": {
        "title": "Java SE API",
        "url": "https://docs.oracle.com/en/java/javase/21/docs/api/",
        "chunk_id": "java-api",
    },
    "cpp": {
        "title": "cppreference",
        "url": "https://en.cppreference.com/w/",
        "chunk_id": "cppreference",
    },
    "go": {
        "title": "The Go Programming Language",
        "url": "https://go.dev/doc/",
        "chunk_id": "go-docs",
    },
}


def _main_block(snippet) -> dict | None:
    blocks = parse_blocks(snippet.content, snippet.language)
    return blocks[0] if blocks else None


def build_answer(snippet, dialogue, question: str, has_history: bool) -> tuple[str, list[dict], list[dict]]:
    block = _main_block(snippet)
    name = block["name"] if block else "этот фрагмент"
    start = block["start_line"] if block else 1
    end = block["end_line"] if block else min(count_lines(snippet.content), 3)
    intro = LEVEL_INTRO.get(dialogue.level, LEVEL_INTRO["student"])

    if has_history:
        text = (
            f"Ты спросил: «{question.strip()[:160]}». "
            f"В этом фрагменте важно смотреть на {name} и данные, которые он получает. "
            "Если менять условие или аргументы, проверь пустой ввод и граничные значения. "
            "Могу разобрать конкретную строку подробнее."
        )
    elif dialogue.mode == "analogy":
        text = (
            f"{intro} Это как рецепт: входные данные это ингредиенты, строки кода это шаги, "
            f"а результат это готовое блюдо. Здесь главный шаг начинается в строке {start}: "
            f"блок {name}. Если убрать один шаг, результат изменится или сломается."
        )
    elif dialogue.mode == "lines":
        text = (
            f"{intro} Начинаем со строки {start}. Здесь объявляется {name}, дальше идут действия "
            f"над данными до строки {end}. Внутри проверяются условия и считается результат. "
            "Смотри на переменные: от их значений зависит, какая ветка выполнится."
        )
    else:
        text = (
            f"{intro} В коде выделен блок {name}, строки {start}–{end}. "
            "Сначала подготовлены входные данные, затем выполняется основная логика, "
            "а в конце возвращается результат. Если данных нет, срабатывает отдельная ветка. "
            "Проверь себя: что вернёт функция, если передать пустой список?"
        )

    sources = [SOURCES[snippet.language]] if snippet.language in SOURCES else []
    if block:
        refs = [{"start": block["start_line"], "end": block["end_line"]}]
    else:
        last_line = max(1, min(count_lines(snippet.content), 3))
        refs = [{"start": 1, "end": last_line}]
    return text, refs, sources


def build_quiz(snippet) -> list[dict]:
    blocks = parse_blocks(snippet.content, snippet.language)
    name = blocks[0]["name"] if blocks else "фрагмент"
    block_count = len(blocks)

    return [
        {
            "id": "q1",
            "question": f"Что делает блок «{name}»?",
            "options": [
                "Обрабатывает данные и возвращает результат",
                "Только выводит текст на экран",
                "Объявляет пустой список",
                "Запускает тесты",
            ],
            "answer_index": 0,
            "explanation": "Блок содержит основную логику обработки данных.",
        },
        {
            "id": "q2",
            "question": "Сколько смысловых блоков выделено в разборе?",
            "options": [str(block_count), str(block_count + 1), "Ни одного", "Не определяется"],
            "answer_index": 0,
            "explanation": f"Парсер нашёл {block_count} блок(ов).",
        },
        {
            "id": "q3",
            "question": "Что стоит проверить при изменении кода?",
            "options": [
                "Входные данные и граничные случаи",
                "Только цвет подсветки",
                "Ничего, код всегда работает",
                "Только название файла",
            ],
            "answer_index": 0,
            "explanation": "Граничные случаи чаще всего ломают логику.",
        },
    ]
