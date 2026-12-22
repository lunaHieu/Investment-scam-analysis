"""Local configuration with secrets redacted; no model or provider defaults."""

import os
from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL

PROJECT_ROOT = Path(os.environ.get("ENG01_PROJECT_ROOT", Path.cwd())).resolve()


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="ENG01_", env_file=PROJECT_ROOT / ".env", env_file_encoding="utf-8-sig",
        extra="ignore", frozen=True,
    )
    host: str = "127.0.0.1"
    port: int = Field(default=8001, ge=1024, le=65535)
    db_host: str = "127.0.0.1"
    db_port: int = Field(default=55432, ge=1024, le=65535)
    db_name: str = "eng01_dev"
    db_user: str = "eng01_app"
    db_password: SecretStr | None = None
    db_connect_timeout: int = Field(default=3, ge=1, le=10)
    agent_knowledge_preview: bool = True
    agent_verification: bool = False
    core_sessions: bool = False
    core_reference_plan: bool = False
    llm_explanations: bool = False
    backend_admin_enabled: bool = False
    internal_pilot_enabled: bool = False
    batch_enabled: bool = False
    runtime_release_id: str | None = Field(None,max_length=160,pattern='^[A-Za-z0-9_.:/-]+$')
    runtime_release_digest: str | None = Field(None,pattern='^[a-f0-9]{64}$')
    build_commit: str | None=Field(None,pattern='^[a-f0-9]{40}$')
    ml_enabled: bool = False
    ml_bundle_dir: Path = PROJECT_ROOT / "artifacts" / "ml_vi_v3" / "m1_vi_v3_selected"

    def database_url(self) -> URL:
        if self.db_password is None or self.db_password.get_secret_value() == "CHANGE_ME_USE_SETUP":
            raise ValueError("Local database credentials have not been configured")
        return URL.create("postgresql+psycopg", username=self.db_user,
                          password=self.db_password.get_secret_value(), host=self.db_host,
                          port=self.db_port, database=self.db_name)


def settings_for(purpose: str) -> Settings:
    files = {"runtime": ".env", "migration": ".env.migration", "maintenance": ".env.maintenance", "review": ".env.review", "admin": ".env.db-admin"}
    if purpose not in files:
        raise ValueError("Unknown database purpose")
    return Settings(_env_file=PROJECT_ROOT / files[purpose])
