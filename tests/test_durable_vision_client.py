"""Tests for durable delivery to Ohana-Vision."""

import sqlite3
from pathlib import Path
from threading import Event
from time import monotonic, sleep
from typing import Any
from uuid import uuid4

import pytest

from ohana_agent.observation.exporters import (
    DurableVisionClient,
    VisionClientError,
    VisionObservationOutbox,
    VisionRejectedError,
)

DURABLE_LOGGER = "ohana_agent.observation.exporters.durable_vision_client"


class FakeVisionClient:
    def __init__(self) -> None:
        self.available = True
        self.observations: list[dict[str, Any]] = []
        self.infrastructure: list[dict[str, Any]] = []

    def send_observation(self, payload: dict[str, Any]) -> None:
        if not self.available:
            raise VisionClientError("Vision unavailable")
        self.observations.append(payload)

    def send_infrastructure(self, payload: dict[str, Any]) -> None:
        if not self.available:
            raise VisionClientError("Vision unavailable")
        self.infrastructure.append(payload)


def payload() -> dict[str, object]:
    return {
        "observation_id": str(uuid4()),
        "capability_id": "dns.resolve",
        "service_id": "dns-primary",
        "node_id": "infra-01",
        "status": "healthy",
        "observed_at": "2026-08-10T10:00:00+00:00",
        "metadata": {},
    }


def durable_client(tmp_path: Path, client: FakeVisionClient) -> DurableVisionClient:
    return DurableVisionClient(
        client,
        VisionObservationOutbox(tmp_path / "outbox.db"),
        retry_seconds=0.01,
    )


def test_client_delivers_and_removes_observation_in_background(tmp_path: Path) -> None:
    target = FakeVisionClient()
    client = durable_client(tmp_path, target)
    observation = payload()

    client.start()
    client.send_observation(observation)
    deadline = monotonic() + 1.0
    while client.pending_count and monotonic() < deadline:
        sleep(0.01)

    assert target.observations == [observation]
    assert client.pending_count == 0
    client.stop()


def test_slow_replay_never_blocks_new_observation_producers(tmp_path: Path) -> None:
    """A long backlog must not suspend Agent's scheduler and host-health loop."""

    class BlockingVisionClient(FakeVisionClient):
        def __init__(self) -> None:
            super().__init__()
            self.started = Event()
            self.release = Event()

        def send_observation(self, observation: dict[str, Any]) -> None:
            self.started.set()
            self.release.wait(timeout=1)
            super().send_observation(observation)

    target = BlockingVisionClient()
    client = durable_client(tmp_path, target)
    client.start()
    client.send_observation(payload())
    assert target.started.wait(timeout=1)

    started = monotonic()
    client.send_observation(payload())
    elapsed = monotonic() - started

    assert elapsed < 0.1
    assert client.pending_count == 2
    target.release.set()
    deadline = monotonic() + 1.0
    while client.pending_count and monotonic() < deadline:
        sleep(0.01)
    assert client.pending_count == 0
    client.stop()


def test_client_keeps_observation_when_vision_is_unavailable(tmp_path: Path) -> None:
    target = FakeVisionClient()
    target.available = False
    client = durable_client(tmp_path, target)

    client.send_observation(payload())

    assert client.pending_count == 1
    client.stop()


def test_background_worker_replays_observation_after_recovery(tmp_path: Path) -> None:
    target = FakeVisionClient()
    target.available = False
    client = durable_client(tmp_path, target)
    observation = payload()
    client.send_observation(observation)
    target.available = True

    client.start()
    deadline = monotonic() + 1.0
    while client.pending_count and monotonic() < deadline:
        sleep(0.01)

    assert client.pending_count == 0
    assert target.observations == [observation]
    client.stop()


def test_client_synchronizes_infrastructure_directly(tmp_path: Path) -> None:
    target = FakeVisionClient()
    client = durable_client(tmp_path, target)
    infrastructure = {"schema_version": "1.0"}

    client.send_infrastructure(infrastructure)

    assert target.infrastructure == [infrastructure]
    client.stop()


def test_producers_never_wait_for_the_outbox_database(tmp_path: Path) -> None:
    """A commit stalled by a slow SD card must not freeze the Agent event loop."""

    class SlowOutbox(VisionObservationOutbox):
        def __init__(self, path: Path) -> None:
            super().__init__(path)
            self.writing = Event()
            self.release = Event()

        def enqueue_many(self, payloads: Any) -> None:
            self.writing.set()
            self.release.wait(timeout=1)
            super().enqueue_many(payloads)

    outbox = SlowOutbox(tmp_path / "outbox.db")
    client = DurableVisionClient(FakeVisionClient(), outbox, retry_seconds=0.01)
    client.start()
    client.send_observation(payload())
    assert outbox.writing.wait(timeout=1)

    started = monotonic()
    client.send_observation(payload())
    elapsed = monotonic() - started

    assert elapsed < 0.1
    outbox.release.set()
    deadline = monotonic() + 1.0
    while client.pending_count and monotonic() < deadline:
        sleep(0.01)
    assert client.pending_count == 0
    client.stop()


def test_stop_persists_observations_not_yet_written(tmp_path: Path) -> None:
    target = FakeVisionClient()
    target.available = False
    client = durable_client(tmp_path, target)
    client.send_observation(payload())

    client.stop()

    reopened = VisionObservationOutbox(tmp_path / "outbox.db")
    assert reopened.pending_count == 1
    reopened.close()


def test_outage_warns_once_and_logs_recovery(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    # 28 September: Vision starting for 50 s produced 37 warnings.
    target = FakeVisionClient()
    target.available = False
    client = durable_client(tmp_path, target)
    caplog.set_level("DEBUG", logger=DURABLE_LOGGER)

    for _ in range(3):
        client.send_observation(payload())
        client.flush()
    target.available = True
    client.flush()

    warnings = [r for r in caplog.records if r.levelname == "WARNING"]
    assert len(warnings) == 1
    assert "restored after 3 failed attempt(s)" in caplog.text
    assert client.pending_count == 0
    client.stop()


def test_recovery_is_announced_once_per_outage(tmp_path: Path) -> None:
    target = FakeVisionClient()
    client = durable_client(tmp_path, target)
    recoveries: list[bool] = []
    client.on_recovery = lambda: recoveries.append(target.available)

    client.send_observation(payload())
    client.flush()
    assert recoveries == []

    target.available = False
    for _ in range(2):
        client.send_observation(payload())
        client.flush()
    assert recoveries == []

    target.available = True
    client.flush()
    assert client.pending_count == 0
    assert recoveries == [True]
    client.stop()


def test_new_observations_do_not_trigger_retries_during_outage(
    tmp_path: Path,
) -> None:
    class CountingVisionClient(FakeVisionClient):
        attempts = 0

        def send_observation(self, observation: dict[str, Any]) -> None:
            self.attempts += 1
            super().send_observation(observation)

    target = CountingVisionClient()
    target.available = False
    client = DurableVisionClient(
        target, VisionObservationOutbox(tmp_path / "outbox.db"), retry_seconds=0.5
    )
    client.start()
    deadline = monotonic() + 1.0
    client.send_observation(payload())
    while target.attempts == 0 and monotonic() < deadline:
        sleep(0.01)

    for _ in range(20):
        client.send_observation(payload())
        sleep(0.005)

    # Only the retry timer may attempt again while Vision stays down.
    assert target.attempts == 1
    client.stop()


def test_refused_observation_does_not_block_the_following_ones(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    refused, second_refused, accepted = payload(), payload(), payload()
    refused_ids = {refused["observation_id"], second_refused["observation_id"]}

    class RefusingVisionClient(FakeVisionClient):
        def send_observation(self, observation: dict[str, Any]) -> None:
            if observation["observation_id"] in refused_ids:
                raise VisionRejectedError("HTTP status 422")
            super().send_observation(observation)

    target = RefusingVisionClient()
    client = durable_client(tmp_path, target)
    for observation in (refused, second_refused, accepted):
        client.send_observation(observation)

    assert client.flush() == 1

    assert target.observations == [accepted]
    assert client.pending_count == 0
    warnings = [r.getMessage() for r in caplog.records if r.levelname == "WARNING"]
    assert len(warnings) == 2
    assert str(refused["observation_id"]) in warnings[0]
    assert "refused 2 observations in a row" in warnings[1]
    client.stop()


def test_worker_survives_an_unexpected_failure(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    class LockedOnceOutbox(VisionObservationOutbox):
        failures = 0

        def enqueue_many(self, payloads: Any) -> None:
            if payloads and not self.failures:
                self.failures += 1
                raise sqlite3.OperationalError("database is locked")
            super().enqueue_many(payloads)

    target = FakeVisionClient()
    outbox = LockedOnceOutbox(tmp_path / "outbox.db")
    client = DurableVisionClient(target, outbox, retry_seconds=0.01)
    observation = payload()
    client.start()
    client.send_observation(observation)
    deadline = monotonic() + 2.0
    while client.pending_count and monotonic() < deadline:
        sleep(0.01)

    assert outbox.failures == 1
    assert target.observations == [observation]
    assert "Vision delivery pass failed" in caplog.text
    client.stop()


def test_unencodable_observation_does_not_block_its_batch(tmp_path: Path) -> None:
    target = FakeVisionClient()
    client = durable_client(tmp_path, target)
    observation = payload()
    client.send_observation({**payload(), "metadata": {"value": object()}})
    client.send_observation(observation)

    client.flush()

    assert target.observations == [observation]
    assert client.pending_count == 0
    client.stop()
