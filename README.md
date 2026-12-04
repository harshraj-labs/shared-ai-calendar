# Shared AI Calendar

Starter monorepo: FastAPI + Google Calendar API + MongoDB + remote MCP + Next.js.

Google Calendar is the event source of truth. MongoDB stores encrypted OAuth credentials and audit metadata. Claude is the AI client; the Python MCP server exposes tools; it does not host an AI model.

## Local setup

1. Configure Google Cloud OAuth (Web application), enable Google Calendar API, add both accounts as test users, and add `http://localhost:8000/auth/callback` as an authorized redirect URI.
2. Copy `backend/.env.example` to `backend/.env`, fill credentials, calendar ID, MongoDB URI, session secret, encryption key and MCP token map.
3. In `backend/`: `pip install -r requirements.txt` then `uvicorn app.main:app --reload --port 8000`.
4. In `frontend/`: copy `.env.example` to `.env.local`, run `npm install` then `npm run dev`.
5. Login separately as each Google account. Each account must have edit access to the shared calendar.

Generate encryption key:
`python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"`

## Deployment

Deploy the backend Dockerfile to Render and the frontend to Vercel. Set `COOKIE_SECURE=true`, exact `FRONTEND_URL`, public Google OAuth callback URL, strong secrets, MongoDB URI, shared calendar ID and `MCP_USER_TOKENS`. Add the deployed callback URL to Google OAuth redirect URIs.

The MCP endpoint is mounted at `/mcp` on the same FastAPI service. It uses Streamable HTTP and per-user bearer tokens. Configure Claude's remote MCP connector with the backend URL and the relevant user's token.

## API

`GET /health`, `GET /auth/google`, `GET /auth/me`, `POST /auth/logout`, `GET/POST /api/events`, `PATCH/DELETE /api/events/{id}`, `POST /api/conflicts/check`, `GET /api/slots/suggest`, MCP at `/mcp`.

## Honest limitations

- The included asyncio lock serializes writes only within one backend process. Multi-instance production needs a distributed lock/reservation strategy.
- Google Calendar check-then-insert is not transactional against external writers. Recheck conflicts and test simultaneous requests.
- Render Free sleeps after inactivity and can have cold starts.
- OAuth Testing-mode refresh token behavior depends on Google project configuration.
- Run tests and verify SDK transport compatibility before recording the demo. Do not claim unrun tests passed.
