# OnboardAI Backend

FastAPI backend for OnboardAI.

## Stack

- FastAPI
- SQLAlchemy
- Pydantic
- SQLite (`onboardai.db`)

## Setup

```bash
cd backend
python -m venv .venv
```

Activate virtual environment:

- Windows: `.venv\Scripts\activate`
- macOS/Linux: `source .venv/bin/activate`

Install dependencies:

```bash
pip install -r requirements.txt
```

## Environment variables

Create `backend/.env`:

```env
OPENAI_API_KEY=sk-your-key-here
# Optional:
# DATABASE_URL=sqlite:///./onboardai.db
```

If `OPENAI_API_KEY` is missing, chat still returns fallback responses.

## Run

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

URLs:

- API: `http://127.0.0.1:8000`
- Docs: `http://127.0.0.1:8000/docs`
- Health: `http://127.0.0.1:8000/health`

## API endpoints

- `POST /api/signup`
- `POST /api/signin`
- `GET /api/users/{id}`
- `PUT /api/users/{id}`
- `GET /api/users/{id}/chat`
- `POST /api/users/{id}/chat`
- `GET /api/users/{id}/recommendations`
- `GET /api/articles`
- `GET /api/articles/{id}`
- `POST /api/seed-articles`

## Notes

- Passwords are hashed with bcrypt.
- Recommendations are rule-based tag matching.
- Authentication/session handling is simplified for demo use.
