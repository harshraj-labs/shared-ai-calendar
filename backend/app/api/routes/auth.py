from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import RedirectResponse
from googleapiclient.discovery import build
import logging
from app.config import settings
from app.services.oauth_service import create_flow, store_user_credentials

router = APIRouter(prefix="/auth", tags=["auth"])

@router.get("/google")
def google_login(request: Request):
    flow = create_flow()

    url, state = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        prompt="select_account consent",
    )

    request.session["oauth_state"] = state
    request.session["oauth_code_verifier"] = flow.code_verifier

    return RedirectResponse(url)

@router.get("/callback")
def google_callback(
    request: Request,
    code: str | None = None,
    state: str | None = None,
    error: str | None = None,
):
    if error:
        raise HTTPException(400, f"Google OAuth failed: {error}")

    expected_state = request.session.get("oauth_state")
    code_verifier = request.session.get("oauth_code_verifier")

    if not code or not state or not expected_state or state != expected_state:
        raise HTTPException(400, "Invalid OAuth state")

    if not code_verifier:
        raise HTTPException(
            400,
            "Missing OAuth PKCE verifier. Please restart Google login.",
        )

    flow = create_flow(state=state)
    flow.code_verifier = code_verifier

    try:
        flow.fetch_token(code=code)
    except Exception as exc:
        logging.exception("Google OAuth token exchange failed")
        raise HTTPException(
            400,
            "Google token exchange failed. Please restart Google login.",
        ) from exc

    creds = flow.credentials

    info = (
        build("oauth2", "v2", credentials=creds, cache_discovery=False)
        .userinfo()
        .get()
        .execute()
    )

    email = info["email"]
    store_user_credentials(email, creds)

    request.session["user_email"] = email
    request.session.pop("oauth_state", None)
    request.session.pop("oauth_code_verifier", None)

    return RedirectResponse(settings.frontend_url + "/calendar")

@router.get("/me")
def me(request: Request):
    email = request.session.get("user_email")

    if not email:
        raise HTTPException(401, "Not logged in")

    return {"email": email}

@router.post("/logout")
def logout(request: Request):
    request.session.clear()
    return {"logged_out": True}