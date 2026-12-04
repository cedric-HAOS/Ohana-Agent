"""WireGuard server checks (Freebox OS or Home Assistant) with retries."""

import os

from ohana_agent.plugins.home_assistant_telemetry.client import (
    HomeAssistantTelemetryClient,
)
from ohana_agent.plugins.wireguard.client import FreeboxWireGuardClient
from ohana_agent.plugins.wireguard.result import WireGuardCheckResult


class WireGuardCheck:
    """Check whether a WireGuard server is started."""

    def __init__(
        self,
        client: FreeboxWireGuardClient | None = None,
        home_assistant: HomeAssistantTelemetryClient | None = None,
    ) -> None:
        self._client = client or FreeboxWireGuardClient()
        self._home_assistant = home_assistant or HomeAssistantTelemetryClient()

    def check_home_assistant(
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
            response = self._home_assistant.query_entity(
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
            server_name=entity_id,
            healthy=state == "on",
            state=state,
            attempts=attempts,
            error=error,
        )

    def check(
        self,
        service_name: str,
        base_url: str,
        *,
        server_name: str = "wireguard",
        app_id: str,
        app_version: str,
        app_token: str | None,
        timeout: float = 3.0,
        retries: int = 1,
        verify_tls: bool = False,
    ) -> WireGuardCheckResult:
        """Query Freebox OS until the server is healthy or retries are exhausted."""
        if retries < 0:
            raise ValueError("retries must be greater than or equal to zero.")

        normalized_service_name = service_name.strip()
        normalized_base_url = base_url.strip()
        normalized_server_name = server_name.strip()

        if not normalized_service_name:
            raise ValueError("service_name must not be empty.")

        if not normalized_base_url:
            raise ValueError("base_url must not be empty.")

        if not normalized_server_name:
            raise ValueError("server_name must not be empty.")

        last_response = None
        attempts = 0

        for _attempt in range(retries + 1):
            attempts += 1
            last_response = self._client.query(
                normalized_base_url,
                app_id=app_id,
                app_version=app_version,
                app_token=app_token,
                server_name=normalized_server_name,
                timeout=timeout,
                verify_tls=verify_tls,
            )

            if last_response.success:
                break

        if last_response is None:
            raise RuntimeError("WireGuard check did not execute any request.")

        return WireGuardCheckResult(
            service_name=normalized_service_name,
            base_url=normalized_base_url,
            server_name=normalized_server_name,
            healthy=last_response.success,
            state=last_response.state,
            connection_count=last_response.connection_count,
            authenticated_connection_count=(
                last_response.authenticated_connection_count
            ),
            attempts=attempts,
            error=last_response.error,
        )
