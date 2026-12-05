import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
# SQLite по умолчанию: для демо не нужны установка и запуск отдельного сервера БД.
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


settings = Settings()
