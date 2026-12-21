from functools import lru_cache

from pydantic import AliasChoices, Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="CODEMIND_",
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        populate_by_name=True,
        extra="ignore",
    )

    project_name: str = "CODEMIND API"
    environment: str = "development"
    log_level: str = "INFO"
    database_url: SecretStr | None = Field(
        default=None,
        validation_alias=AliasChoices("DATABASE_URL", "CODEMIND_DATABASE_URL"),
    )
    secret_key: SecretStr | None = Field(
        default=None,
        validation_alias="CODEMIND_SECRET_KEY",
    )
    github_token_encryption_key: SecretStr | None = None
    github_redirect_uri: str = "http://localhost:8000/api/v1/github/callback"
    frontend_url: str = "http://localhost:3000"
    llm_provider: str = "ollama"
    ollama_base_url: str = "http://localhost:11434"
    ollama_code_model: str = "qwen3-coder"
    ollama_reasoning_model: str = "deepseek-r1"
    llm_timeout_seconds: int = Field(default=120, ge=5, le=600)
    test_runner_image: str = "codemind-test-runner:latest"
    auth_token_expiry_minutes: int = Field(default=60, ge=5, le=60 * 24)
    cors_origins: list[str] = Field(
        default_factory=lambda: [
            "http://localhost:3000",
            "http://127.0.0.1:3000",
        ]
    )

    def validate_production_secrets(self) -> None:
        if self.secret_key is None:
            if self.environment.lower() in {"production", "staging"}:
                raise ValueError(
                    "CODEMIND_SECRET_KEY must be configured for production."
                )
        elif len(self.secret_key.get_secret_value()) < 32:
            raise ValueError(
                "CODEMIND_SECRET_KEY must contain at least 32 characters."
            )
        if self.environment.lower() in {"production", "staging"} and self.database_url is None:
            raise ValueError("DATABASE_URL must be configured before startup.")

def normalize_database_url(database_url: SecretStr) -> str:
    value = database_url.get_secret_value()
    if value.startswith("postgres://"):
        return value.replace("postgres://", "postgresql+psycopg://", 1)
    if value.startswith("postgresql://"):
        return value.replace("postgresql://", "postgresql+psycopg://", 1)
    return value


@lru_cache
def get_settings() -> Settings:
    return Settings()
