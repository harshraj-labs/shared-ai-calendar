from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import RedirectResponse
from googleapiclient.discovery import build
from app.config import settings
from app.services.oauth_service import create_flow, store_user_credentials

router = APIRouter(prefix="/auth", tags=["auth"])

@router.get("/google")
def google_login(request: Request):
    flow = create_flow()
    url, state = flow.authorization_url(access_type="offline", include_granted_scopes="true", prompt="consent")
    request.session["oauth_state"] = state
    return RedirectResponse(url)

@router.get("/callback")
def google_callback(request: Request, code: str | None = None, state: str | None = None, error: str | None = None):
    if error: raise HTTPException(400, f"Google OAuth failed: {error}")
    expected = request.session.get("oauth_state")
    if not code or not state or not expected or state != expected:
        raise HTTPException(400, "Invalid OAuth state")
    flow = create_flow(state=state)
    flow.fetch_token(code=code)
    creds = flow.credentials
    info = build("oauth2", "v2", credentials=creds, cache_discovery=False).userinfo().get().execute()
    email = info["email"]
    store_user_credentials(email, creds)
    request.session["user_email"] = email
    request.session.pop("oauth_state", None)
    return RedirectResponse(settings.frontend_url + "/calendar")

@router.get("/me")
def me(request: Request):
    email = request.session.get("user_email")
    if not email: raise HTTPException(401, "Not logged in")
    return {"email": email}

@router.post("/logout")
def logout(request: Request):
    request.session.clear()
    return {"logged_out": True}
