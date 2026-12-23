"""Start and stop the repository-local Project Koios control console."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import uuid
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final, TextIO

from projectkoios.bootstrap.console.workspace import (
    RepositoryWorkspaceConfiguration,
    RepositoryWorkspaceContext,
    RepositoryWorkspaceError,
    SingleRepositoryWorkspaceResolver,
)

_RUNTIME_SCHEMA: Final = "projectkoios.bootstrap.control-console-runtime:1"
_PROJECT_SCHEMA: Final = "projectkoios.control.task-project:2"
_GRACEFUL_STOP_SECONDS: Final = 10.0
_FORCE_STOP_SECONDS: Final = 2.0
_STOP_POLL_SECONDS: Final = 0.1
_DEFAULT_CONFIG = Path(
    "typescript/apps/control/console/control-console.config.json"
)
_PEER_MODULE = Path(
    "typescript/apps/control/console/dist/server/server/pi-peer.js"
)


class ControlConsoleRuntimeError(RuntimeError):
    """Report a bounded control-console process-management failure."""


@dataclass(frozen=True, slots=True, kw_only=True)
class ControlConsoleProcess:
    """Identify one disposable control-console server process.

    Parameters
    ----------
    pid
        Operating-system process identifier for the FastAPI server.
    token
        Unpredictable command-line identity used to reject a reused PID.
    repository_root
        Canonical Bootstrap repository root that owns the process.
    url
        Loopback URL observed by the health check.
    """

    pid: int
    token: str
    repository_root: Path
    url: str

    def to_json(self) -> str:
        """Return the deterministic runtime-state representation.

        Returns
        -------
        str
            Compact JSON ending with one newline.
        """
        payload = {
            "schema": _RUNTIME_SCHEMA,
            "pid": self.pid,
            "token": self.token,
            "repository_root": str(self.repository_root),
            "url": self.url,
        }
        return json.dumps(payload, sort_keys=True, separators=(",", ":")) + "\n"

    @classmethod
    def from_json(cls, text: str) -> ControlConsoleProcess:
        """Validate and reconstruct one runtime-state representation.

        Parameters
        ----------
        text
            JSON text read from the disposable runtime file.

        Returns
        -------
        ControlConsoleProcess
            Validated process identity.

        Raises
        ------
        ControlConsoleRuntimeError
            The JSON or any required field is invalid.
        """
        try:
            payload = json.loads(text)
        except json.JSONDecodeError as error:
            raise ControlConsoleRuntimeError(
                "control-console runtime state is not valid JSON"
            ) from error
        if (
            not isinstance(payload, dict)
            or payload.get("schema") != _RUNTIME_SCHEMA
        ):
            raise ControlConsoleRuntimeError(
                "control-console runtime state has an unsupported schema"
            )
        pid = payload.get("pid")
        token = payload.get("token")
        root = payload.get("repository_root")
        url = payload.get("url")
        if type(pid) is not int or pid <= 0:
            raise ControlConsoleRuntimeError(
                "control-console runtime state has an invalid pid"
            )
        if not isinstance(token, str) or not token:
            raise ControlConsoleRuntimeError(
                "control-console runtime state has an invalid token"
            )
        if not isinstance(root, str) or not Path(root).is_absolute():
            raise ControlConsoleRuntimeError(
                "control-console runtime state has an invalid repository root"
            )
        if not isinstance(url, str) or not url.startswith("http://127.0.0.1:"):
            raise ControlConsoleRuntimeError(
                "control-console runtime state has an invalid loopback URL"
            )
        return cls(
            pid=pid,
            token=token,
            repository_root=Path(root),
            url=url,
        )


class ControlConsoleRuntime:
    """Manage one repository-local control-console server.

    The controller writes only disposable PID identity and one per-run server
    log beneath the operating-system temporary directory. It stores no task
    state, transcript, preview, credential, or provider response.

    Parameters
    ----------
    repository_root
        Canonical Bootstrap repository root.
    environ
        Environment supplied to child processes.
    stdout
        Destination for successful operator messages.
    """

    def __init__(
        self,
        repository_root: Path,
        *,
        environ: Mapping[str, str] | None = None,
        stdout: TextIO = sys.stdout,
    ) -> None:
        """Initialize the bounded process controller."""
        root = repository_root.resolve(strict=True)
        if (
            not (root / "AGENTS.md").is_file()
            or not (root / _DEFAULT_CONFIG).is_file()
        ):
            raise ControlConsoleRuntimeError(
                "repository root lacks the control-console markers"
            )
        self.repository_root = root
        self.environ = dict(os.environ if environ is None else environ)
        try:
            configured_workspace = RepositoryWorkspaceConfiguration.load(
                config_path=root / _DEFAULT_CONFIG,
                environ=self.environ,
            )
            self.workspace_resolver = SingleRepositoryWorkspaceResolver(
                configured_workspace
            )
            self.workspace: RepositoryWorkspaceContext = (
                self.workspace_resolver.resolve()
            )
        except RepositoryWorkspaceError as error:
            raise ControlConsoleRuntimeError(
                "repository workspace configuration is invalid"
            ) from error
        if self.workspace.worktree.root != root:
            raise ControlConsoleRuntimeError(
                "repository workspace does not match the owning checkout"
            )
        self.stdout = stdout
        identity = hashlib.sha256(str(root).encode()).hexdigest()[:16]
        self.runtime_directory = (
            Path(tempfile.gettempdir())
            / f"projectkoios-bootstrap-control-console-{identity}"
        )
        self.state_path = self.runtime_directory / "process.json"
        self.log_path = self.runtime_directory / "server.log"

    @classmethod
    def from_cwd(
        cls,
        cwd: Path,
        *,
        environ: Mapping[str, str] | None = None,
        stdout: TextIO = sys.stdout,
    ) -> ControlConsoleRuntime:
        """Locate the owning Bootstrap checkout from a working directory.

        Parameters
        ----------
        cwd
            Existing path at or beneath the Bootstrap checkout.
        environ
            Environment supplied to child processes.
        stdout
            Destination for successful operator messages.

        Returns
        -------
        ControlConsoleRuntime
            Controller bound to the nearest owning checkout.

        Raises
        ------
        ControlConsoleRuntimeError
            No parent contains the required repository markers.
        """
        current = cwd.resolve(strict=True)
        if current.is_file():
            current = current.parent
        for candidate in (current, *current.parents):
            if (candidate / "AGENTS.md").is_file() and (
                candidate / _DEFAULT_CONFIG
            ).is_file():
                return cls(candidate, environ=environ, stdout=stdout)
        raise ControlConsoleRuntimeError(
            "could not locate the Project Koios Bootstrap repository"
        )

    def start(self) -> ControlConsoleProcess:
        """Build and start one background loopback console process.

        Returns
        -------
        ControlConsoleProcess
            Verified process identity and URL.

        Raises
        ------
        ControlConsoleRuntimeError
            Preflight, build, process launch, or health verification fails.
        """
        existing = self._read_state(required=False)
        if existing is not None:
            if self._process_matches(existing):
                self.stdout.write(
                    f"control console already running at {existing.url}\n"
                )
                return existing
            if self._process_exists(existing.pid):
                raise ControlConsoleRuntimeError(
                    "control-console state points to a different live process"
                )
            self.state_path.unlink(missing_ok=True)

        config_path = self.repository_root / _DEFAULT_CONFIG
        validated_workspace = self._validated_workspace_payload(config_path)
        host, port = _read_loopback_address(config_path)
        url = f"http://{host}:{port}"
        if _project_endpoint_ready(url):
            message = (
                "control console is already listening without managed state: "
                f"{url}"
            )
            raise ControlConsoleRuntimeError(message)

        npm = shutil.which("npm", path=self.environ.get("PATH"))
        node = shutil.which("node", path=self.environ.get("PATH"))
        if npm is None:
            raise ControlConsoleRuntimeError("npm is unavailable on PATH")
        if node is None:
            raise ControlConsoleRuntimeError("node is unavailable on PATH")
        if not (self.repository_root / "typescript/node_modules").is_dir():
            raise ControlConsoleRuntimeError(
                "TypeScript dependencies are unavailable; "
                "install them explicitly"
            )

        build = subprocess.run(
            [npm, "--prefix", "typescript", "run", "build"],
            cwd=self.repository_root,
            env=self.environ,
            stdin=subprocess.DEVNULL,
            check=False,
        )
        if build.returncode != 0:
            raise ControlConsoleRuntimeError("control-console build failed")

        peer_module = self.repository_root / _PEER_MODULE
        if not peer_module.is_file():
            raise ControlConsoleRuntimeError(
                "control-console build did not produce the Pi peer module"
            )
        self.runtime_directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        token = uuid.uuid4().hex
        with self.log_path.open("wb", buffering=0) as log:
            process = subprocess.Popen(
                [
                    sys.executable,
                    "-m",
                    "projectkoios.bootstrap.console.server",
                    "--config",
                    str(config_path),
                    "--validated-workspace",
                    validated_workspace,
                    "--runtime-token",
                    token,
                ],
                cwd=self.repository_root,
                env=self.environ,
                stdin=subprocess.DEVNULL,
                stdout=log,
                stderr=subprocess.STDOUT,
                start_new_session=True,
            )
        identity = ControlConsoleProcess(
            pid=process.pid,
            token=token,
            repository_root=self.repository_root,
            url=url,
        )
        self._write_state(identity)
        if not self._wait_until_ready(identity):
            if process.poll() is None:
                self._terminate(identity)
            try:
                process.wait(timeout=5.0)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5.0)
            self.state_path.unlink(missing_ok=True)
            raise ControlConsoleRuntimeError(
                f"control console did not become ready; inspect {self.log_path}"
            )
        self.stdout.write(f"control console started at {url}\n")
        self.stdout.write(f"log: {self.log_path}\n")
        return identity

    def _validated_workspace_payload(self, config_path: Path) -> str:
        """Revalidate and serialize the exact scope transferred to Node."""
        try:
            current = RepositoryWorkspaceConfiguration.load(
                config_path=config_path,
                environ=self.environ,
            )
        except RepositoryWorkspaceError as error:
            raise ControlConsoleRuntimeError(
                "repository workspace changed after preflight"
            ) from error
        if current != self.workspace:
            raise ControlConsoleRuntimeError(
                "repository workspace changed after preflight"
            )
        return json.dumps(
            self.workspace.validated_mapping(),
            sort_keys=True,
            separators=(",", ":"),
        )

    def stop(self) -> None:
        """Stop the managed console without killing an unrelated process.

        Raises
        ------
        ControlConsoleRuntimeError
            Runtime state is malformed, identifies another process, or the
            managed process does not stop after the bounded wait.
        """
        identity = self._read_state(required=False)
        if identity is None:
            self.stdout.write("control console is not running\n")
            return
        if identity.repository_root != self.repository_root:
            raise ControlConsoleRuntimeError(
                "control-console state belongs to another repository"
            )
        if not self._process_exists(identity.pid):
            self.state_path.unlink(missing_ok=True)
            self.stdout.write("removed stale control-console state\n")
            return
        if not self._process_matches(identity):
            raise ControlConsoleRuntimeError(
                "refusing to stop a process that does not match managed state"
            )
        self._terminate(identity)
        if self._process_exists(identity.pid) and not self._process_is_zombie(
            identity.pid
        ):
            raise ControlConsoleRuntimeError(
                "control console did not stop after the bounded wait"
            )
        self.state_path.unlink(missing_ok=True)
        self.stdout.write("control console stopped\n")

    def _read_state(self, *, required: bool) -> ControlConsoleProcess | None:
        if not self.state_path.exists():
            if required:
                raise ControlConsoleRuntimeError(
                    "control-console runtime state is unavailable"
                )
            return None
        try:
            return ControlConsoleProcess.from_json(self.state_path.read_text())
        except OSError as error:
            raise ControlConsoleRuntimeError(
                "could not read control-console runtime state"
            ) from error

    def _write_state(self, identity: ControlConsoleProcess) -> None:
        temporary = self.state_path.with_suffix(".tmp")
        temporary.write_text(identity.to_json())
        temporary.chmod(0o600)
        temporary.replace(self.state_path)

    def _wait_until_ready(self, identity: ControlConsoleProcess) -> bool:
        for _ in range(80):
            if not self._process_exists(identity.pid):
                return False
            if _project_endpoint_ready(identity.url):
                return True
            time.sleep(0.125)
        return False

    def _terminate(self, identity: ControlConsoleProcess) -> None:
        try:
            os.kill(identity.pid, signal.SIGTERM)
        except ProcessLookupError:
            return
        except PermissionError as error:
            raise ControlConsoleRuntimeError(
                "control console could not receive graceful shutdown"
            ) from error
        if self._wait_for_process_exit(identity.pid, _GRACEFUL_STOP_SECONDS):
            return
        if not self._process_matches(identity):
            raise ControlConsoleRuntimeError(
                "refusing to force-stop a process that changed identity"
            )
        try:
            process_group = os.getpgid(identity.pid)
        except ProcessLookupError:
            return
        if process_group != identity.pid:
            raise ControlConsoleRuntimeError(
                "managed process does not own its isolated process group"
            )
        try:
            os.killpg(process_group, signal.SIGKILL)
        except ProcessLookupError:
            return
        except PermissionError as error:
            raise ControlConsoleRuntimeError(
                "control console could not receive forced shutdown"
            ) from error
        if not self._wait_for_process_exit(identity.pid, _FORCE_STOP_SECONDS):
            raise ControlConsoleRuntimeError(
                "control console survived forced shutdown"
            )

    def _wait_for_process_exit(self, pid: int, timeout_seconds: float) -> bool:
        deadline = time.monotonic() + timeout_seconds
        while self._process_exists(pid):
            if self._process_is_zombie(pid):
                # Runtime smoke remains the server's parent, so reap that child
                # before the later PID-existence assertion observes the zombie.
                self._reap_child_process(pid)
                return True
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                return False
            time.sleep(min(_STOP_POLL_SECONDS, remaining))
        return True

    @staticmethod
    def _reap_child_process(pid: int) -> None:
        try:
            os.waitpid(pid, os.WNOHANG)
        except ChildProcessError, ProcessLookupError:
            # A later CLI invocation is not the process parent; its init system
            # owns reaping while zombie state still counts as exited.
            return

    def _process_is_zombie(self, pid: int) -> bool:
        ps = shutil.which("ps", path=self.environ.get("PATH"))
        if ps is None:
            return False
        result = subprocess.run(
            [ps, "-p", str(pid), "-o", "state="],
            capture_output=True,
            text=True,
            check=False,
        )
        return result.returncode == 0 and result.stdout.strip().startswith("Z")

    def _process_matches(self, identity: ControlConsoleProcess) -> bool:
        if not self._process_exists(identity.pid):
            return False
        ps = shutil.which("ps", path=self.environ.get("PATH"))
        if ps is None:
            return False
        result = subprocess.run(
            [ps, "-p", str(identity.pid), "-o", "command="],
            capture_output=True,
            text=True,
            check=False,
        )
        return result.returncode == 0 and identity.token in result.stdout

    @staticmethod
    def _process_exists(pid: int) -> bool:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return False
        except PermissionError:
            return True
        return True


def _read_loopback_address(config_path: Path) -> tuple[str, int]:
    try:
        payload = json.loads(config_path.read_text())
        server = payload["server"]
        host = server["host"]
        port = server["port"]
    except (OSError, json.JSONDecodeError, KeyError, TypeError) as error:
        raise ControlConsoleRuntimeError(
            "control-console configuration is invalid"
        ) from error
    if host != "127.0.0.1" or type(port) is not int or not 1 <= port <= 65535:
        raise ControlConsoleRuntimeError(
            "control console must use an explicit IPv4 loopback port"
        )
    return host, port


def _project_endpoint_ready(url: str) -> bool:
    try:
        with urllib.request.urlopen(
            f"{url}/api/project", timeout=0.25
        ) as response:
            if response.status != 200:
                return False
            payload = json.load(response)
    except OSError, urllib.error.URLError, json.JSONDecodeError:
        return False
    return (
        isinstance(payload, dict) and payload.get("schema") == _PROJECT_SCHEMA
    )


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="projectkoios-bootstrap")
    commands = parser.add_subparsers(dest="domain", required=True)
    console = commands.add_parser(
        "console", help="manage the local control console"
    )
    actions = console.add_subparsers(dest="action", required=True)
    actions.add_parser("start", help="build and start the console")
    actions.add_parser("stop", help="stop the managed console")
    return parser


def main(arguments: Sequence[str] | None = None) -> int:
    """Run the Project Koios Bootstrap command-line interface.

    Parameters
    ----------
    arguments
        Optional command arguments excluding the executable name.

    Returns
    -------
    int
        Zero on success or a bounded nonzero status on failure.
    """
    parsed = _parser().parse_args(arguments)
    try:
        runtime = ControlConsoleRuntime.from_cwd(Path.cwd())
        if parsed.domain == "console" and parsed.action == "start":
            runtime.start()
        elif parsed.domain == "console" and parsed.action == "stop":
            runtime.stop()
        else:  # pragma: no cover - argparse owns this boundary
            raise ControlConsoleRuntimeError("unsupported command")
    except ControlConsoleRuntimeError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
