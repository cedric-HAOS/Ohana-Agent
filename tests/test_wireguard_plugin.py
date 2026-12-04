"""Tests for the WireGuard observation plugin."""

import pytest

from ohana_agent.plugins.wireguard.config import WireGuardConfig
from ohana_agent.plugins.wireguard.plugin import WireGuardPlugin
from ohana_agent.plugins.wireguard.result import WireGuardCheckResult


class FakeWireGuardCheck:
    def __init__(self) -> None:
        self.calls: list[tuple[object, ...]] = []

    def check(self, service_name, base_url, entity_id, **options):
        self.calls.append((service_name, base_url, entity_id, options["access_token"]))
        return WireGuardCheckResult(
            service_name=service_name,
            base_url=base_url,
            entity_id=entity_id,
            healthy=True,
            state="on",
        )


def test_wireguard_plugin_queries_the_configured_home_assistant() -> None:
    check = FakeWireGuardCheck()
    plugin = WireGuardPlugin(
        check=check,
        config=WireGuardConfig(home_assistant_url="http://ha:8123", access_token="s"),
    )

    result = plugin.execute(service_id="wireguard", entity_id="binary_sensor.wg")

    assert result.success is True
    assert result.check == "wireguard.status"
    assert result.metadata["state"] == "on"
    assert check.calls == [("wireguard", "http://ha:8123", "binary_sensor.wg", "s")]


def test_wireguard_plugin_requires_the_running_entity() -> None:
    with pytest.raises(ValueError, match="entity_id"):
        WireGuardPlugin().execute(service_id="wireguard")
