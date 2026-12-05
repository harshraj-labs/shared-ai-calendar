from contextlib import asynccontextmanager
from datetime import datetime
from mcp.server.transport_security import TransportSecuritySettings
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
    async with mcp.session_manager.run():
        yield
    close_database()


class MCPRedirectFix:
    """Normalize /mcp to /mcp/ before Starlette routing."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http" and scope["path"] == "/mcp":
            scope = {
                **scope,
                "path": "/mcp/",
                "raw_path": b"/mcp/",
            }

        await self.app(scope, receive, send)


app = FastAPI(
    title="Shared AI Calendar API",
    version="1.0.0",
    lifespan=lifespan,
)

# Authentication middleware
app.add_middleware(MCPBearerMiddleware)

# Session middleware
app.add_middleware(
    SessionMiddleware,
    secret_key=settings.session_secret,
    https_only=True,
    same_site="none",
    session_cookie="calendar_session",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API routers
for router in (
    health.router,
    auth.router,
    events.router,
    conflicts.router,
    slots.router,
):
    app.include_router(router)


@app.get("/")
def root():
    return {
        "name": "Shared AI Calendar",
        "docs": "/docs",
        "mcp": "/mcp",
    }


# MCP server
mcp = FastMCP(
    "Shared Calendar",
    stateless_http=True,
    json_response=True,
    streamable_http_path="/",
    transport_security=TransportSecuritySettings(
        enable_dns_rebinding_protection=True,
        allowed_hosts=[
            "shared-ai-calendar-api.onrender.com",
            "shared-ai-calendar-api.onrender.com:*",
            "localhost:*",
            "127.0.0.1:*",
        ],
    ),
)


def _email() -> str:
    return get_mcp_user()


@mcp.tool()
async def list_events(start: str, end: str) -> dict:
    """List calendar events within an ISO 8601 datetime range."""
    email = _email()

    events_list = await event_service.get_events(
        email,
        datetime.fromisoformat(start),
        datetime.fromisoformat(end),
    )

    return {"events": events_list}


@mcp.tool()
async def create_event(
    summary: str,
    start: str,
    end: str,
    timezone: str = "Asia/Kolkata",
    description: str = "",
) -> dict:
    """Create an event. Returns conflicts and alternative slots if unavailable."""
    email = _email()

    return await event_service.create_event(
        email,
        {
            "summary": summary,
            "start": datetime.fromisoformat(start),
            "end": datetime.fromisoformat(end),
            "timezone": timezone,
            "description": description,
        },
    )


@mcp.tool()
async def update_event(
    event_id: str,
    summary: str | None = None,
    start: str | None = None,
    end: str | None = None,
    timezone: str = "Asia/Kolkata",
    description: str | None = None,
) -> dict:
    """Update an event by ID. Checks for scheduling conflicts before updating."""
    email = _email()
    payload = {"timezone": timezone}

    if summary is not None:
        payload["summary"] = summary

    if description is not None:
        payload["description"] = description

    if start is not None:
        payload["start"] = datetime.fromisoformat(start)

    if end is not None:
        payload["end"] = datetime.fromisoformat(end)

    return await event_service.update_event(email, event_id, payload)


@mcp.tool()
async def delete_event(event_id: str) -> dict:
    """Delete an event by its Google Calendar event ID."""
    email = _email()
    return await event_service.delete_event(email, event_id)


# Mount MCP endpoint
mcp_app = mcp.streamable_http_app()
app.mount("/mcp", mcp_app)
app.add_middleware(MCPRedirectFix)
