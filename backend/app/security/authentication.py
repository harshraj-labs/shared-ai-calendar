from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from app.config import settings

bearer = HTTPBearer(auto_error=False)

async def current_user(request: Request, credentials: HTTPAuthorizationCredentials | None = Depends(bearer)):
    if credentials:
        email = settings.mcp_token_map.get(credentials.credentials)
        if not email:
            raise HTTPException(status_code=401, detail="Invalid API token")
        return {"email": email, "auth_method": "mcp"}
    email = request.session.get("user_email")
    if not email:
        raise HTTPException(status_code=401, detail="Authentication required")
    return {"email": email, "auth_method": "session"}
