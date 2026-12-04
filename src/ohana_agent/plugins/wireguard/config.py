"""Runtime configuration used by the WireGuard plugin."""

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class WireGuardServiceConfig:
    """One WireGuard add-on observed through its Home Assistant entity."""

    name: str
    entity_id: str
    enabled: bool = True
    node_id: str | None = None


@dataclass(frozen=True, slots=True)
class WireGuardConfig:
    """Home Assistant connection and WireGuard services to check."""

    services: list[WireGuardServiceConfig] = field(default_factory=list)
    home_assistant_url: str = "http://ha-01.ohana.lan:8123"
    access_token: str | None = None
    access_token_environment_variable: str | None = "OHANA_HOME_ASSISTANT_TOKEN"
    timeout: float = 3.0
    retries: int = 1
    verify_tls: bool = False
