from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware
from mcp.server.fastmcp import FastMCP
from app.config import settings
from app.database import close_database
from app.api.routes import auth, events, conflicts, slots, health
from app.services import event_service
from app.security.mcp_auth import MCPBearerMiddleware, get_mcp_user

@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    close_database()

app = FastAPI(title="Shared AI Calendar API", version="1.0.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origin_list,
                   allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.add_middleware(MCPBearerMiddleware)
app.add_middleware(SessionMiddleware, secret_key=settings.session_secret,
                   https_only=settings.cookie_secure, same_site="lax", session_cookie="calendar_session")
for router in (health.router, auth.router, events.router, conflicts.router, slots.router):
    app.include_router(router)

@app.get("/")
def root(): return {"name": "Shared AI Calendar", "docs": "/docs", "mcp": "/mcp"}

mcp = FastMCP("Shared Calendar", stateless_http=True, json_response=True, streamable_http_path="/")

def _email() -> str:
    return get_mcp_user()

@mcp.tool()
async def list_events(start: str, end: str) -> dict:
    # MCP tool description is documented in the skill and README.
    from datetime import datetime
    email = _email()
    return {"events": await event_service.get_events(email, datetime.fromisoformat(start), datetime.fromisoformat(end))}

@mcp.tool()
async def create_event(token: str, summary: str, start: str, end: str,
                       timezone: str = "Asia/Kolkata", description: str = "") -> dict:
    # MCP tool description is documented in the skill and README.
    from datetime import datetime
    email = _email()
    return await event_service.create_event(email, {"summary": summary, "start": datetime.fromisoformat(start),
        "end": datetime.fromisoformat(end), "timezone": timezone, "description": description})

@mcp.tool()
async def update_event(event_id: str, summary: str | None = None, start: str | None = None,
                       end: str | None = None, timezone: str = "Asia/Kolkata",
                       description: str | None = None) -> dict:
    # MCP tool description is documented in the skill and README.
    from datetime import datetime
    email = _email()
    payload = {"timezone": timezone}
    if summary is not None: payload["summary"] = summary
    if description is not None: payload["description"] = description
    if start: payload["start"] = datetime.fromisoformat(start)
    if end: payload["end"] = datetime.fromisoformat(end)
    return await event_service.update_event(email, event_id, payload)

@mcp.tool()
async def delete_event(event_id: str) -> dict:
    # MCP tool description is documented in the skill and README.
    return await event_service.delete_event(_email(), event_id)

# FastMCP is configured with path '/' so the externally mounted endpoint is /mcp.
app.mount("/mcp", mcp.streamable_http_app())
