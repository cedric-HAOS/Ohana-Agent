"""WireGuard capability plugin for the Home Assistant add-on."""

from __future__ import annotations

from time import perf_counter
from typing import TYPE_CHECKING, Any

from ohana_agent.plugins.runtime.plugin import Plugin
from ohana_agent.plugins.runtime.plugin_context import PluginContext
from ohana_agent.plugins.runtime.plugin_manifest import PluginManifest
from ohana_agent.plugins.runtime.plugin_runtime import PluginState
from ohana_agent.plugins.wireguard.check import WireGuardCheck
from ohana_agent.plugins.wireguard.config import WireGuardConfig

if TYPE_CHECKING:
    from ohana_agent.observation.observer_result import ObserverResult


class WireGuardPlugin(Plugin):
    """Plugin responsible for checking the WireGuard add-on."""

    def __init__(
        self,
        *,
        check: WireGuardCheck | None = None,
        config: WireGuardConfig | None = None,
    ) -> None:
        self._state = PluginState.LOADED
        self._check = check or WireGuardCheck()
        self.config = config or WireGuardConfig()

    @property
    def name(self) -> str:
        return "wireguard"

    @property
    def state(self) -> PluginState:
        return self._state

    @property
    def manifest(self) -> PluginManifest:
        """Return the WireGuard plugin manifest."""
        return PluginManifest(
            name="wireguard",
            version="0.3.0",
            description="WireGuard add-on health plugin for Ohana-Agent.",
        )

    def register(self, context: PluginContext) -> None:
        """Register the WireGuard plugin in the Ohana-Agent context."""
        del context
        self._state = PluginState.REGISTERED

    def execute(self, **kwargs: Any) -> ObserverResult:
        """Inspect one WireGuard add-on through the common plugin API."""
        from ohana_agent.observation.observer_result import ObserverResult

        service_name = kwargs.get("service_id")
        entity_id = kwargs.get("entity_id")

        if not isinstance(service_name, str) or not service_name.strip():
            raise ValueError(
                "WireGuardPlugin.execute() requires a non-empty 'service_id' argument."
            )

        if not isinstance(entity_id, str) or not entity_id.strip():
            raise ValueError(
                "WireGuardPlugin.execute() requires a non-empty 'entity_id' argument."
            )

        started_at = perf_counter()
        result = self._check.check(
            service_name.strip(),
            self.config.home_assistant_url,
            entity_id.strip(),
            access_token=self.config.access_token,
            access_token_environment_variable=(
                self.config.access_token_environment_variable
            ),
            timeout=self.config.timeout,
            retries=self.config.retries,
            verify_tls=self.config.verify_tls,
        )
        elapsed_ms = (perf_counter() - started_at) * 1000

        return ObserverResult(
            success=result.healthy,
            latency=elapsed_ms,
            message=(
                "The WireGuard add-on is running."
                if result.healthy
                else result.error or "The WireGuard add-on is unavailable."
            ),
            check="wireguard.status",
            description="Check the WireGuard add-on state through Home Assistant.",
            metadata={
                "service_id": result.service_name,
                "base_url": result.base_url,
                "entity_id": result.entity_id,
                "state": result.state,
                "attempts": result.attempts,
                "verify_tls": self.config.verify_tls,
                "error": result.error,
            },
        )

    def reconfigure(self, config: WireGuardConfig) -> None:
        """Replace services and connection settings without recreating the plugin."""
        self.config = config
