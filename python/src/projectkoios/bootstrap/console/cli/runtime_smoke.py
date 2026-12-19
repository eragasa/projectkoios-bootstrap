"""Verify the installed control-console lifecycle without a provider prompt."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import time
import urllib.request
from pathlib import Path
from typing import Final, cast

from projectkoios.bootstrap.console.runtime import ControlConsoleRuntime

JsonObject = dict[str, object]
_REPOSITORY_ROOT: Final = Path(__file__).resolve().parents[6]
_NODE_MODULES: Final = _REPOSITORY_ROOT / "typescript/node_modules"
_EVIDENCE_SCHEMA: Final = (
    "projectkoios.bootstrap.control-console-runtime-smoke:1"
)


class ControlConsoleRuntimeSmoke:
    """Run the production process controller against one disposable clone."""

    def __init__(self, repository_root: Path) -> None:
        self.repository_root = repository_root.resolve(strict=True)

    def run(self) -> JsonObject:
        git = shutil.which("git")
        if git is None:
            raise RuntimeError("git is unavailable")
        if not _NODE_MODULES.is_dir():
            raise RuntimeError("TypeScript dependencies are unavailable")
        with tempfile.TemporaryDirectory(
            prefix="projectkoios-bootstrap-runtime-smoke-"
        ) as temporary_directory:
            root = Path(temporary_directory)
            fixture = root / "repository"
            self._clone(git, fixture)
            (fixture / "typescript/node_modules").symlink_to(
                _NODE_MODULES, target_is_directory=True
            )
            agent_root = root / "pi-agent"
            agent_root.mkdir()
            environment = {
                **os.environ,
                "HOME": str(root / "home"),
                "PI_CODING_AGENT_DIR": str(agent_root),
                "PYTHONPATH": str(self.repository_root / "python/src"),
            }
            runtime = ControlConsoleRuntime(fixture, environ=environment)
            session_id = self._seed_session(
                cwd=runtime.workspace.worktree.root,
                session_directory=runtime.workspace.pi_session_directory,
                environment=environment,
            )
            first = runtime.start()
            try:
                project = self._request(f"{first.url}/api/project", "GET", None)
                if (
                    project.get("schema")
                    != "projectkoios.control.task-project:2"
                ):
                    raise RuntimeError("production project endpoint is invalid")
                self._require_listed(first.url, session_id)
                resumed = self._request(
                    f"{first.url}/api/pi/session",
                    "POST",
                    {"action": "resume", "sessionId": session_id},
                )
                if self._active_session_id(resumed) != session_id:
                    raise RuntimeError("Pi session resume changed identity")
            finally:
                runtime.stop()
            self._require_stopped(runtime, first.pid)

            restarted = ControlConsoleRuntime(fixture, environ=environment)
            second = restarted.start()
            try:
                self._require_listed(second.url, session_id)
                resumed = self._request(
                    f"{second.url}/api/pi/session",
                    "POST",
                    {"action": "resume", "sessionId": session_id},
                )
                if self._active_session_id(resumed) != session_id:
                    raise RuntimeError("Pi session resume changed identity")
            finally:
                restarted.stop()
            self._require_stopped(restarted, second.pid)
            return {
                "schema": _EVIDENCE_SCHEMA,
                "outcome": "passed",
                "sourceHead": self._head(git, self.repository_root),
                "fixtureHead": self._head(git, fixture),
                "sessionId": session_id,
                "providerPrompted": False,
                "sessionCreatedBy": "Pi SessionManager",
            }

    def _seed_session(
        self,
        *,
        cwd: Path,
        session_directory: Path,
        environment: dict[str, str],
    ) -> str:
        node = shutil.which("node", path=environment.get("PATH"))
        if node is None:
            raise RuntimeError("node is unavailable")
        script = """
import { SessionManager } from "@earendil-works/pi-coding-agent";
const manager = SessionManager.create(process.argv[1], process.argv[2]);
manager.appendSessionInfo("Project Koios control console");
manager.appendMessage({
  role: "user",
  content: "Runtime smoke fixture",
  timestamp: 1,
});
process.stdout.write(manager.getSessionId());
"""
        result = subprocess.run(
            [
                node,
                "--input-type=module",
                "--eval",
                script,
                str(cwd),
                str(session_directory),
            ],
            cwd=self.repository_root / "typescript",
            env=environment,
            check=True,
            capture_output=True,
            text=True,
        )
        session_id = result.stdout.strip()
        if not session_id:
            raise RuntimeError("Pi SessionManager returned no session id")
        return session_id

    def _require_listed(self, url: str, session_id: str) -> None:
        listed = self._request(f"{url}/api/pi/session", "GET", None)
        available = listed.get("available")
        if not isinstance(available, list) or not any(
            isinstance(item, dict) and item.get("id") == session_id
            for item in available
        ):
            raise RuntimeError("persisted Pi session was not listed")

    def _clone(self, git: str, destination: Path) -> None:
        subprocess.run(
            [
                git,
                "clone",
                "--quiet",
                "--no-hardlinks",
                str(self.repository_root),
                str(destination),
            ],
            check=True,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
        )
        if self._head(git, self.repository_root) != self._head(
            git, destination
        ):
            raise RuntimeError("runtime-smoke clone does not match source HEAD")

    def _head(self, git: str, repository: Path) -> str:
        return subprocess.run(
            [git, "-C", str(repository), "rev-parse", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()

    def _request(
        self, url: str, method: str, body: JsonObject | None
    ) -> JsonObject:
        data = None if body is None else json.dumps(body).encode("utf-8")
        request = urllib.request.Request(
            url,
            data=data,
            method=method,
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(request, timeout=10) as response:
            value = json.load(response)
        if not isinstance(value, dict):
            raise RuntimeError("control-console response is not an object")
        return cast(JsonObject, value)

    def _active_session_id(self, snapshot: JsonObject) -> str:
        active = snapshot.get("active")
        if not isinstance(active, dict) or not isinstance(
            active.get("id"), str
        ):
            raise RuntimeError("control console has no active Pi session")
        return cast(str, active["id"])

    def _require_stopped(
        self, runtime: ControlConsoleRuntime, pid: int
    ) -> None:
        if runtime.state_path.exists():
            raise RuntimeError("runtime state survived console stop")
        for _ in range(50):
            try:
                os.kill(pid, 0)
            except ProcessLookupError:
                return
            except PermissionError as error:
                raise RuntimeError(
                    "cannot verify stopped console process"
                ) from error
            time.sleep(0.1)
        raise RuntimeError("control-console process survived stop")


def main() -> int:
    evidence = ControlConsoleRuntimeSmoke(_REPOSITORY_ROOT).run()
    print(json.dumps(evidence, sort_keys=True, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
