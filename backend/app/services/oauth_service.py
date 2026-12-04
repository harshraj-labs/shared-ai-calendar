from datetime import datetime
from google_auth_oauthlib.flow import Flow
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request as GoogleRequest
from app.config import settings
from app.repositories.user_repository import save_credentials, get_credentials
from app.security.token_manager import encrypt_secret, decrypt_secret

def create_flow(state=None):
    if not settings.google_client_id or not settings.google_client_secret:
        raise RuntimeError("Google OAuth credentials are missing")
    config = {"web": {
        "client_id": settings.google_client_id, "client_secret": settings.google_client_secret,
        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
        "token_uri": "https://oauth2.googleapis.com/token",
        "redirect_uris": [settings.google_redirect_uri]
    }}
    flow = Flow.from_client_config(config, scopes=settings.google_scope_list, state=state, autogenerate_code_verifier = True)
    flow.redirect_uri = settings.google_redirect_uri
    return flow

def store_user_credentials(email, creds):
    data = {
        "token": creds.token, "refresh_token": creds.refresh_token,
        "token_uri": creds.token_uri, "client_id": creds.client_id,
        "client_secret": creds.client_secret, "scopes": creds.scopes,
        "expiry": creds.expiry.isoformat() if creds.expiry else None
    }
    if data["refresh_token"]:
        data["refresh_token"] = encrypt_secret(data["refresh_token"])
    if data["client_secret"]:
        data["client_secret"] = encrypt_secret(data["client_secret"])
    save_credentials(email, data)

def get_user_credentials(email):
    record = get_credentials(email)
    if not record or not record.get("credentials"):
        raise PermissionError(f"No Google Calendar authorization for {email}")
    data = record["credentials"].copy()
    if data.get("refresh_token"):
        data["refresh_token"] = decrypt_secret(data["refresh_token"])
    if data.get("client_secret"):
        data["client_secret"] = decrypt_secret(data["client_secret"])
    if data.get("expiry"):
        data["expiry"] = datetime.fromisoformat(data["expiry"])
    creds = Credentials(**data)
    if creds.expired and creds.refresh_token:
        creds.refresh(GoogleRequest())
        store_user_credentials(email, creds)
    return creds
