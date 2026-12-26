"""Read-only SSH access to a Linux machine backed up without Home Assistant.

A backup target whose URL is ``ssh://user@host`` is such a machine. Its SSH
server imposes one command that accepts two requests, ``journal START END`` and
``sauvegarde``: the Agent's key cannot open a shell there.
"""

from __future__ import annotations

import io
import subprocess
import tarfile
from collections.abc import Callable
from typing import Any
from urllib.parse import urlsplit

from ohana_agent.plugins.backup.config import BackupConfig, BackupTarget

ARCHIVE_SUFFIX = ".tar.age"
MAX_ARCHIVE_BYTES = 16 * 1024 * 1024
# Katsuyu waits 45 seconds for the whole answer.
JOURNAL_TIMEOUT_SECONDS = 40.0
Runner = Callable[..., Any]


class LinuxMachineError(RuntimeError):
    """The machine refused or could not answer one of its two requests."""


class LinuxMachine:
    """Ask one configured machine for its journal or its settings."""

    def __init__(
        self,
        config: BackupConfig,
        target: BackupTarget,
        *,
        runner: Runner = subprocess.run,
    ) -> None:
        self._config = config
        self._target = target
        self._runner = runner

    def journal(self, started_at: float, ended_at: float) -> str:
        payload = self._request(
            f"journal {int(started_at)} {int(ended_at) + 1}",
            min(self._target.timeout, JOURNAL_TIMEOUT_SECONDS),
        )
        return payload.decode("utf-8", errors="replace")

    def settings_archive(self) -> bytes:
        """Return the tar archive of the machine's settings, checked readable."""
        payload = self._request("sauvegarde", self._target.timeout)
        if len(payload) > MAX_ARCHIVE_BYTES:
            raise LinuxMachineError("The settings archive is unexpectedly large.")
        try:
            with tarfile.open(fileobj=io.BytesIO(payload), mode="r:") as archive:
                names = archive.getnames()
        except tarfile.TarError as error:
            raise LinuxMachineError("The settings archive is unreadable.") from error
        if not names:
            raise LinuxMachineError("The settings archive is empty.")
        return payload

    def _request(self, request: str, timeout: float) -> bytes:
        address = urlsplit(self._target.url)
        command = [
            self._config.ssh_binary,
            "-F",
            "/dev/null",
            "-T",
            "-i",
            self._config.ssh_identity_file,
            "-p",
            str(address.port or 22),
        ]
        for option in (
            "BatchMode=yes",
            "IdentitiesOnly=yes",
            "ConnectTimeout=10",
            "ServerAliveInterval=15",
            # The first key seen is kept; another one later is refused.
            "StrictHostKeyChecking=accept-new",
            f"UserKnownHostsFile={self._config.ssh_known_hosts_file}",
            "GlobalKnownHostsFile=/dev/null",
            "LogLevel=ERROR",
        ):
            command.extend(("-o", option))
        command.extend(("--", f"{address.username}@{address.hostname}", request))
        try:
            completed = self._runner(
                command,
                check=False,
                capture_output=True,
                stdin=subprocess.DEVNULL,
                timeout=timeout,
            )
        except (OSError, subprocess.TimeoutExpired) as error:
            raise LinuxMachineError(
                f"SSH access to {self._target.label} failed: {type(error).__name__}"
            ) from error
        if completed.returncode != 0:
            detail = completed.stderr.decode("utf-8", errors="replace").strip()
            raise LinuxMachineError(
                f"SSH access to {self._target.label} failed"
                + (f": {detail[-300:]}" if detail else ".")
            )
        return bytes(completed.stdout)


def encrypt_with_age(
    payload: bytes,
    *,
    age_binary: str,
    recipient: str,
    runner: Runner = subprocess.run,
) -> bytes:
    """Encrypt in memory: the settings hold passwords and never reach the disk."""
    completed = runner(
        [age_binary, "--encrypt", "--recipient", recipient],
        check=False,
        input=payload,
        capture_output=True,
        timeout=60,
    )
    if completed.returncode != 0 or not completed.stdout:
        detail = completed.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(f"age encryption failed: {detail[:300]}")
    return bytes(completed.stdout)
