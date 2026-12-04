"""Runtime configuration used by the Freebox WireGuard plugin."""

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class WireGuardServiceConfig:
    """Configuration for one WireGuard server exposed by a Freebox."""

    name: str
    base_url: str
    server_name: str = "wireguard"
    enabled: bool = True
    node_id: str | None = None
    # Set for a WireGuard add-on observed through Home Assistant.
    entity_id: str | None = None


@dataclass(frozen=True, slots=True)
class WireGuardConfig:
    """Runtime configuration for Freebox WireGuard checks."""

    services: list[WireGuardServiceConfig] = field(default_factory=list)
    timeout: float = 3.0
    retries: int = 1
    app_id: str = "fr.ohana.agent"
    app_version: str = "1.8.1"
    app_token: str | None = None
    access_token: str | None = None
    access_token_environment_variable: str | None = "OHANA_HOME_ASSISTANT_TOKEN"
    verify_tls: bool = False
