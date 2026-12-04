"""Tests for Tsunade's persistent, deduplicated incident lifecycle."""

import sqlite3
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import uuid4

from ohana_agent.observation import Observation, ObservationStatus
from ohana_agent.tsunade.incidents import (
    TsunadeIncidentRepository,
)
from ohana_agent.tsunade.repair_catalog import repair_spec


def _observation(
    status: ObservationStatus,
    observed_at: datetime,
    *,
    observation_id=None,
) -> Observation:
    return Observation(
        node="infra-01",
        service="dns",
        capability="dns.resolve",
        status=status,
        success=status is ObservationStatus.HEALTHY,
        message=f"DNS is {status.value}",
        source="dns.resolve",
        id=observation_id or uuid4(),
        timestamp=observed_at,
        metadata={"device_id": "infra-01", "server": "192.168.1.10"},
    )


def test_incident_is_deduplicated_escalated_resolved_and_recurrent(
    tmp_path: Path,
) -> None:
    repository = TsunadeIncidentRepository(tmp_path / "control.db")
    started = datetime(2026, 8, 24, 12, tzinfo=UTC)
    duplicate_id = uuid4()
    try:
        assert (
            repository.process(_observation(ObservationStatus.HEALTHY, started)) is None
        )
        opened = repository.process(
            _observation(
                ObservationStatus.DEGRADED,
                started + timedelta(minutes=1),
                observation_id=duplicate_id,
            )
        )
        assert opened is not None
        assert opened.severity == "degraded"
        assert opened.workflow_state == "new"
        assert opened.recurrence_count == 0
        assert opened.events[0].payload == {"from": "healthy", "to": "degraded"}
        assert (
            repository.process(
                _observation(
                    ObservationStatus.DEGRADED,
                    started + timedelta(minutes=1),
                    observation_id=duplicate_id,
                )
            )
            is None
        )

        escalated = repository.process(
            _observation(
                ObservationStatus.UNHEALTHY,
                started + timedelta(minutes=2),
            )
        )
        assert escalated is not None
        assert escalated.incident_id == opened.incident_id
        assert escalated.severity == "critical"
        assert escalated.occurrence_count == 2

        assert (
            repository.process(
                _observation(ObservationStatus.UNKNOWN, started + timedelta(minutes=3))
            )
            is None
        )
        assert len(repository.list(state="active")) == 1

        resolved = repository.process(
            _observation(ObservationStatus.HEALTHY, started + timedelta(minutes=4))
        )
        assert resolved is not None
        assert resolved.state == "resolved"
        assert resolved.workflow_state == "resolved"
        assert resolved.final_result == "La capacité est revenue à un état sain."

        recurrent = repository.process(
            _observation(ObservationStatus.DEGRADED, started + timedelta(minutes=5))
        )
        assert recurrent is not None
        assert recurrent.incident_id != opened.incident_id
        assert recurrent.recurrence_count == 1
    finally:
        repository.close()


def test_removed_network_device_resolves_incident_without_claiming_recovery(
    tmp_path: Path,
) -> None:
    repository = TsunadeIncidentRepository(tmp_path / "control.db")
    started = datetime(2026, 9, 10, 10, tzinfo=UTC)
    observation = Observation(
        node="esp-02",
        service="esp-02",
        capability="network.reachable",
        status=ObservationStatus.UNHEALTHY,
        success=False,
        message="ESP-02 is absent after 684 consecutive failed checks.",
        source="network.reachable",
        id=uuid4(),
        timestamp=started,
        metadata={"target_type": "device", "device_id": "esp-02"},
    )
    try:
        opened = repository.process(observation)
        assert opened is not None

        resolved = repository.resolve_removed_network_devices(
            {"esp-02"}, occurred_at=started + timedelta(minutes=1)
        )

        assert [incident.incident_id for incident in resolved] == [opened.incident_id]
        closed = resolved[0]
        assert closed.state == "resolved"
        assert closed.final_result == (
            "La surveillance de cette capacité a été retirée de l’architecture."
        )
        assert closed.events[-1].kind == "monitoring_removed"
        assert closed.events[-1].payload == {"reason": "architecture_removed"}
        assert (
            repository.resolve_removed_network_devices(
                {"esp-02"}, occurred_at=started + timedelta(minutes=2)
            )
            == []
        )
    finally:
        repository.close()


def test_reconcile_persisted_network_incidents_after_restart(tmp_path: Path) -> None:
    path = tmp_path / "control.db"
    repository = TsunadeIncidentRepository(path)
    started = datetime(2026, 9, 10, 10, tzinfo=UTC)
    fault = _observation(ObservationStatus.UNHEALTHY, started)
    dns = repository.process(fault)
    network = replace(
        fault,
        id=uuid4(),
        service="esp-02",
        node="esp-02",
        capability="network.reachable",
    )
    removed = repository.process(network)
    retained = repository.process(
        replace(network, id=uuid4(), service="esp-01", node="esp-01")
    )
    repository.close()
    repository = TsunadeIncidentRepository(path)
    try:
        closed = repository.reconcile_network_devices(
            {"esp-01"}, occurred_at=started + timedelta(days=1)
        )
        assert removed is not None and retained is not None and dns is not None
        assert [item.incident_id for item in closed] == [removed.incident_id]
        assert repository.get(retained.incident_id).state == "active"
        assert repository.get(dns.incident_id).state == "active"
        assert closed[0].last_observation_id == removed.last_observation_id
        assert (
            repository.reconcile_network_devices(
                {"esp-01"}, occurred_at=started + timedelta(days=2)
            )
            == []
        )
    finally:
        repository.close()


def test_reconcile_zwave_nodes_closes_only_removed_nodes_of_the_controller(
    tmp_path: Path,
) -> None:
    repository = TsunadeIncidentRepository(tmp_path / "control.db")
    started = datetime(2026, 11, 7, 9, tzinfo=UTC)
    silent = Observation(
        node="zwave-zwave-node-25",
        service="zwave-zwave-node-25",
        capability="zwave.node.alive",
        status=ObservationStatus.DEGRADED,
        success=False,
        message="Sonnette n'a pas donné signe de vie depuis 1500 min.",
        source="zwave.node.alive",
        id=uuid4(),
        timestamp=started,
        metadata={"target_type": "device", "device_id": "zwave-zwave-node-25"},
    )
    try:
        removed = repository.process(silent)
        kept = repository.process(
            replace(silent, id=uuid4(), service="zwave-zwave-node-2", node="n2")
        )
        other_controller = repository.process(
            replace(silent, id=uuid4(), service="zwave-garage-node-25", node="g25")
        )
        assert removed is not None and kept is not None
        assert other_controller is not None

        closed = repository.reconcile_zwave_nodes(
            "zwave-zwave-node-",
            {"zwave-zwave-node-2", "zwave-zwave-node-26"},
            occurred_at=started + timedelta(days=9),
        )

        assert [item.incident_id for item in closed] == [removed.incident_id]
        assert closed[0].events[-1].kind == "monitoring_removed"
        assert repository.get(kept.incident_id).state == "active"
        assert repository.get(other_controller.incident_id).state == "active"
        assert (
            repository.reconcile_zwave_nodes(
                "zwave-zwave-node-",
                {"zwave-zwave-node-2"},
                occurred_at=started + timedelta(days=10),
            )
            == []
        )
    finally:
        repository.close()


def test_incident_references_typed_records_and_observations(tmp_path: Path) -> None:
    repository = TsunadeIncidentRepository(tmp_path / "control.db")
    try:
        incident = repository.process(
            _observation(
                ObservationStatus.UNHEALTHY,
                datetime(2026, 8, 24, 12, tzinfo=UTC),
            )
        )
        assert incident is not None
        recorded = repository.append_record(
            incident.incident_id,
            {
                "kind": "diagnostic",
                "summary": "DNS upstream unavailable",
                "payload": {"confidence": 1.0},
            },
        )
        assert [event.kind for event in recorded.events] == ["opened", "diagnostic"]
        assert recorded.events[0].observation_id == incident.last_observation_id
        assert recorded.context["server"] == "192.168.1.10"
        assert recorded.workflow_state == "in_progress"
    finally:
        repository.close()


def test_log_health_synthesis_opens_updates_and_resolves_one_incident(
    tmp_path: Path,
) -> None:
    repository = TsunadeIncidentRepository(tmp_path / "control.db")
    finding = {
        "source": "zwave-01",
        "signature": "node <value> transmission failed",
        "category": "zwave",
        "severity": "error",
        "summary": "Node 17 transmission failed",
        "occurrences": 38,
        "reference_occurrences": 3,
        "first_at": "2026-08-24T02:41:00+00:00",
        "last_at": "2026-08-24T17:52:00+00:00",
        "trend": "new",
    }
    try:
        repository.record_log_health(
            uuid4(),
            {
                "status": "KO",
                "sources": [
                    {
                        "source": "zwave-01",
                        "status": "KO",
                        "findings": [finding],
                    }
                ],
            },
        )
        active = repository.list(state="active")
        assert len(active) == 1
        assert active[0].capability_id == "logs.health"
        assert active[0].severity == "degraded"
        assert active[0].context["findings"][0]["reference_occurrences"] == 3

        repository.record_log_health(
            uuid4(),
            {
                "status": "OK",
                "sources": [
                    {
                        "source": "zwave-01",
                        "status": "OK",
                        "findings": [],
                        "truncated": False,
                    }
                ],
            },
        )
        resolved = repository.list(state="resolved")
        assert len(resolved) == 1
        assert resolved[0].workflow_state == "resolved"
        assert "aucune anomalie significative" in (resolved[0].final_result or "")
    finally:
        repository.close()


def _log_result(source: str, findings: list, *, truncated=False) -> dict:
    return {
        "sources": [
            {
                "source": source,
                "status": "KO" if findings else "OK",
                "findings": findings,
                "truncated": truncated,
            }
        ]
    }


def _finding(signature: str, severity: str, occurrences: int) -> dict:
    return {
        "source": "ha-01",
        "signature": signature,
        "summary": signature,
        "severity": severity,
        "occurrences": occurrences,
    }


def test_partial_collection_without_significant_anomaly_resolves(tmp_path):
    """A daily truncated source (ZWAVE-01) must not keep an incident forever."""
    repository = TsunadeIncidentRepository(tmp_path / "incidents.db")
    try:
        finding = _finding("known error", "error", 3)
        incident_id = repository.record_log_health(
            uuid4(), _log_result("ha-01", [finding])
        )[0]

        repository.record_log_health(uuid4(), _log_result("ha-01", [], truncated=True))

        resolved = repository.get(incident_id)
        assert resolved.state == "resolved"
        assert "Collecte partielle" in (resolved.final_result or "")
    finally:
        repository.close()


def test_only_errors_and_frequent_warnings_open_a_log_incident(tmp_path):
    repository = TsunadeIncidentRepository(tmp_path / "incidents.db")
    try:
        routine = [_finding("reconnecting", "warning", 99)]
        assert (
            repository.record_log_health(uuid4(), _log_result("ha-01", routine)) == []
        )

        frequent = [_finding("connection refused", "warning", 100)]
        incident_id = repository.record_log_health(
            uuid4(), _log_result("ha-01", [*routine, *frequent])
        )[0]
        incident = repository.get(incident_id)
        assert [item["signature"] for item in incident.context["findings"]] == [
            "connection refused"
        ]
        assert [
            item["signature"] for item in incident.context["background_findings"]
        ] == ["reconnecting"]
        assert "1 anomalie(s) significative(s)" in incident.message

        repository.record_log_health(uuid4(), _log_result("ha-01", routine))
        assert repository.get(incident_id).state == "resolved"
    finally:
        repository.close()


def test_accepted_signature_resolves_the_incident_it_alone_kept_open(tmp_path):
    path = tmp_path / "incidents.db"
    repository = TsunadeIncidentRepository(path)
    try:
        tapo = _finding("tapo max retries", "error", 266)
        kasa = _finding("kasa error querying", "error", 143)
        incident_id = repository.record_log_health(
            uuid4(), _log_result("ha-01", [tapo, kasa])
        )[0]

        repository.accept_log_signature("ha-01", "tapo max retries")
        incident = repository.get(incident_id)
        assert incident.state == "active"
        assert [item["signature"] for item in incident.context["findings"]] == [
            "kasa error querying"
        ]

        repository.accept_log_signature("ha-01", "kasa error querying")
        resolved = repository.get(incident_id)
        assert resolved.state == "resolved"
        assert "acceptées comme connues" in (resolved.final_result or "")
        assert {item["signature"] for item in repository.accepted_log_signatures()} == {
            "tapo max retries",
            "kasa error querying",
        }
    finally:
        repository.close()

    repository = TsunadeIncidentRepository(path)
    try:
        # Accepted noise never reopens; revoking counts it again.
        assert repository.record_log_health(uuid4(), _log_result("ha-01", [tapo])) == []
        assert repository.revoke_log_signature("ha-01", "tapo max retries") is True
        assert repository.record_log_health(uuid4(), _log_result("ha-01", [tapo]))
    finally:
        repository.close()


def test_infra_log_attribution_preserves_legacy_incident_after_reopen(tmp_path):
    path = tmp_path / "incidents.db"
    repository = TsunadeIncidentRepository(path)
    legacy = repository.process(
        replace(
            _observation(ObservationStatus.UNHEALTHY, datetime.now(UTC)),
            service="home-assistant",
            capability="logs.health",
        )
    )
    repository.close()
    repository = TsunadeIncidentRepository(path)
    try:
        job = uuid4()
        result = {"sources": [{"source": "infra-01", "status": "KO", "findings": []}]}
        assert repository.record_log_health(job, result) == [legacy.incident_id]
        assert repository.record_log_health(job, result) == [legacy.incident_id]
        incident = repository.get(legacy.incident_id)
        assert incident.service_id == "system-journal"
        assert incident.started_at == legacy.started_at
        assert len(repository.list(state="active")) == 1
        repository.record_log_health(
            uuid4(),
            {
                "sources": [
                    {
                        "source": "infra-01",
                        "status": "OK",
                        "findings": [],
                        "truncated": False,
                    }
                ]
            },
        )
        assert repository.get(legacy.incident_id).state == "resolved"
    finally:
        repository.close()


def test_repair_requires_authorization_and_experience_requires_confirmation(
    tmp_path: Path,
) -> None:
    repository = TsunadeIncidentRepository(tmp_path / "control.db")
    started = datetime.now(UTC)
    try:
        incident = repository.process(
            _observation(ObservationStatus.UNHEALTHY, started)
        )
        assert incident is not None
        repository.append_record(
            incident.incident_id,
            {
                "kind": "diagnostic",
                "summary": "dnsmasq est arrêté.",
                "payload": {"epistemic_status": "confirmed_by_probe"},
            },
        )
        repair = repository.propose_repair(
            incident.incident_id, repair_spec("restart_service", "dnsmasq.service")
        )
        assert repair.status == "proposed"
        assert repair.authorized_at is None
        assert "résolution DNS" in repair.consequences[0]

        authorized = repository.authorize_repair(
            incident.incident_id,
            {
                "repair_id": str(repair.repair_id),
                "source": "vision",
                "authorized_by": "Cédric",
            },
        )
        assert authorized.authorization_source == "vision"
        repository.mark_repair_executed(repair.repair_id)
        resolved = repository.process(
            _observation(ObservationStatus.HEALTHY, started + timedelta(seconds=2))
        )
        assert resolved is not None
        details = repository.get(incident.incident_id)
        assert details.repairs[0].status == "succeeded"
        assert details.experience_candidate is not None
        assert repository.matching_experiences(details) == []

        experience = repository.confirm_experience(
            incident.incident_id,
            {"confirm": True, "source": "vision", "confirmed_by": "Cédric"},
        )
        assert experience.success_count == 1
        assert experience.validated_diagnostic == "dnsmasq est arrêté."
        assert experience.symptoms == ["DNS is unhealthy"]
        assert experience.context["server"] == "192.168.1.10"
        assert experience.observations[-1]["status"] == "healthy"
        assert repository.get(incident.incident_id).experience_candidate is None
        statistics = repository.statistics()
        assert statistics["incident_count"] == 1
        assert statistics["resolved_incident_count"] == 1
        assert statistics["learned_repair_count"] == 1
        assert statistics["repair_success_rate"] == 100.0
    finally:
        repository.close()


def test_incident_persistence_redacts_sensitive_observation(
    tmp_path: Path,
) -> None:
    repository = TsunadeIncidentRepository(tmp_path / "control.db")

    observation = Observation(
        node="infra-01",
        service="dns",
        capability="dns.resolve",
        status=ObservationStatus.UNHEALTHY,
        success=False,
        message=(
            "Failure on "
            "https://operator:fictional-password@dns.test/check"
            "?token=fake-token "
            "/stok=fake-session/"
        ),
        source="dns.resolve",
        id=uuid4(),
        timestamp=datetime(
            2026,
            9,
            21,
            16,
            tzinfo=UTC,
        ),
        metadata={
            "device_id": "infra-01",
            "authorization": ("Bearer fake-authorization-token"),
        },
    )

    try:
        incident = repository.process(observation)

        assert incident is not None

        rendered = incident.model_dump_json()

        for secret in (
            "fictional-password",
            "fake-token",
            "fake-session",
            "fake-authorization-token",
        ):
            assert secret not in rendered

        assert "dns.test/check" in rendered
        assert "[redacted]" in rendered
    finally:
        repository.close()


def test_final_result_is_redacted_before_persistence(
    tmp_path: Path,
) -> None:
    repository = TsunadeIncidentRepository(tmp_path / "control.db")
    started = datetime(
        2026,
        9,
        21,
        16,
        tzinfo=UTC,
    )

    try:
        incident = repository.process(
            _observation(
                ObservationStatus.UNHEALTHY,
                started,
            )
        )
        assert incident is not None

        updated = repository.append_record(
            incident.incident_id,
            {
                "kind": "result",
                "summary": (
                    "Failure token=fake-final-token password=fake-final-password"
                ),
                "payload": {},
            },
        )

        rendered = updated.model_dump_json()

        assert "fake-final-token" not in rendered
        assert "fake-final-password" not in rendered
        assert "[redacted]" in rendered
    finally:
        repository.close()


def test_legacy_incident_data_is_redacted_on_read(
    tmp_path: Path,
) -> None:
    repository = TsunadeIncidentRepository(tmp_path / "control.db")
    started = datetime(
        2026,
        9,
        21,
        16,
        tzinfo=UTC,
    )

    try:
        incident = repository.process(
            _observation(
                ObservationStatus.UNHEALTHY,
                started,
            )
        )
        assert incident is not None

        repository._connection.execute(  # noqa: SLF001
            """
            UPDATE tsunade_incidents
            SET message=?,
                context_json=?
            WHERE incident_id=?
            """,
            (
                "password=fake-legacy-password",
                ('{"authorization":"Bearer fake-legacy-token"}'),
                str(incident.incident_id),
            ),
        )
        repository._connection.commit()  # noqa: SLF001

        loaded = repository.get(incident.incident_id)

        rendered = loaded.model_dump_json()

        assert "fake-legacy-password" not in rendered
        assert "fake-legacy-token" not in rendered
        assert "[redacted]" in rendered
    finally:
        repository.close()


def test_followup_persistence_redacts_sensitive_plan(
    tmp_path: Path,
) -> None:
    repository = TsunadeIncidentRepository(tmp_path / "control.db")

    started = datetime(
        2026,
        9,
        21,
        16,
        tzinfo=UTC,
    )

    try:
        incident = repository.process(
            _observation(
                ObservationStatus.UNHEALTHY,
                started,
            )
        )
        assert incident is not None

        followup = repository.propose_followup(
            str(incident.incident_id),
            "job-test",
            "token=fake-basis-token",
            {
                "source": "infra-01",
                "reason": ("password=fake-plan-password"),
                "pattern": ("Authorization: Bearer fake-plan-token"),
                "max_bytes": 4096,
            },
        )

        assert followup is not None

        rendered = str(followup)

        for secret in (
            "fake-basis-token",
            "fake-plan-password",
            "fake-plan-token",
        ):
            assert secret not in rendered

        assert "[redacted]" in rendered
    finally:
        repository.close()


def _processed_count(repository: TsunadeIncidentRepository) -> int:
    return repository._connection.execute(
        "SELECT COUNT(*) FROM tsunade_processed_observations"
    ).fetchone()[0]


def test_processed_observation_ids_are_purged_after_their_retention(
    tmp_path: Path,
) -> None:
    repository = TsunadeIncidentRepository(tmp_path / "control.db")
    started = datetime(2026, 10, 30, 12, tzinfo=UTC)
    try:
        for minute in range(3):
            repository.process(
                _observation(
                    ObservationStatus.HEALTHY, started + timedelta(minutes=minute)
                )
            )
        assert _processed_count(repository) == 3
        old = (started - timedelta(hours=25)).isoformat()
        repository._connection.execute(
            "UPDATE tsunade_processed_observations SET processed_at=? WHERE rowid <= 2",
            (old,),
        )
        repository._connection.commit()

        assert repository.purge_processed_observations(now=started) == 2
        assert _processed_count(repository) == 1
        assert repository.purge_processed_observations(now=started) == 0
    finally:
        repository._connection.close()


def test_purge_removes_a_backlog_in_several_batches(
    tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.setattr("ohana_agent.tsunade.incidents._PURGE_BATCH", 4)
    repository = TsunadeIncidentRepository(tmp_path / "control.db")
    now = datetime(2026, 10, 30, 12, tzinfo=UTC)
    try:
        repository._connection.executemany(
            "INSERT INTO tsunade_processed_observations VALUES (?, ?)",
            [(str(uuid4()), (now - timedelta(days=2)).isoformat()) for _ in range(9)]
            + [(str(uuid4()), now.isoformat())],
        )
        repository._connection.commit()
        assert repository.purge_processed_observations(now=now) == 9
        assert _processed_count(repository) == 1
    finally:
        repository._connection.close()


def test_existing_processed_ids_are_dated_by_the_migration(tmp_path: Path) -> None:
    database = tmp_path / "control.db"
    legacy = sqlite3.connect(database)
    legacy.execute(
        "CREATE TABLE tsunade_processed_observations (observation_id TEXT PRIMARY KEY)"
    )
    legacy.execute("INSERT INTO tsunade_processed_observations VALUES ('legacy')")
    legacy.commit()
    legacy.close()

    repository = TsunadeIncidentRepository(database)
    try:
        row = repository._connection.execute(
            "SELECT processed_at FROM tsunade_processed_observations"
        ).fetchone()
        assert row[0] is not None
        assert repository.purge_processed_observations() == 0
        assert _processed_count(repository) == 1
    finally:
        repository._connection.close()


def test_first_observation_of_the_day_triggers_the_purge(tmp_path: Path) -> None:
    repository = TsunadeIncidentRepository(tmp_path / "control.db")
    try:
        repository._connection.execute(
            "INSERT INTO tsunade_processed_observations VALUES ('stale', "
            "'2026-01-01T00:00:00+01:00')"
        )
        repository._connection.commit()
        repository.process(
            _observation(ObservationStatus.HEALTHY, datetime(2026, 10, 30, tzinfo=UTC))
        )
        ids = [
            row[0]
            for row in repository._connection.execute(
                "SELECT observation_id FROM tsunade_processed_observations"
            )
        ]
        assert "stale" not in ids
        assert len(ids) == 1
    finally:
        repository._connection.close()


def test_reconcile_removed_services_closes_only_the_unconfigured_plugin_service(
    tmp_path: Path,
) -> None:
    repository = TsunadeIncidentRepository(tmp_path / "control.db")
    started = datetime(2026, 12, 4, 9, tzinfo=UTC)
    fault = Observation(
        node="router-01",
        service="wireguard-freebox",
        capability="wireguard.status",
        status=ObservationStatus.DEGRADED,
        success=False,
        message="Etat anormal.",
        source="wireguard.status",
        id=uuid4(),
        timestamp=started,
    )
    try:
        removed = repository.process(fault)
        dns = repository.process(
            replace(fault, id=uuid4(), service="dns-primary", capability="dns.resolve")
        )
        assert removed is not None and dns is not None

        kept = repository.reconcile_removed_services(
            "wireguard",
            {"wireguard-freebox"},
            occurred_at=started + timedelta(days=1),
        )
        assert kept == []

        closed = repository.reconcile_removed_services(
            "wireguard", set(), occurred_at=started + timedelta(days=2)
        )

        assert [item.incident_id for item in closed] == [removed.incident_id]
        assert repository.get(dns.incident_id).state == "active"
        assert (
            repository.reconcile_removed_services(
                "wireguard", set(), occurred_at=started + timedelta(days=3)
            )
            == []
        )
    finally:
        repository.close()
