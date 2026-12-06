import asyncio
import hashlib
import json
import time
from datetime import timedelta, timezone
from uuid import uuid4

from fastapi import APIRouter, Depends, Request, Response
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from .code_utils import count_lines, detect_language, parse_blocks
from .config import settings
from .database import SessionLocal, database_status, get_db
from .errors import api_error
from .mock import build_answer, build_quiz
from .models import Dialogue, LlmRequest, Message, Snippet, utcnow
from .schemas import DialogueIn, FeedbackIn, MessageIn, SnippetIn

router = APIRouter(prefix="/api/v1")

_rate: dict[str, list[float]] = {}

GLOSSARY = {
    "dict.items()": {
        "definition": "Метод возвращает пары ключ-значение словаря.",
        "title": "Python 3: dict.items()",
        "url": "https://docs.python.org/3/library/stdtypes.html#dict.items",
    },
    "len()": {
        "definition": "Функция возвращает количество элементов в объекте.",
        "title": "Python 3: len()",
        "url": "https://docs.python.org/3/library/functions.html#len",
    },
    "round()": {
        "definition": "Функция округляет число до заданного количества знаков.",
        "title": "Python 3: round()",
        "url": "https://docs.python.org/3/library/functions.html#round",
    },
    "list": {
        "definition": "Упорядоченная коллекция элементов, которую можно менять.",
        "title": "Python 3: список",
        "url": "https://docs.python.org/3/tutorial/datastructures.html",
    },
    "return": {
        "definition": "Оператор завершает функцию и передаёт значение вызывающему коду.",
        "title": "Python 3: return",
        "url": "https://docs.python.org/3/reference/simple_stmts.html#return",
    },
}


def iso(value) -> str | None:
    if value is None:
        return None
    return value.replace(tzinfo=timezone.utc).isoformat().replace("+00:00", "Z")


def sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


def check_rate(token: str) -> None:
    # Счётчики в памяти процесса: один инстанс API, поэтому Redis не нужен.
    now = time.monotonic()
    bucket = [stamp for stamp in _rate.get(token, []) if now - stamp < 60]
    if len(bucket) >= settings.rate_limit:
        api_error(429, "RATE_LIMITED", "Слишком много запросов. Попробуйте через минуту.")
    bucket.append(now)
    _rate[token] = bucket


def message_out(message: Message) -> dict:
    return {
        "id": message.id,
        "role": message.role,
        "content": message.content,
        "line_refs": message.line_refs or [],
        "sources": message.sources or [],
        "rating": message.rating,
        "created_at": iso(message.created_at),
    }


LEVEL_LABELS = {"school": "школьник", "student": "студент", "beginner": "начинающий"}
MODE_LABELS = {"lines": "по строкам", "blocks": "по блокам", "analogy": "через аналогию"}


def code_fence(text: str) -> str:
    # Длина ``` подбирается так, чтобы ограждение не совпало с обратными кавычками в коде.
    longest = 2
    run = 0
    for char in text:
        run = run + 1 if char == "`" else 0
        longest = max(longest, run)
    return "`" * (longest + 1)


def render_markdown(dialogue: Dialogue, snippet: Snippet | None, messages: list[Message]) -> str:
    parts = [f"# {dialogue.title}", ""]
    parts.append(f"- Уровень: {LEVEL_LABELS.get(dialogue.level, dialogue.level)}")
    parts.append(f"- Режим: {MODE_LABELS.get(dialogue.mode, dialogue.mode)}")
    parts.append(f"- Создан: {iso(dialogue.created_at)}")
    parts.append(f"- Обновлён: {iso(dialogue.updated_at)}")
    parts.append("")

    if snippet is not None:
        fence = code_fence(snippet.content)
        parts.append("## Код")
        parts.append("")
        parts.append(f"{fence}{snippet.language}")
        parts.append(snippet.content.rstrip("\n"))
        parts.append(fence)
        parts.append("")

    parts.append("## Диалог")
    parts.append("")
    for message in messages:
        parts.append(f"**{'Вы' if message.role == 'user' else 'КодГид'}:**")
        parts.append("")
        parts.append(message.content.strip())
        if message.line_refs:
            refs = ", ".join(
                str(ref["start"]) if ref["start"] == ref["end"] else f"{ref['start']}–{ref['end']}"
                for ref in message.line_refs
            )
            parts.append("")
            parts.append(f"Строки: {refs}")
        if message.rating is not None:
            parts.append("")
            parts.append("Оценка: полезно" if message.rating > 0 else "Оценка: бесполезно")
        parts.append("")

    quiz = dialogue.quiz or []
    if quiz:
        parts.append("## Проверочные вопросы")
        parts.append("")
        for index, item in enumerate(quiz, start=1):
            parts.append(f"{index}. {item['question']}")
            for option_index, option in enumerate(item["options"]):
                mark = "x" if option_index == item["answer_index"] else " "
                parts.append(f"   - [{mark}] {option}")
            if item.get("explanation"):
                parts.append(f"   - Пояснение: {item['explanation']}")
            parts.append("")

    sources = []
    seen_urls = set()
    for message in messages:
        for source in message.sources or []:
            url = source.get("url")
            if url and url not in seen_urls:
                seen_urls.add(url)
                sources.append(source)
    if sources:
        parts.append("## Источники")
        parts.append("")
        for source in sources:
            parts.append(f"- [{source.get('title', source['url'])}]({source['url']})")
        parts.append("")

    return "\n".join(parts).rstrip() + "\n"


def own_dialogue(db: Session, dialogue_id: str, token: str) -> Dialogue:
    dialogue = db.get(Dialogue, dialogue_id)
    if dialogue is None or dialogue.client_token != token:
        api_error(404, "DIALOGUE_NOT_FOUND", "Диалог не найден.")
    return dialogue


@router.get("/health")
def health() -> dict:
    db_status = database_status()
    return {
        "status": "ok" if db_status == "up" else "degraded",
        "version": "0.1.0",
        "database": {"engine": "sqlite", "status": db_status},
        "providers": [{"name": "mock", "status": "up"}],
    }


@router.post("/snippets", status_code=201)
def create_snippet(payload: SnippetIn, db: Session = Depends(get_db)) -> dict:
    if not payload.content.strip():
        api_error(422, "INVALID_INPUT", "Код не может быть пустым.")
    if len(payload.content.encode("utf-8")) > settings.max_snippet_bytes:
        api_error(422, "CODE_TOO_LARGE", "Код больше 1 МБ.")
    if count_lines(payload.content) > settings.max_snippet_lines:
        api_error(422, "CODE_TOO_LARGE", "Код больше 800 строк. Выберите фрагмент.")

    language = detect_language(payload.content, payload.filename, payload.language)
    if payload.language != "auto" and language == "unknown":
        api_error(422, "UNSUPPORTED_LANGUAGE", "Этот язык пока не поддерживается.")

    snippet = Snippet(
        id=str(uuid4()),
        language=language,
        content=payload.content,
        content_hash=hashlib.sha256(payload.content.encode("utf-8")).hexdigest(),
        filename=payload.filename,
        expires_at=utcnow() + timedelta(days=90),
    )
    db.add(snippet)
    db.commit()

    return {
        "id": snippet.id,
        "language": snippet.language,
        "blocks": parse_blocks(snippet.content, snippet.language),
    }


@router.post("/dialogues", status_code=201)
def create_dialogue(
    payload: DialogueIn,
    request: Request,
    db: Session = Depends(get_db),
) -> dict:
    snippet = db.get(Snippet, payload.snippet_id)
    if snippet is None:
        api_error(404, "SNIPPET_NOT_FOUND", "Фрагмент не найден.")

    title = f"Разбор {snippet.filename}" if snippet.filename else "Разбор кода"
    dialogue = Dialogue(
        id=str(uuid4()),
        client_token=request.state.client_token,
        snippet_id=snippet.id,
        level=payload.level,
        mode=payload.mode,
        title=title,
    )
    db.add(dialogue)
    db.commit()

    return {
        "id": dialogue.id,
        "title": dialogue.title,
        "status": dialogue.status,
        "created_at": iso(dialogue.created_at),
    }


@router.post("/dialogues/{dialogue_id}/messages")
async def create_message(dialogue_id: str, payload: MessageIn, request: Request):
    token = request.state.client_token
    check_rate(token)

    content = payload.content.strip()
    if not content:
        api_error(422, "INVALID_INPUT", "Сообщение не может быть пустым.")
    if len(content) > 4000:
        api_error(422, "MESSAGE_TOO_LONG", "Сообщение длиннее 4000 символов.")

    with SessionLocal() as db:
        dialogue = own_dialogue(db, dialogue_id, token)
        if db.get(Snippet, dialogue.snippet_id) is None:
            api_error(404, "SNIPPET_NOT_FOUND", "Фрагмент не найден.")

        has_history = (
            db.query(Message)
            .filter(Message.dialogue_id == dialogue_id, Message.role == "assistant")
            .count()
            > 0
        )
        db.add(
            Message(
                id=str(uuid4()),
                dialogue_id=dialogue_id,
                role="user",
                content=content,
                line_refs=[],
                sources=[],
            )
        )
        dialogue.updated_at = utcnow()
        db.commit()

    assistant_id = str(uuid4())
    stream = stream_mock(dialogue_id, assistant_id, content, has_history, request.state.request_id)
    return StreamingResponse(
        stream,
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


async def stream_mock(
    dialogue_id: str,
    assistant_id: str,
    question: str,
    has_history: bool,
    request_id: str,
):
    started = time.perf_counter()
    try:
        with SessionLocal() as db:
            dialogue = db.get(Dialogue, dialogue_id)
            snippet = db.get(Snippet, dialogue.snippet_id)
            text, refs, sources = build_answer(snippet, dialogue, question, has_history)
            tokens_in = max(1, (len(snippet.content) + len(question)) // 4)

        yield sse(
            "meta",
            {
                "message_id": assistant_id,
                "provider": "mock",
                "model": "mock-v1",
                "prompt_version": "1",
            },
        )

        for index in range(0, len(text), 40):
            # Небольшие куски с паузой имитируют поток настоящей модели.
            yield sse("delta", {"text": text[index : index + 40]})
            await asyncio.sleep(settings.mock_delay_ms / 1000)

        latency_ms = int((time.perf_counter() - started) * 1000)
        tokens_out = max(1, len(text) // 4)

        with SessionLocal() as db:
            db.add(
                Message(
                    id=assistant_id,
                    dialogue_id=dialogue_id,
                    role="assistant",
                    content=text,
                    line_refs=refs,
                    sources=sources,
                    provider="mock",
                    model="mock-v1",
                    tokens_in=tokens_in,
                    tokens_out=tokens_out,
                    latency_ms=latency_ms,
                )
            )
            dialogue = db.get(Dialogue, dialogue_id)
            dialogue.updated_at = utcnow()
            db.add(
                LlmRequest(
                    id=str(uuid4()),
                    request_id=request_id,
                    provider="mock",
                    model="mock-v1",
                    status="ok",
                    tokens_in=tokens_in,
                    tokens_out=tokens_out,
                    latency_ms=latency_ms,
                )
            )
            db.commit()

        if refs:
            yield sse("line_refs", {"ranges": refs})
        if sources:
            yield sse("sources", sources[0])
        yield sse(
            "done",
            {"tokens_in": tokens_in, "tokens_out": tokens_out, "latency_ms": latency_ms},
        )
    except Exception:
        yield sse(
            "error",
            {
                "code": "MOCK_ERROR",
                "message": "Не удалось построить ответ. Попробуйте ещё раз.",
                "retryable": True,
            },
        )


@router.get("/dialogues")
def list_dialogues(request: Request, db: Session = Depends(get_db)) -> dict:
    rows = (
        db.query(Dialogue)
        .filter(Dialogue.client_token == request.state.client_token)
        .order_by(Dialogue.updated_at.desc())
        .limit(50)
        .all()
    )
    return {
        "items": [
            {
                "id": row.id,
                "title": row.title,
                "status": row.status,
                "updated_at": iso(row.updated_at),
            }
            for row in rows
        ],
        "next_cursor": None,
    }


@router.get("/dialogues/{dialogue_id}")
def get_dialogue(dialogue_id: str, request: Request, db: Session = Depends(get_db)) -> dict:
    dialogue = own_dialogue(db, dialogue_id, request.state.client_token)
    messages = (
        db.query(Message)
        .filter(Message.dialogue_id == dialogue_id)
        .order_by(Message.created_at, Message.id)
        .all()
    )
    return {
        "id": dialogue.id,
        "snippet_id": dialogue.snippet_id,
        "title": dialogue.title,
        "level": dialogue.level,
        "mode": dialogue.mode,
        "status": dialogue.status,
        "messages": [message_out(message) for message in messages],
        "quiz": dialogue.quiz or [],
        "created_at": iso(dialogue.created_at),
        "updated_at": iso(dialogue.updated_at),
    }


@router.get("/dialogues/{dialogue_id}/export")
def export_dialogue(dialogue_id: str, request: Request, db: Session = Depends(get_db)) -> Response:
    dialogue = own_dialogue(db, dialogue_id, request.state.client_token)
    snippet = db.get(Snippet, dialogue.snippet_id)
    messages = (
        db.query(Message)
        .filter(Message.dialogue_id == dialogue_id)
        .order_by(Message.created_at, Message.id)
        .all()
    )
    filename = f"codeguide-{dialogue_id[:8]}.md"
    return Response(
        content=render_markdown(dialogue, snippet, messages),
        media_type="text/markdown",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "X-Filename": filename,
        },
    )


@router.post("/messages/{message_id}/feedback", status_code=204)
def set_feedback(
    message_id: str,
    payload: FeedbackIn,
    request: Request,
    db: Session = Depends(get_db),
):
    message = (
        db.query(Message)
        .join(Dialogue, Message.dialogue_id == Dialogue.id)
        .filter(Message.id == message_id, Dialogue.client_token == request.state.client_token)
        .first()
    )
    if message is None:
        api_error(404, "MESSAGE_NOT_FOUND", "Сообщение не найдено.")
    message.rating = payload.rating
    message.rating_comment = payload.comment
    db.commit()
    return Response(status_code=204)


@router.post("/dialogues/{dialogue_id}/quiz", status_code=201)
def create_quiz(dialogue_id: str, request: Request, db: Session = Depends(get_db)) -> dict:
    dialogue = own_dialogue(db, dialogue_id, request.state.client_token)
    snippet = db.get(Snippet, dialogue.snippet_id)
    if snippet is None:
        api_error(404, "SNIPPET_NOT_FOUND", "Фрагмент не найден.")

    items = build_quiz(snippet)
    dialogue.quiz = items
    dialogue.updated_at = utcnow()
    db.commit()
    return {"items": items}


@router.get("/glossary/{term}")
def glossary(term: str) -> dict:
    entry = GLOSSARY.get(term) or GLOSSARY.get(term.lower())
    if entry is None:
        api_error(404, "TERM_NOT_FOUND", "Термин не найден.")
    return {
        "term": term,
        "definition": entry["definition"],
        "source": {"title": entry["title"], "url": entry["url"]},
    }
