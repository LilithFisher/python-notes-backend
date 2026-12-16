from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.config import settings
from app.limiter import limiter
from app.auth.router import router as auth_router
from app.categories.router import router as categories_router
from app.notes.router import router as notes_router

app = FastAPI(
    title="Notes Service API",
    description="Backend-приложение для управления заметками и категориями (КТ6)",
    version="1.0.0",
)

# Настройка Rate Limiting
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Настройка CORS с явными origin
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключение модулей
app.include_router(auth_router)
app.include_router(categories_router)
app.include_router(notes_router)


@app.get("/", tags=["Health"])
def root():
    return {"status": "ok", "service": "Notes App API"}
