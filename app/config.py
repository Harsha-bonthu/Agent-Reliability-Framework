from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "giga-agent-reliability"
    environment: str = "local"
    model_temperature: float = Field(default=0.2, ge=0.0, le=1.0)
    guard_threshold: float = Field(default=0.35, ge=0.0, le=1.0)
    max_tokens: int = Field(default=256, gt=0)
    llm_provider: str = Field(default="mock")  # mock | openai
    openai_api_key: str | None = None
    openai_model: str = Field(default="gpt-4o-mini")

    model_config = {
        "env_file": ".env",
        "extra": "ignore",
        "protected_namespaces": ("settings_",),
    }


def get_settings() -> Settings:
    return Settings()
