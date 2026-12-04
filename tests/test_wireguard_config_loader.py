"""Tests for the WireGuard YAML configuration loader."""

from pathlib import Path

from ohana_agent.configuration.loaders import WireGuardConfigLoader


def test_installed_freebox_file_still_loads_without_its_keys(tmp_path: Path) -> None:
    config_path = tmp_path / "wireguard.yaml"
    config_path.write_text(
        """
enabled: true
timeout: 4.0
interval_seconds: 90
app_id: fr.ohana.agent
app_version: 1.7.1
app_token: secret
verify_tls: false
""".strip(),
        encoding="utf-8",
    )

    config = WireGuardConfigLoader().load(config_path)

    assert config.timeout == 4.0
    assert config.interval_seconds == 90
    assert config.home_assistant_url == "http://ha-01.ohana.lan:8123"
    assert "app_token" not in config.model_dump()
