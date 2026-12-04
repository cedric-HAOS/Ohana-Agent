"""Tests for WireGuard runtime configuration construction."""

import pytest

from ohana_agent.configuration.builders import WireGuardConfigurationBuilder
from ohana_agent.configuration.wireguard import WireGuardPluginConfig
from ohana_agent.infrastructure import Infrastructure, Node, Service, ServiceType


def build(**service):
    infrastructure = Infrastructure(
        name="Ohana",
        nodes=[
            Node(
                name="ha-01",
                services=[
                    Service(name="wireguard", type=ServiceType.WIREGUARD, **service)
                ],
            )
        ],
    )
    return WireGuardConfigurationBuilder().build(
        infrastructure,
        WireGuardPluginConfig(home_assistant_url="http://ha:8123/", access_token="s"),
    )


def test_builder_reads_the_entity_and_the_home_assistant_connection() -> None:
    config = build(metadata={"entity_id": "binary_sensor.wg"})

    assert config.services[0].entity_id == "binary_sensor.wg"
    assert config.home_assistant_url == "http://ha:8123"
    assert config.access_token == "s"


def test_enabled_service_needs_its_entity() -> None:
    with pytest.raises(ValueError, match="entity_id"):
        build()


def test_disabled_service_without_entity_is_ignored() -> None:
    assert build(enabled=False).services == []
