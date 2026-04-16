from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    app_name: str = "Fedfina Voice AI"
    app_env: str = "development"
    secret_key: str = "change-me-32-chars-min"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    # Primary client mode (e.g. "fedfina"). Empty string allows both.
    client_id: str = ""

    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_db_name: str = "fedfina"

    elevenlabs_api_key: str = ""
    elevenlabs_agent_id_main: str = "agent_3001kpaj64k8evm9310dn4yt14qg"
    elevenlabs_agent_id_fedfina: str = "agent_3001kpaj64k8evm9310dn4yt14qg"
    elevenlabs_webhook_secret: str = ""
    elevenlabs_api_base: str = "https://api.elevenlabs.io"
    elevenlabs_phone_number_id: str = "phnum_7601knv1j693fkt9dsgw028zhtgd"

    twilio_account_sid: str = ""
    twilio_auth_token: str = ""
    twilio_phone_number: str = ""

    admin_email: str = "admin@fedfina.com"
    admin_password: str = "Admin@1234"

    allowed_origins: str = "http://localhost:5173"

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.allowed_origins.split(",")]


settings = Settings()
