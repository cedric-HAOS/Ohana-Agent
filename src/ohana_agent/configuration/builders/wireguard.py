"""Build WireGuard runtime configuration from infrastructure services."""

from ohana_agent.configuration.wireguard import WireGuardPluginConfig
from ohana_agent.infrastructure import Infrastructure, Service, ServiceType
from ohana_agent.plugins.wireguard.config import (
    WireGuardConfig,
    WireGuardServiceConfig,
)


class WireGuardConfigurationBuilder:
    """Build WireGuard plugin configuration from declared WireGuard services."""

    def build(
        self,
        infrastructure: Infrastructure,
        config: WireGuardPluginConfig,
    ) -> WireGuardConfig:
        """Build a WireGuardConfig from every WireGuard service."""
        services = [
            built
            for service in infrastructure.find_services(ServiceType.WIREGUARD)
            if (built := self._build_service(service)) is not None
        ]

        return WireGuardConfig(
            services=services,
            home_assistant_url=config.home_assistant_url,
            access_token=config.access_token,
            access_token_environment_variable=(
                config.access_token_environment_variable
            ),
            timeout=config.timeout,
            retries=config.retries,
            verify_tls=config.verify_tls,
        )

    @staticmethod
    def _build_service(service: Service) -> WireGuardServiceConfig | None:
        """Convert one WireGuard service; a disabled one may lack its entity."""
        enabled = service.enabled and (
            service.endpoint is None or service.endpoint.enabled
        )
        entity_id = service.metadata.get("entity_id")
        entity_id = entity_id.strip() if isinstance(entity_id, str) else ""

        if "." not in entity_id:
            if not enabled:
                return None
            raise ValueError(
                f"WireGuard service {service.name!r} needs the entity_id of the "
                "add-on 'Running' entity."
            )

        node_id = service.metadata.get("node_id")

        return WireGuardServiceConfig(
            name=service.name,
            entity_id=entity_id,
            enabled=enabled,
            node_id=node_id if isinstance(node_id, str) else None,
        )
