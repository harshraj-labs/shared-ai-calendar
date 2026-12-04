import json
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_env: str = "development"
    frontend_url: str = "http://localhost:3000"
    cors_origins: str = "http://localhost:3000"
    session_secret: str = "development-only-change-me"
    cookie_secure: bool = False
    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_database: str = "shared_calendar"
    google_client_id: str = ""
    google_client_secret: str = ""
    google_redirect_uri: str = "http://localhost:8000/auth/callback"
    google_calendar_id: str = "primary"
    google_scopes: str = "openid https://www.googleapis.com/auth/userinfo.email https://www.googleapis.com/auth/userinfo.profile https://www.googleapis.com/auth/calendar.events https://www.googleapis.com/auth/calendar.readonly"
    token_encryption_key: str = ""
    mcp_user_tokens: str = "{}"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def cors_origin_list(self):
        return [v.strip() for v in self.cors_origins.split(",") if v.strip()]

    @property
    def google_scope_list(self):
        return self.google_scopes.split()

    @property
    def mcp_token_map(self):
        try:
            data = json.loads(self.mcp_user_tokens or "{}")
            return data if isinstance(data, dict) else {}
        except json.JSONDecodeError:
            return {}

@lru_cache
def get_settings():
    return Settings()

settings = get_settings()
