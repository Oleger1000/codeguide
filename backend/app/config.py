import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def load_env_file(path: Path) -> None:
    """Читает .env без внешних зависимостей и не перетирает уже заданные переменные."""
    if not path.is_file():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[7:]
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
            value = value[1:-1]
        os.environ.setdefault(key, value)


load_env_file(BASE_DIR.parent / ".env")
load_env_file(BASE_DIR / ".env")

# SQLite по умолчанию: один файл, без отдельного сервера и Docker.
DEFAULT_DB = f"sqlite:///{(BASE_DIR / 'codeguide.db').as_posix()}"


class Settings:
    app_env = os.getenv("APP_ENV", "demo")
    database_url = os.getenv("DATABASE_URL", DEFAULT_DB)
    frontend_origins = [
        item.strip()
        for item in os.getenv("FRONTEND_ORIGIN", "http://localhost:5173").split(",")
        if item.strip()
    ]
    mock_delay_ms = int(os.getenv("MOCK_DELAY_MS", "35"))
    rate_limit = int(os.getenv("RATE_LIMIT_PER_MINUTE", "30"))
    max_snippet_bytes = int(os.getenv("MAX_SNIPPET_BYTES", "1048576"))
    max_snippet_lines = int(os.getenv("MAX_SNIPPET_LINES", "800"))
    db_retention_days = int(os.getenv("DB_RETENTION_DAYS", "90"))
    llm_log_retention_days = int(os.getenv("LLM_LOG_RETENTION_DAYS", "30"))


settings = Settings()
