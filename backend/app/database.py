from collections.abc import Generator
from datetime import timedelta
from pathlib import Path

from sqlalchemy import create_engine, event, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from .config import settings

is_sqlite = settings.database_url.startswith("sqlite")


def sqlite_path(url: str) -> Path | None:
    parsed = make_url(url)
    if parsed.get_backend_name() != "sqlite":
        return None
    if not parsed.database or parsed.database == ":memory:":
        return None
    return Path(parsed.database).expanduser()


def ensure_database_dir() -> None:
    path = sqlite_path(settings.database_url)
    if path is not None:
        path.resolve().parent.mkdir(parents=True, exist_ok=True)


ensure_database_dir()

engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False, "timeout": 30} if is_sqlite else {},
    pool_pre_ping=True,
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


@event.listens_for(engine, "connect")
def configure_sqlite(dbapi_connection, _connection_record) -> None:
    if not is_sqlite:
        return
    cursor = dbapi_connection.cursor()
    try:
        # WAL позволяет читать историю во время записи ответа, foreign_keys
        # включает каскадное удаление, busy_timeout переживает короткие блокировки.
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.execute("PRAGMA synchronous=NORMAL")
        cursor.execute("PRAGMA busy_timeout=5000")
        cursor.execute("PRAGMA temp_store=MEMORY")
    finally:
        cursor.close()


class Base(DeclarativeBase):
    pass


INDEXES = (
    "CREATE INDEX IF NOT EXISTS ix_messages_dialogue_created ON messages (dialogue_id, created_at)",
    "CREATE INDEX IF NOT EXISTS ix_dialogues_client_updated ON dialogues (client_token, updated_at)",
    "CREATE INDEX IF NOT EXISTS ix_snippets_expires_at ON snippets (expires_at)",
    "CREATE INDEX IF NOT EXISTS ix_llm_requests_created ON llm_requests (created_at)",
)


def init_db() -> None:
    from . import models  # noqa: F401  # регистрирует таблицы в Base.metadata

    Base.metadata.create_all(bind=engine)
    # create_all не трогает индексы уже существующей базы, поэтому добавляем их явно.
    with engine.begin() as connection:
        for statement in INDEXES:
            connection.execute(text(statement))


def cleanup_expired() -> None:
    from .models import Dialogue, LlmRequest, Snippet, utcnow

    now = utcnow()
    with SessionLocal() as db:
        expired = (
            db.query(Snippet)
            .filter(Snippet.expires_at.is_not(None), Snippet.expires_at < now)
            .all()
        )
        for snippet in expired:
            db.delete(snippet)
        db.query(Dialogue).filter(
            Dialogue.updated_at < now - timedelta(days=settings.db_retention_days)
        ).delete(synchronize_session=False)
        db.query(LlmRequest).filter(
            LlmRequest.created_at < now - timedelta(days=settings.llm_log_retention_days)
        ).delete(synchronize_session=False)
        db.commit()


def database_status() -> str:
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return "up"
    except Exception:
        return "down"


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
