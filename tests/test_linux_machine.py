"""A machine without Home Assistant: its journal and settings, over SSH."""

from __future__ import annotations

import hashlib
import io
import subprocess
import tarfile
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from uuid import uuid4

import pytest

from ohana_agent.configuration.backup import BackupPluginConfig
from ohana_agent.jobs.log_sources import LogSourceBroker
from ohana_agent.plugins.backup.archive_verifier import ArchiveVerifier
from ohana_agent.plugins.backup.config import (
    BackupConfig,
    BackupTarget,
    InfraBackupConfig,
)
from ohana_agent.plugins.backup.coordinator import (
    BackupCoordinator,
    BackupExecutionError,
)
from ohana_agent.plugins.backup.linux_machine import LinuxMachine, LinuxMachineError
from ohana_agent.plugins.backup.rclone_uploader import RcloneStreamUploader
from ohana_agent.tsunade.configuration_inspection import configured_http_target
from ohana_agent.tsunade.incidents import TsunadeIncidentRepository
from tests.test_backup_coordinator import FakeUploader

LINKY = BackupTarget(
    id="linky-01",
    label="LINKY-01",
    url="ssh://ohana@linky-01.ohana.lan",
    schedule="15 2 1 * *",
    remote_retention_count=2,
)
NOW = datetime(2027, 1, 1, 1, 15, tzinfo=UTC)


def _settings() -> bytes:
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w") as archive:
        member = tarfile.TarInfo("etc/teleinfo2mqtt.env")
        member.size = 6
        archive.addfile(member, io.BytesIO(b"SECRET"))
    return buffer.getvalue()


def _answer(stdout: bytes = b"", *, code: int = 0, stderr: bytes = b""):
    calls: list[list[str]] = []

    def run(command, **kwargs):
        assert kwargs["stdin"] is subprocess.DEVNULL
        calls.append(command)
        return SimpleNamespace(returncode=code, stdout=stdout, stderr=stderr)

    return calls, run


def test_ssh_target_needs_no_home_assistant_secret() -> None:
    target = {"id": "linky-01", "label": "LINKY-01", "schedule": "15 2 1 * *"}
    BackupPluginConfig(enabled=True, targets=[{**target, "url": LINKY.url}])
    with pytest.raises(ValueError, match="token"):
        BackupPluginConfig(enabled=True, targets=[{**target, "url": "http://linky"}])
    for url in ("ssh://linky-01", "ssh://-oProxyCommand=x@h", "ssh://a@b c"):
        with pytest.raises(ValueError, match="SSH URL"):
            BackupPluginConfig(targets=[{**target, "url": url}])


def test_ssh_request_is_not_interactive_and_pins_the_host_key() -> None:
    calls, run = _answer("ligne é\n".encode())
    config = BackupConfig(ssh_identity_file="/k", ssh_known_hosts_file="/h")
    assert LinuxMachine(config, LINKY, runner=run).journal(100.2, 200.7) == "ligne é\n"
    command = calls[0]
    assert command[-3:] == ["--", "ohana@linky-01.ohana.lan", "journal 100 201"]
    assert command[command.index("-i") + 1] == "/k"
    for option in ("BatchMode=yes", "UserKnownHostsFile=/h", "IdentitiesOnly=yes"):
        assert option in command


@pytest.mark.parametrize("payload", [b"", b"not a tar archive" * 100])
def test_unusable_settings_are_never_published(payload: bytes) -> None:
    _calls, run = _answer(payload)
    with pytest.raises(LinuxMachineError):
        LinuxMachine(BackupConfig(), LINKY, runner=run).settings_archive()


def test_refused_connection_names_the_cause() -> None:
    _calls, run = _answer(code=255, stderr=b"Host key verification failed.\n")
    with pytest.raises(LinuxMachineError, match="Host key verification failed"):
        LinuxMachine(BackupConfig(), LINKY, runner=run).journal(0, 1)


def _coordinator(run, *, encrypt=None):
    uploader = FakeUploader()
    config = BackupConfig(
        targets=(LINKY,),
        infra_01=InfraBackupConfig(age_recipient_file="/absent", age_recipient="age1x"),
    )

    def fake_age(payload: bytes, *, age_binary: str, recipient: str) -> bytes:
        assert recipient == "age1x"
        return b"age-encryption.org/v1\n" + payload[::-1]

    return uploader, BackupCoordinator(
        config,
        uploader=uploader,
        machine_factory=lambda c, t: LinuxMachine(c, t, runner=run),
        encrypt=encrypt or fake_age,
    )


def test_settings_are_encrypted_then_published_with_their_checksum() -> None:
    _calls, run = _answer(_settings())
    uploader, coordinator = _coordinator(run)
    result = coordinator.run(LINKY, now=NOW)

    path = "icloud:Ohana/Backups/linky-01/20270101T011500Z_reglages.tar.age"
    (archive_path, archive), (sum_path, checksum) = uploader.uploads
    assert (archive_path, sum_path) == (path, f"{path}.sha256")
    assert archive.startswith(b"age-encryption.org/v1") and b"SECRET" not in archive
    digest = hashlib.sha256(archive).hexdigest()
    assert checksum == f"{digest}  20270101T011500Z_reglages.tar.age\n".encode()
    assert result.remote_path == path and result.deleted_local_backups == 0
    assert uploader.pruned == [("icloud:Ohana/Backups/linky-01", 2, path)]
    assert uploader.suffixes == [".tar.age"]
    assert coordinator.preflight(LINKY) == 0


def test_nothing_is_published_when_encryption_fails() -> None:
    def broken(payload: bytes, **_kwargs) -> bytes:
        raise RuntimeError("age encryption failed")

    _calls, run = _answer(_settings())
    uploader, coordinator = _coordinator(run, encrypt=broken)
    with pytest.raises(BackupExecutionError) as error:
        coordinator.run(LINKY, now=NOW)
    assert error.value.stage == "encryption" and uploader.uploads == []


def test_rotation_leaves_the_former_home_assistant_archives(monkeypatch) -> None:
    names = [f"2026120{day}T010000Z_abc.tar" for day in (1, 2, 3)]
    names += [f"2027010{day}T010000Z_reglages.tar.age" for day in (1, 2, 3)]
    deleted: list[str] = []

    def run(command, **_kwargs):
        if command[1] == "deletefile":
            deleted.append(command[2].rsplit("/", 1)[-1])
        listing = "\n".join(line for name in names for line in (name, f"{name}.sha256"))
        return SimpleNamespace(returncode=0, stdout=listing, stderr="")

    monkeypatch.setattr(
        "ohana_agent.plugins.backup.rclone_uploader.subprocess.run", run
    )
    count = RcloneStreamUploader(BackupConfig()).prune_complete_archives(
        "icloud:Ohana/Backups/linky-01", keep_count=2, suffix=".tar.age"
    )
    assert count == 1
    assert deleted == [names[3], f"{names[3]}.sha256"]


def test_latest_archive_must_be_encrypted_with_age() -> None:
    old, new = "20261201T010000Z_abc.tar", "20270101T010000Z_reglages.tar.age"

    class Reader:
        def list_files(self, _path):
            return [{"Path": n + s} for n in (old, new) for s in ("", ".sha256")]

        def read_small(self, path, limit=65536):
            assert path.endswith(f"{new}.sha256")
            return b"0" * 64

    candidate = ArchiveVerifier(BackupConfig(), Reader()).latest("linky-01")
    assert candidate is not None
    assert candidate.must_be_age is True
    assert candidate.backup_ref == "20270101T010000Z_reglages"


def test_log_job_receives_the_journal_inline_without_any_secret() -> None:
    parameters = {
        "sources": ["linky-01"],
        "window_started_at": (NOW - timedelta(hours=24)).isoformat(),
        "window_ended_at": NOW.isoformat(),
        "max_bytes_per_source": 12,
    }
    repository = SimpleNamespace(
        authorize_job_transfer=lambda *a, **k: SimpleNamespace(
            type="logs.health_check", parameters=parameters
        )
    )
    calls, run = _answer(b"une ligne ancienne\nrecente\n")
    broker = LogSourceBroker(
        BackupConfig(targets=(LINKY,)),
        repository,
        machine_reader=lambda c, t: LinuxMachine(c, t, runner=run),
    )
    assert broker.descriptor(str(uuid4()), "katsuyu", 1, "linky-01") == {
        "schema_version": 1,
        "source": "linky-01",
        "transport": "inline",
        "content": "recente\n",
        "truncated": True,
    }
    end = int(NOW.timestamp())
    assert calls[0][-1] == f"journal {end - 86400} {end + 1}"


def test_a_linux_machine_has_no_supervisor() -> None:
    assert configured_http_target(BackupConfig(targets=(LINKY,)), "linky-01") is None


def test_its_log_incident_no_longer_names_home_assistant(tmp_path) -> None:
    repository = TsunadeIncidentRepository(tmp_path / "control.db")
    finding = {"signature": "x", "severity": "error", "occurrences": 1, "summary": "x"}
    result = {
        "status": "KO",
        "sources": [{"source": "linky-01", "status": "KO", "findings": [finding]}],
    }
    (before,) = repository.record_log_health(uuid4(), result)
    assert repository.get(before).service_id == "home-assistant"

    repository.linux_log_sources = lambda: {"linky-01"}
    (after,) = repository.record_log_health(uuid4(), result)
    assert after == before
    assert repository.get(after).service_id == "system-journal"
