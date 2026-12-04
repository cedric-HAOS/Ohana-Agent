"""Result exposed by the WireGuard check."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class WireGuardCheckResult:
    """Result of one WireGuard add-on inspection."""

    service_name: str
    base_url: str
    entity_id: str
    healthy: bool
    state: str | None = None
    attempts: int = 1
    error: str | None = None
