import os
from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import SessionLocal, engine, ensure_sqlite_users_password_column
from .models import Base
from .routes import articles, chat, recommendations, seed_articles, users
from .seed_data import seed_articles_if_empty, sync_article_bodies_from_seeds

_backend_dir = Path(__file__).resolve().parent.parent  # .../backend
_repo_root = _backend_dir.parent  # .../OnboardAI
# The app does NOT read README.md — only these env files (first wins for each unset var):
load_dotenv(_backend_dir / ".env")
load_dotenv(_repo_root / ".env")
load_dotenv(Path.cwd() / ".env")


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    ensure_sqlite_users_password_column(engine)
    db = SessionLocal()
    try:
        seed_articles_if_empty(db)
        sync_article_bodies_from_seeds(db)
    finally:
        db.close()
    if not os.getenv("OPENAI_API_KEY", "").strip():
        print("[OnboardAI] OPENAI_API_KEY is not set — chat assistant will use deterministic fallback replies.")
    yield


app = FastAPI(title="OnboardAI API", lifespan=lifespan)

# Any localhost / 127.0.0.1 port (Vite may use 5174+ if 5173 is taken).
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1)(:\d+)?",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(users.router, prefix="/api")
app.include_router(chat.router, prefix="/api")
app.include_router(recommendations.router, prefix="/api")
app.include_router(seed_articles.router, prefix="/api")
app.include_router(articles.router, prefix="/api")


@app.get("/health")
def health():
    return {
        "status": "ok",
        "openai_configured": bool(os.getenv("OPENAI_API_KEY", "").strip()),
    }
