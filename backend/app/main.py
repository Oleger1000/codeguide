from contextlib import asynccontextmanager
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from .config import settings
from .database import cleanup_expired, init_db
from .routes import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    cleanup_expired()
    yield


app = FastAPI(title="КодГид API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.frontend_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def context_middleware(request: Request, call_next):
    # Анонимный токен в cookie разделяет диалоги без регистрации и авторизации.
    request.state.request_id = request.headers.get("X-Request-ID", uuid4().hex)
    token = request.cookies.get("client_token")
    is_new = token is None
    if is_new:
        token = uuid4().hex
    request.state.client_token = token

    response = await call_next(request)
    if is_new:
        response.set_cookie(
            "client_token",
            token,
            max_age=90 * 24 * 3600,
            httponly=True,
            samesite="lax",
        )
    return response


@app.exception_handler(StarletteHTTPException)
async def http_error(request: Request, exc: StarletteHTTPException):
    detail = exc.detail if isinstance(exc.detail, dict) else {}
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "code": detail.get("code", "HTTP_ERROR"),
            "message": detail.get("message", str(exc.detail)),
            "request_id": request.state.request_id,
        },
    )


@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError):
    first = exc.errors()[0] if exc.errors() else {}
    field = ".".join(str(part) for part in first.get("loc", [])[1:])
    message = f"Проверьте поле {field}." if field else "Проверьте параметры запроса."
    return JSONResponse(
        status_code=422,
        content={
            "code": "VALIDATION_ERROR",
            "message": message,
            "request_id": request.state.request_id,
        },
    )


app.include_router(router)


@app.get("/")
def root() -> dict:
    return {"name": "КодГид API", "docs": "/docs", "version": "0.1.0"}
