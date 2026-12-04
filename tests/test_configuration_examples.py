"""Tests for the example configuration files."""

import re
from pathlib import Path

from ohana_agent.configuration.administration import WakeOnLanConfig
from ohana_agent.configuration.builders import (
    InfrastructureBuilder,
    TeleinformationConfigurationBuilder,
)
from ohana_agent.configuration.loader import ConfigurationLoader
from ohana_agent.configuration.loaders.dhcp import DHCPConfigLoader
from ohana_agent.configuration.loaders.dns import DNSConfigLoader
from ohana_agent.configuration.loaders.home_assistant_telemetry import (
    HomeAssistantTelemetryConfigLoader,
)
from ohana_agent.configuration.loaders.infrastructure_loader import InfrastructureLoader
from ohana_agent.configuration.loaders.mqtt import MQTTConfigLoader
from ohana_agent.configuration.loaders.network import NetworkConfigLoader
from ohana_agent.configuration.loaders.ntp import NTPConfigLoader
from ohana_agent.configuration.loaders.teleinformation import (
    TeleinformationConfigLoader,
)
from ohana_agent.configuration.loaders.wireguard import (
    WireGuardConfigLoader,
)
from ohana_agent.configuration.loaders.zwave import ZWaveConfigLoader


def test_shikamaru_example_configuration_is_valid() -> None:
    """Load the complete example application configuration."""
    configuration = ConfigurationLoader.load(
        "config/shikamaru.example.yaml",
    )

    assert configuration.version == 1
    assert configuration.agent.name == "Shikamaru"
    assert configuration.mqtt.host == "localhost"
    assert configuration.vision.enabled is True
    assert configuration.vision.outbox_path == Path(
        "/var/lib/ohana-agent/vision-outbox.db"
    )
    assert configuration.vision.outbox_retry_seconds == 10.0
    assert configuration.vision.outbox_max_entries == 50_000
    assert configuration.administration.jobs.enabled is False
    assert configuration.administration.jobs.database_path == Path(
        "/var/lib/ohana-agent/distributed-jobs.db"
    )
    assert configuration.administration.jobs.worker_token_file == Path(
        "/etc/ohana-agent/katsuyu.token"
    )
    assert configuration.administration.jobs.retention_days == 30
    assert configuration.administration.jobs.max_active_jobs == 1000
    assert configuration.administration.jobs.worker_tls.enabled is False
    assert configuration.administration.jobs.worker_tls.port == 8766
    assert configuration.administration.jobs.wake_on_lan.enabled is False
    assert configuration.administration.jobs.wake_on_lan.worker_id is None
    assert configuration.administration.jobs.wake_on_lan.mac_address is None
    assert (
        str(configuration.administration.jobs.wake_on_lan.broadcast_address)
        == "192.168.1.255"
    )
    assert configuration.administration.jobs.wake_on_lan.packet_burst_count == 3
    assert configuration.administration.jobs.wake_on_lan.burst_interval_seconds == 0.1
    assert configuration.administration.jobs.wake_on_lan.retry_count == 2
    assert configuration.administration.jobs.wake_on_lan.retry_delay_seconds == 1.0
    assert configuration.administration.jobs.wake_on_lan.batch_window_seconds == 600
    assert configuration.administration.jobs.wake_on_lan.planned_window_start_hour == 0
    assert configuration.administration.jobs.wake_on_lan.planned_window_end_hour == 5
    assert (
        configuration.administration.jobs.wake_on_lan.schedule_timezone
        == "Europe/Paris"
    )
    assert (
        configuration.administration.jobs.wake_on_lan.minimum_interval_seconds == 7200
    )
    assert (
        configuration.administration.jobs.wake_on_lan.shutdown_after_completion is True
    )


def test_shikamaru_development_configuration_is_valid() -> None:
    configuration = ConfigurationLoader.load("config/shikamaru.development.yaml")

    assert configuration.administration.enabled is True
    assert configuration.administration.dhcp.enabled is True
    assert configuration.administration.dhcp.validation_command is None


def test_wake_on_lan_can_use_worker_advertised_identity_and_mac() -> None:
    configuration = WakeOnLanConfig(
        enabled=True,
        worker_id="katsuyu-bubule",
        mac_address=None,
        broadcast_address="192.168.1.255",
    )

    assert configuration.enabled is True
    assert configuration.worker_id == "katsuyu-bubule"
    assert configuration.mac_address is None


def test_infrastructure_example_configuration_is_valid() -> None:
    """Load the example infrastructure configuration."""
    configuration = InfrastructureLoader().load(
        "config/infrastructure.example.yaml",
    )

    assert configuration.infrastructure.id == "ohana-house"
    assert configuration.nodes
    assert configuration.services


def test_dhcp_example_configuration_is_valid() -> None:
    """Load the example DHCP observation plugin configuration."""
    configuration = DHCPConfigLoader().load(
        "config/plugins/dhcp.example.yaml",
    )

    assert configuration.enabled is True
    assert configuration.timeout == 3.0
    assert configuration.interval_seconds == 60
    assert configuration.policy.maximum_pool_usage_percent == 90.0
    assert configuration.check_service_active is True


def test_dns_example_configuration_is_valid() -> None:
    """Load the example DNS plugin configuration."""
    configuration = DNSConfigLoader().load(
        "config/plugins/dns.example.yaml",
    )

    assert configuration.services == []
    assert configuration.queries == ["example.com"]
    assert configuration.policy.minimum_healthy_servers == 1


def test_ntp_example_configuration_is_valid() -> None:
    """Load the example NTP plugin configuration."""
    configuration = NTPConfigLoader().load(
        "config/plugins/ntp.example.yaml",
    )

    assert configuration.timeout == 2.0
    assert configuration.retries == 1
    assert configuration.interval_seconds == 60
    assert configuration.policy.maximum_offset_ms == 1000.0
    assert configuration.policy.maximum_stratum == 15


def test_mqtt_example_configuration_is_valid() -> None:
    """Load the example MQTT observation plugin configuration."""
    configuration = MQTTConfigLoader().load(
        "config/plugins/mqtt.example.yaml",
    )

    assert configuration.timeout == 5.0
    assert configuration.retries == 1
    assert configuration.interval_seconds == 60
    assert configuration.qos == 1
    assert configuration.authentication.username is None
    assert configuration.tls.enabled is False


def test_network_example_configuration_is_valid() -> None:
    """Load the example network presence plugin configuration."""
    configuration = NetworkConfigLoader().load(
        "config/plugins/network.example.yaml",
    )

    assert configuration.enabled is True
    assert configuration.timeout == 1.0
    assert configuration.retries == 0
    assert configuration.interval_seconds == 60
    assert configuration.failure_threshold == 3


def test_zwave_example_configuration_is_valid() -> None:
    configuration = ZWaveConfigLoader().load(
        "config/plugins/zwave.example.yaml",
    )

    assert configuration.enabled is True
    assert configuration.timeout == 3.0
    assert configuration.verify_tls is True


def test_wireguard_example_configuration_is_valid() -> None:
    configuration = WireGuardConfigLoader().load(
        "config/plugins/wireguard.example.yaml",
    )

    assert configuration.enabled is True
    assert configuration.timeout == 3.0
    assert configuration.home_assistant_url == "http://ha-01.ohana.lan:8123"
    assert configuration.access_token is None


def test_home_assistant_telemetry_example_configuration_is_valid() -> None:
    configuration = HomeAssistantTelemetryConfigLoader().load(
        "config/plugins/home-assistant-telemetry.example.yaml",
    )

    assert configuration.enabled is True
    assert configuration.maximum_age_seconds == 900
    assert configuration.home_assistant_url == ("http://ha-green.ohana.lan:8123")
    assert configuration.devices == []


def test_teleinformation_example_configuration_is_valid() -> None:
    configuration = TeleinformationConfigLoader().load(
        "config/plugins/teleinformation.example.yaml",
    )

    assert configuration.enabled is False
    assert configuration.mode == "direct_http"
    assert configuration.interval_seconds == 30
    assert configuration.maximum_age_seconds == 30
    assert configuration.listen_host == "0.0.0.0"
    assert configuration.listen_port == 8770
    assert configuration.ingestion_token_environment_variable == (
        "OHANA_TELEINFORMATION_INGESTION_TOKEN"
    )


def test_readme_development_command_uses_consistent_example_files() -> None:
    """The documented local run pairs the example infrastructure with examples."""
    readme = Path("README.md").read_text(encoding="utf-8")
    command = readme[readme.index("ohana-agent \\\n  --config") :]
    command = command[: command.index("```")]
    paths = re.findall(r"--([a-z-]+) (config/\S+)", command)

    assert paths
    for option, path in paths:
        assert Path(path).is_file(), path
        if option.endswith("-config") and option != "config":
            assert path.endswith(".example.yaml"), path

    documented = dict(paths)
    infrastructure = InfrastructureBuilder().build(
        InfrastructureLoader().load(documented["infrastructure"])
    )
    TeleinformationConfigurationBuilder().build(
        infrastructure,
        TeleinformationConfigLoader().load(documented["teleinformation-config"]),
    )
