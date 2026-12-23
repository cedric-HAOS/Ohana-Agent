"""Production bootstrap for Ohana-Agent."""

from __future__ import annotations

import os
from collections.abc import Callable
from datetime import datetime
from pathlib import Path

from ohana_agent.api.service import AdministrationService
from ohana_agent.configuration.adguard_sync_service import ensure_adguard_sync_service
from ohana_agent.configuration.builders import (
    InfrastructureBuilder,
)
from ohana_agent.configuration.configuration import Configuration
from ohana_agent.configuration.enums import Environment
from ohana_agent.configuration.infrastructure import InfrastructureConfig
from ohana_agent.configuration.infrastructure_validator import InfrastructureValidator
from ohana_agent.configuration.loader import ConfigurationLoader
from ohana_agent.configuration.loaders import (
    InfrastructureLoader,
)
from ohana_agent.configuration.teleinformation import TeleinformationPluginConfig
from ohana_agent.core.events import EventBus
from ohana_agent.infrastructure import InfrastructureRuntime
from ohana_agent.infrastructure.infrastructure_health_manager import (
    InfrastructureHealthManager,
)
from ohana_agent.observation import (
    InfrastructureObservationMapper,
    ObservationEngine,
    ObservationEventPublisher,
    ObservationExportHandler,
    ObservationExportPipeline,
    ObservationPublished,
    ObserverResultMapper,
    PluginObservationDispatcher,
    PluginObservationExecutor,
)
from ohana_agent.observation.events import HostHealthObserved
from ohana_agent.observation.exporters import (
    DurableVisionClient,
    HttpVisionClient,
    VisionClient,
    VisionInfrastructureMapper,
    VisionObservationExporter,
    VisionObservationMapper,
    VisionObservationOutbox,
)
from ohana_agent.observation.monitoring import MonitoringScheduleRegistry
from ohana_agent.observation.observation_exporter import ObservationExporter
from ohana_agent.plugins.backup.archive_integrity import ArchiveIntegrityReporter
from ohana_agent.plugins.backup.archive_verifier import ArchiveVerifier
from ohana_agent.plugins.backup.config import BackupConfig
from ohana_agent.plugins.backup.coordinator import BackupCoordinator
from ohana_agent.plugins.backup.icloud_connectivity import (
    ICloudConnectivityProbe,
    ICloudConnectivityReporter,
)
from ohana_agent.plugins.dhcp.check import DHCPCheck
from ohana_agent.plugins.home_assistant_telemetry.check import (
    HomeAssistantTelemetryCheck,
)
from ohana_agent.plugins.mqtt.home_assistant_publisher import (
    MQTTHomeAssistantPublisher,
)
from ohana_agent.plugins.mqtt.host_health import (
    HostHealthMonitor,
    HostHealthObservationMapper,
    HostHealthReporter,
    SystemHostProbe,
    database_bytes,
)
from ohana_agent.plugins.network.check import NetworkCheck
from ohana_agent.plugins.runtime.plugin_context import PluginContext
from ohana_agent.plugins.runtime.plugin_manager import PluginManager
from ohana_agent.plugins.teleinformation.check import (
    TeleinformationCheck,
)
from ohana_agent.plugins.teleinformation.frame_store import (
    TeleinformationFrameStore,
)
from ohana_agent.plugins.teleinformation.ingestion import (
    TeleinformationIngestionHTTPServer,
)
from ohana_agent.plugins.wireguard.check import WireGuardCheck
from ohana_agent.plugins.zwave.check import ZWaveCheck
from ohana_agent.plugins.zwave.discovery import ZWaveDiscoveryHandler
from ohana_agent.runtime.administration_bootstrap import (
    AdministrationContext,
    attach_administration,
)
from ohana_agent.runtime.agent import ProductionAgent
from ohana_agent.runtime.plugin_catalog import (
    production_plugin_specs,
)
from ohana_agent.runtime.plugin_specs import ProductionPlugins
from ohana_agent.runtime.process_memory import process_rss_bytes
from ohana_agent.runtime.vision_probe import VisionVitalsProbe, vitals_url
from ohana_agent.runtime.vitals import AgentVitals, silent_agent_components
from ohana_agent.scheduler import (
    DispatcherTaskExecutor,
    Scheduler,
)
from ohana_agent.scheduler.clock import Clock, SystemClock
from ohana_agent.tsunade.preventive import TsunadePreventiveMonitor

DEFAULT_PRODUCTION_OUTBOX_PATH = Path("/var/lib/ohana-agent/vision-outbox.db")


def _resolve_home_assistant_telemetry_config_path(path: Path) -> Path:
    """Use the former Shelly config when an installation has not migrated yet."""
    if path.exists():
        return path

    legacy_path = path.with_name("shelly-telemetry.yaml")
    return legacy_path if legacy_path.exists() else path


def _build_teleinformation_ingestion_runtime(
    *,
    configuration: TeleinformationPluginConfig,
    frame_store: TeleinformationFrameStore,
) -> TeleinformationIngestionHTTPServer | None:
    """Build the optional direct teleinfo2mqtt receiver."""
    if not configuration.enabled or configuration.mode != "direct_http":
        return None

    token = configuration.ingestion_token
    if token is None and configuration.ingestion_token_environment_variable:
        token = os.getenv(configuration.ingestion_token_environment_variable)
    if not token:
        source = configuration.ingestion_token_environment_variable or "configuration"
        raise ValueError(
            f"Direct Téléinformation ingestion token is missing ({source})."
        )

    return TeleinformationIngestionHTTPServer(
        frame_store=frame_store,
        token=token,
        host=configuration.listen_host,
        port=configuration.listen_port,
    )


def _build_vision_client(
    configuration: Configuration,
    vision_client: VisionClient | None,
    vitals: AgentVitals | None = None,
) -> tuple[VisionClient, DurableVisionClient | None]:
    """Resolve the Ohana-Vision client, durable in production by default."""
    if vision_client is not None:
        return vision_client, None

    if not configuration.vision.enabled:
        raise ValueError(
            "Ohana-Vision export must be enabled for the production bootstrap."
        )

    http_vision_client = HttpVisionClient(
        observation_url=str(configuration.vision.observation_url),
        infrastructure_url=str(configuration.vision.infrastructure_url),
        timeout_seconds=(configuration.vision.timeout_seconds),
    )
    outbox_path = configuration.vision.outbox_path
    if (
        outbox_path is None
        and configuration.agent.environment is Environment.PRODUCTION
    ):
        outbox_path = DEFAULT_PRODUCTION_OUTBOX_PATH

    if outbox_path is None:
        return http_vision_client, None

    on_progress = None
    if vitals is not None:
        vitals.declare(
            "vision_delivery", label="Livraison à Vision", max_silence_seconds=300
        )
        on_progress = vitals.beater("vision_delivery")
    durable_client = DurableVisionClient(
        http_vision_client,
        VisionObservationOutbox(
            outbox_path,
            max_entries=configuration.vision.outbox_max_entries,
        ),
        retry_seconds=configuration.vision.outbox_retry_seconds,
        on_progress=on_progress,
    )
    return durable_client, durable_client


def _build_host_health(
    configuration: Configuration,
    *,
    vitals: AgentVitals,
    vision_probe: VisionVitalsProbe | None,
    mqtt_publisher: MQTTHomeAssistantPublisher,
    vision_exporter: VisionObservationExporter,
    event_bus: EventBus,
) -> tuple[HostHealthMonitor, HostHealthReporter]:
    """Build the monitoring of the Agent host and its three destinations."""
    mapper = HostHealthObservationMapper()
    data_directory = configuration.administration.control_database_path.parent
    monitor = HostHealthMonitor(
        SystemHostProbe(),
        vitals=vitals,
        vision=vision_probe.latest if vision_probe is not None else None,
        data_bytes=lambda: database_bytes(data_directory),
        rss_bytes=process_rss_bytes,
    )
    reporter = HostHealthReporter(
        monitor,
        sinks=(
            mqtt_publisher.publish_host_health,
            lambda snapshot: vision_exporter.export(mapper.to_observation(snapshot)),
            # Tsunade opens incidents on the Agent host (an inactive
            # ohana-vision.service, a full disk) like on any capability.
            lambda snapshot: event_bus.publish(
                HostHealthObserved(mapper.to_observation(snapshot))
            ),
        ),
    )
    return monitor, reporter


def _build_backup_reporters(
    backup_config: BackupConfig,
    *,
    mqtt_publisher: MQTTHomeAssistantPublisher,
    preventive_monitor: Callable[[], TsunadePreventiveMonitor | None],
) -> tuple[ICloudConnectivityReporter, ArchiveIntegrityReporter]:
    """Build the iCloud and archive checks, recorded once Tsunade is attached."""

    def record_icloud_status(status: object) -> None:
        if (monitor := preventive_monitor()) is not None:
            monitor.record_icloud_status(status)

    def record_archive_check(check: object) -> None:
        if (monitor := preventive_monitor()) is not None:
            monitor.record_archive_check(check)

    def last_archive_check(target: str) -> dict | None:
        monitor = preventive_monitor()
        return None if monitor is None else monitor.last_archive_check(target)

    return (
        ICloudConnectivityReporter(
            ICloudConnectivityProbe(backup_config),
            sinks=(mqtt_publisher.publish_icloud_connectivity, record_icloud_status),
        ),
        ArchiveIntegrityReporter(
            ArchiveVerifier(backup_config),
            record=record_archive_check,
            last_check=last_archive_check,
        ),
    )


def _build_observation_engine(
    infrastructure_runtime: InfrastructureRuntime,
    *,
    event_bus: EventBus,
    exporters: list[ObservationExporter],
) -> ObservationEngine:
    """Build the engine whose published observations reach every exporter."""
    event_bus.subscribe(
        ObservationPublished,
        ObservationExportHandler(
            pipeline=ObservationExportPipeline(exporters=exporters)
        ).handle,
    )
    return ObservationEngine(
        health_manager=InfrastructureHealthManager(runtime=infrastructure_runtime),
        mapper=InfrastructureObservationMapper(),
        result_mapper=ObserverResultMapper(),
        publisher=ObservationEventPublisher(event_publisher=event_bus),
    )


def build_production_agent(
    *,
    application_config_path: Path = Path("config/shikamaru.yaml"),
    infrastructure_config_path: Path = Path("config/infrastructure.yaml"),
    dhcp_config_path: Path = Path("config/plugins/dhcp.yaml"),
    dns_config_path: Path = Path("config/plugins/dns.yaml"),
    adguard_sync_config_path: Path | None = None,
    power_plug_config_path: Path | None = None,
    ntp_config_path: Path = Path("config/plugins/ntp.yaml"),
    mqtt_config_path: Path = Path("config/plugins/mqtt.yaml"),
    network_config_path: Path = Path("config/plugins/network.yaml"),
    zwave_config_path: Path = Path("config/plugins/zwave.yaml"),
    wireguard_config_path: Path = Path("config/plugins/wireguard.yaml"),
    home_assistant_telemetry_config_path: Path | None = None,
    teleinformation_config_path: Path = Path("config/plugins/teleinformation.yaml"),
    backup_config_path: Path = Path("config/plugins/backup.yaml"),
    vision_client: VisionClient | None = None,
    clock: Clock | None = None,
    network_check: NetworkCheck | None = None,
    dhcp_check: DHCPCheck | None = None,
    zwave_check: ZWaveCheck | None = None,
    wireguard_check: WireGuardCheck | None = None,
    home_assistant_telemetry_check: HomeAssistantTelemetryCheck | None = None,
    teleinformation_check: TeleinformationCheck | None = None,
    backup_coordinator: BackupCoordinator | None = None,
) -> ProductionAgent:
    """Build the complete production Ohana-Agent runtime."""
    configuration = ConfigurationLoader.load(application_config_path)

    infrastructure_config = InfrastructureLoader().load(infrastructure_config_path)
    if (
        configuration.administration.enabled
        and configuration.agent.environment == Environment.PRODUCTION
    ):
        infrastructure_config = ensure_adguard_sync_service(
            infrastructure_config_path,
            node_id=configuration.administration.dhcp.server_node_id,
        )
    InfrastructureValidator().validate(infrastructure_config)
    infrastructure = InfrastructureBuilder().build(infrastructure_config)
    monitoring_registry = MonitoringScheduleRegistry()
    monitoring_registry.replace_from_infrastructure(infrastructure_config)
    infrastructure_runtime = InfrastructureRuntime.from_infrastructure(infrastructure)

    home_assistant_telemetry_config_path = (
        _resolve_home_assistant_telemetry_config_path(
            home_assistant_telemetry_config_path
            or Path("config/plugins/home-assistant-telemetry.yaml")
        )
    )
    resolved_teleinformation_check = teleinformation_check or TeleinformationCheck()
    teleinformation_frame_store = getattr(
        resolved_teleinformation_check,
        "frame_store",
        TeleinformationFrameStore(),
    )

    event_bus = EventBus()
    vitals = AgentVitals()
    vitals.declare("scheduler", label="Planificateur", max_silence_seconds=300)
    resolved_vision_client, vision_export_runtime = _build_vision_client(
        configuration, vision_client, vitals
    )
    vision_observation_exporter = VisionObservationExporter(
        client=resolved_vision_client,
        mapper=VisionObservationMapper(),
    )
    plugins = ProductionPlugins.load(
        production_plugin_specs(
            dhcp_service_config=configuration.administration.dhcp,
            infrastructure_config=infrastructure_config,
            dhcp_check=dhcp_check,
            network_check=network_check,
            zwave_check=zwave_check,
            wireguard_check=wireguard_check,
            home_assistant_telemetry_check=home_assistant_telemetry_check,
            teleinformation_check=resolved_teleinformation_check,
            backup_coordinator=backup_coordinator,
        ),
        {
            "dhcp": dhcp_config_path,
            "dns": dns_config_path,
            "adguard_sync": (
                adguard_sync_config_path
                or dns_config_path.with_name("adguard-sync.yaml")
            ),
            "power_plug": (
                power_plug_config_path or dns_config_path.with_name("power-plug.yaml")
            ),
            "ntp": ntp_config_path,
            "mqtt": mqtt_config_path,
            "network": network_config_path,
            "zwave": zwave_config_path,
            "wireguard": wireguard_config_path,
            "home_assistant_telemetry": home_assistant_telemetry_config_path,
            "teleinformation": teleinformation_config_path,
            "backup": backup_config_path,
        },
        infrastructure=infrastructure,
        infrastructure_config=infrastructure_config,
    )

    if not plugins["dns"].config.queries:
        raise ValueError(
            "The production DNS configuration must declare at least one query."
        )

    mqtt_home_assistant_publisher = plugins["mqtt"].plugin.home_assistant_publisher
    mqtt_home_assistant_publisher.set_liveness(lambda: silent_agent_components(vitals))
    teleinformation_ingestion_runtime = _build_teleinformation_ingestion_runtime(
        configuration=plugins["teleinformation"].plugin_config,
        frame_store=teleinformation_frame_store,
    )

    # Phase 5: only a real Vision is probed; an injected client means a test.
    vision_probe = (
        VisionVitalsProbe(vitals_url(str(configuration.vision.observation_url)))
        if vision_client is None
        else None
    )
    host_health_monitor, host_health_reporter = _build_host_health(
        configuration,
        vitals=vitals,
        vision_probe=vision_probe,
        mqtt_publisher=mqtt_home_assistant_publisher,
        vision_exporter=vision_observation_exporter,
        event_bus=event_bus,
    )

    administration_service: AdministrationService | None = None

    def preventive_monitor() -> TsunadePreventiveMonitor | None:
        if administration_service is None:
            return None
        return administration_service.preventive_monitor

    icloud_connectivity_reporter, archive_integrity_reporter = _build_backup_reporters(
        plugins["backup"].config,
        mqtt_publisher=mqtt_home_assistant_publisher,
        preventive_monitor=preventive_monitor,
    )

    observation_engine = _build_observation_engine(
        infrastructure_runtime,
        event_bus=event_bus,
        exporters=[vision_observation_exporter, mqtt_home_assistant_publisher],
    )

    plugin_context = PluginContext(
        event_bus=event_bus,
        scheduler=None,
        dispatcher=None,
        memory=None,
        capability_manager=None,
        configuration=configuration,
        runtime=infrastructure_runtime,
    )

    plugin_manager = PluginManager(
        context=plugin_context,
    )
    plugins.register(plugin_manager)

    plugin_executor = PluginObservationExecutor(
        plugin_manager=plugin_manager,
        observation_engine=observation_engine,
    )
    dispatcher = PluginObservationDispatcher(
        executor=plugin_executor,
    )

    resolved_clock = clock or SystemClock()

    def queue_log_health_job(arguments: dict[str, object], now: datetime) -> object:
        if administration_service is None:
            raise RuntimeError("Tsunade administration is unavailable")
        return administration_service.request_log_health_check(
            now=now,
            sources=arguments["sources"],
            window_hours=int(arguments["window_hours"]),
            max_bytes=int(arguments["max_bytes_per_source"]),
            timeout_seconds=int(arguments["timeout_seconds"]),
        )

    def dispatch_due_wake_requests(now: datetime) -> None:
        if administration_service is None:
            raise RuntimeError("Tsunade administration is unavailable")
        administration_service.settle_expired_jobs(now=now)
        administration_service.dispatch_due_wake_requests(now=now)

    def request_preventive_backfill(now: datetime) -> object:
        if administration_service is None:
            raise RuntimeError("Tsunade administration is unavailable")
        return administration_service.request_preventive_backfill(
            now=now, automatic=True
        )

    scheduler = Scheduler(
        clock=resolved_clock,
        executor=DispatcherTaskExecutor(
            dispatcher=dispatcher,
            monitoring_registry=monitoring_registry,
            job_runner=queue_log_health_job,
            wake_dispatcher=dispatch_due_wake_requests,
            preventive_backfill=request_preventive_backfill,
        ),
        event_bus=event_bus,
    )
    plugins.schedule(scheduler, resolved_clock.now())

    def reconfigure_infrastructure(
        changed_configuration: InfrastructureConfig,
    ) -> None:
        updated_infrastructure = InfrastructureBuilder().build(changed_configuration)
        updated_runtime = InfrastructureRuntime.from_infrastructure(
            updated_infrastructure
        )

        def swap_runtime() -> None:
            observation_engine.health_manager.runtime = updated_runtime

        plugins.reconfigure_infrastructure(
            updated_infrastructure,
            changed_configuration,
            scheduler=scheduler,
            now=resolved_clock.now(),
            before_commit=swap_runtime,
        )
        monitoring_registry.replace_from_infrastructure(changed_configuration)

    def replace_teleinformation_ingestion(
        _: object,
        plugin_config: TeleinformationPluginConfig,
    ) -> None:
        agent.replace_teleinformation_ingestion_runtime(
            _build_teleinformation_ingestion_runtime(
                configuration=plugin_config,
                frame_store=teleinformation_frame_store,
            )
        )

    def update_log_source_broker(backup_config: BackupConfig, _: object) -> None:
        icloud_connectivity_reporter.update_config(backup_config)
        archive_integrity_reporter.update_config(backup_config)
        if (
            administration_service is not None
            and administration_service.log_source_broker is not None
        ):
            administration_service.log_source_broker.config = backup_config

    plugins.on_applied("teleinformation", replace_teleinformation_ingestion)
    plugins.on_applied("backup", update_log_source_broker)

    def apply_plugin_configuration(identifier: str, plugin_config: object) -> None:
        agent.apply_plugin_configuration(
            lambda: plugins.apply(
                identifier,
                plugin_config,
                scheduler=scheduler,
                now=resolved_clock.now(),
            )
        )

    agent = ProductionAgent(
        scheduler=scheduler,
        vision_client=resolved_vision_client,
        infrastructure_payload=(
            VisionInfrastructureMapper().to_payload(infrastructure_config)
        ),
        infrastructure_retry_seconds=(
            configuration.vision.infrastructure_retry_seconds
        ),
        infrastructure_refresh_seconds=(
            configuration.vision.infrastructure_refresh_seconds
        ),
        infrastructure_reconfigure=reconfigure_infrastructure,
        teleinformation_ingestion_runtime=teleinformation_ingestion_runtime,
        home_assistant_publisher=mqtt_home_assistant_publisher,
        host_health_runtime=host_health_reporter,
        icloud_connectivity_runtime=icloud_connectivity_reporter,
        archive_integrity_runtime=archive_integrity_reporter,
        vision_export_runtime=vision_export_runtime,
        vision_probe_runtime=vision_probe,
        on_scheduler_activity=vitals.beater("scheduler"),
    )
    if vision_export_runtime is not None:
        vision_export_runtime.on_recovery = agent.request_infrastructure_refresh
    if vision_probe is not None:
        vision_probe.on_restart = agent.request_infrastructure_refresh

    zwave_discovery_handler = ZWaveDiscoveryHandler(
        observation_engine=observation_engine,
        infrastructure_payload=lambda: agent.infrastructure_payload,
        update_infrastructure=agent.update_infrastructure_payload,
    )
    event_bus.subscribe(
        ObservationPublished,
        zwave_discovery_handler.handle,
    )

    if configuration.administration.enabled:
        administration_service = attach_administration(
            AdministrationContext(
                configuration=configuration,
                application_config_path=application_config_path,
                infrastructure_config_path=infrastructure_config_path,
                plugins=plugins,
                plugin_manager=plugin_manager,
                scheduler=scheduler,
                dispatcher=dispatcher,
                event_bus=event_bus,
                host_health_monitor=host_health_monitor,
                clock=resolved_clock,
                agent=agent,
                apply_plugin_configuration=apply_plugin_configuration,
                vitals=vitals,
                vision_status_reader=(
                    vision_probe.check_now if vision_probe is not None else None
                ),
                vision_latest=vision_probe.latest if vision_probe is not None else None,
                vision_outbox_pending=(
                    (lambda: vision_export_runtime.pending_count)
                    if vision_export_runtime is not None
                    else None
                ),
            )
        )
        administration_service.archive_integrity = archive_integrity_reporter

        if administration_service.incident_repository is not None:
            zwave_discovery_handler.reconcile_incidents = (
                administration_service.incident_repository.reconcile_zwave_nodes
            )

    return agent
