from contextvars import ContextVar
from app.config import settings

_current_mcp_email: ContextVar[str | None] = ContextVar("current_mcp_email", default=None)

def resolve_mcp_user(token: str) -> str | None:
    return settings.mcp_token_map.get(token)

def get_mcp_user() -> str:
    email = _current_mcp_email.get()
    if not email:
        raise PermissionError("Missing authenticated MCP user")
    return email

class MCPBearerMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or not scope.get("path", "").startswith("/mcp"):
            return await self.app(scope, receive, send)

        headers = {k.decode("latin1").lower(): v.decode("latin1") for k, v in scope.get("headers", [])}
        auth = headers.get("authorization", "")
        scheme, _, token = auth.partition(" ")
        email = resolve_mcp_user(token) if scheme.lower() == "bearer" else None
        if not email:
            body = b'{"detail":"Unauthorized MCP request"}'
            await send({"type":"http.response.start","status":401,
                        "headers":[(b"content-type",b"application/json"),(b"content-length",str(len(body)).encode())]})
            await send({"type":"http.response.body","body":body})
            return

        marker = _current_mcp_email.set(email)
        try:
            await self.app(scope, receive, send)
        finally:
            _current_mcp_email.reset(marker)
