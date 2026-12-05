
import logging
from contextvars import ContextVar

from app.config import settings

logger = logging.getLogger(__name__)

_current_mcp_email: ContextVar[str | None] = ContextVar(
    "current_mcp_email", default=None
)

def resolve_mcp_user(token: str) -> str | None:
    return settings.mcp_token_map.get(token.strip())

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

        headers = {
            key.decode("latin1").lower(): value.decode("latin1")
            for key, value in scope.get("headers", [])
        }

        auth = headers.get("authorization", "").strip()
        scheme, _, token = auth.partition(" ")
        token = token.strip()

        email = resolve_mcp_user(token) if scheme.lower() == "bearer" else None

        logger.info(
            "MCP auth: path=%s, header_present=%s, scheme=%s, token_length=%s, resolved=%s",
            scope.get("path"),
            bool(auth),
            scheme,
            len(token),
            bool(email),
        )

        if not email:
            body = b'{"detail":"Unauthorized MCP request"}'
            await send({
                "type": "http.response.start",
                "status": 401,
                "headers": [
                    (b"content-type", b"application/json"),
                    (b"content-length", str(len(body)).encode()),
                ],
            })
            await send({"type": "http.response.body", "body": body})
            return

        marker = _current_mcp_email.set(email)
        try:
            await self.app(scope, receive, send)
        finally:
            _current_mcp_email.reset(marker)