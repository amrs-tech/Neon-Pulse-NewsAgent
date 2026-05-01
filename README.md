# Neon-Pulse News Agent

Cyber-neon local prototype for scouting technology news, curating one story, generating a LinkedIn draft with Gemini, and preparing a LinkedIn post with Playwright while leaving the final Post click to the user.

## Structure

- `backend/` - FastAPI, LangGraph-style orchestration, Hacker News scout, Gemini ghostwriter, Playwright courier.
- `frontend/` - Next.js 14 App Router UI with Tailwind and Framer Motion.

## Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m playwright install chromium firefox
uvicorn app.main:app --reload --port 8000
```

Local secrets and LinkedIn browser state are stored under `backend/local_data/`, which is ignored by git.

## Frontend

```powershell
cd frontend
npm install
npm run dev
```

The frontend defaults to `http://localhost:8000`. Override it with:

```powershell
$env:NEXT_PUBLIC_BACKEND_URL="http://localhost:8000"
```

## Safety Note

The Courier agent opens LinkedIn and fills the post composer, but v1 intentionally leaves the final Post click to the user.
