"""WireGuard observation plugin configuration models."""

from typing import Any

from pydantic import (
    Field,
    PositiveFloat,
    PositiveInt,
    field_validator,
    model_validator,
)

from ohana_agent.configuration.base import Config

# Keys of the former Freebox OS plugin, still present in installed files.
_FREEBOX_KEYS = ("app_id", "app_version", "app_token")


class WireGuardPluginConfig(Config):
    """Home Assistant connection used to observe the WireGuard add-on."""

    enabled: bool = True
    timeout: PositiveFloat = 3.0
    retries: int = Field(default=1, ge=0)
    interval_seconds: PositiveInt = 60
    home_assistant_url: str = "http://ha-01.ohana.lan:8123"
    access_token: str | None = None
    access_token_environment_variable: str | None = "OHANA_HOME_ASSISTANT_TOKEN"
    verify_tls: bool = False

    @model_validator(mode="before")
    @classmethod
    def drop_freebox_keys(cls, data: Any) -> Any:
        if not isinstance(data, dict):
            return data

        return {key: value for key, value in data.items() if key not in _FREEBOX_KEYS}

    @field_validator("home_assistant_url")
    @classmethod
    def validate_home_assistant_url(cls, value: str) -> str:
        normalized = value.strip().rstrip("/")

        if not normalized.startswith(("http://", "https://")):
            raise ValueError("home_assistant_url must start with http:// or https://.")

        return normalized

    @field_validator("access_token", "access_token_environment_variable")
    @classmethod
    def normalize_optional_text(cls, value: str | None) -> str | None:
        if value is None:
            return None

        normalized = value.strip()
        return normalized or None
