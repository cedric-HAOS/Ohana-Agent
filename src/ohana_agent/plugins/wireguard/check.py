"""WireGuard add-on check through Home Assistant, with retries."""

import os

from ohana_agent.plugins.home_assistant_telemetry.client import (
    HomeAssistantTelemetryClient,
)
from ohana_agent.plugins.wireguard.result import WireGuardCheckResult


class WireGuardCheck:
    """Check whether the WireGuard add-on of Home Assistant is running."""

    def __init__(self, client: HomeAssistantTelemetryClient | None = None) -> None:
        self._client = client or HomeAssistantTelemetryClient()

    def check(
        self,
        service_name: str,
        base_url: str,
        entity_id: str,
        *,
        access_token: str | None,
        access_token_environment_variable: str | None,
        timeout: float = 3.0,
        retries: int = 1,
        verify_tls: bool = False,
    ) -> WireGuardCheckResult:
        """Read the add-on "Running" entity; only ``on`` is healthy."""
        if retries < 0:
            raise ValueError("retries must be greater than or equal to zero.")

        token = access_token
        if token is None and access_token_environment_variable is not None:
            token = os.getenv(access_token_environment_variable)

        state = None
        error: str | None = "The Home Assistant access token is not configured."
        attempts = 0

        for _attempt in range(retries + 1) if token else ():
            attempts += 1
            response = self._client.query_entity(
                base_url,
                entity_id,
                access_token=token,
                timeout=timeout,
                verify_tls=verify_tls,
            )
            state = response.state
            error = response.error or (
                None
                if state == "on"
                else f"The WireGuard add-on is not running (state: {state})."
            )

            if state == "on":
                break

        return WireGuardCheckResult(
            service_name=service_name,
            base_url=base_url,
            entity_id=entity_id,
            healthy=state == "on",
            state=state,
            attempts=attempts,
            error=error,
        )
