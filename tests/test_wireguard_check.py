"""Tests for the WireGuard add-on check."""

from ohana_agent.plugins.home_assistant_telemetry.client import HomeAssistantEntityState
from ohana_agent.plugins.wireguard.check import WireGuardCheck

ARGUMENTS = ("wireguard", "http://ha:8123", "binary_sensor.wireguard_running")


class Client:
    def __init__(self, *states: str) -> None:
        self.states = list(states)

    def query_entity(self, base_url, entity_id, **kwargs):
        return HomeAssistantEntityState(entity_id, self.states.pop(0), None)


def check(client: Client, *, token: str | None = "t", retries: int = 0):
    return WireGuardCheck(client=client).check(
        *ARGUMENTS,
        access_token=token,
        access_token_environment_variable=None,
        retries=retries,
    )


def test_addon_is_healthy_only_when_running() -> None:
    assert check(Client("on")).healthy
    stopped = check(Client("off"))
    assert not stopped.healthy and "not running" in stopped.error


def test_transient_failure_is_retried() -> None:
    result = check(Client("unavailable", "on"), retries=1)
    assert result.healthy and result.attempts == 2


def test_missing_token_is_reported_without_any_request() -> None:
    result = check(Client(), token=None)
    assert not result.healthy and result.attempts == 0
    assert "token" in result.error
