"""Process-facing adapter for exact task-context derivation."""

from __future__ import annotations

import argparse
import os
import sys
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path, PurePosixPath

from projectkoios.bootstrap.bridge.stdio import (
    BridgeCommand,
    BridgeError,
    BridgeProcess,
)
from projectkoios.bootstrap.harness.task.context import (
    TaskContextDocument,
    TaskContextError,
    TaskContextEvidence,
    TaskContextRequest,
    canonical_task_context_bytes,
    compose_task_context,
)

TaskContextResolver = Callable[[TaskContextRequest], TaskContextDocument]


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="task-context",
        description=(
            "derive a fail-closed task pointer from linked worktrees, "
            "docs/tasks records, and live pi-intercom sessions"
        ),
    )
    parser.add_argument("--repository-root", type=Path, required=True)
    parser.add_argument("--worktree", type=Path)
    parser.add_argument("--task-path", type=PurePosixPath)
    parser.add_argument("--owner")
    parser.add_argument("--session")
    artifact = parser.add_mutually_exclusive_group()
    artifact.add_argument("--artifact-root", type=Path)
    artifact.add_argument("--no-artifact-root", action="store_true")
    parser.add_argument("--require-verified", action="store_true")
    return parser


class TaskContextCommand:
    """Parse, collect evidence through the bridge, compose, and render."""

    def __init__(self, resolver: TaskContextResolver | None = None) -> None:
        self._resolver = resolver or self._resolve_through_bridge

    def run(self, argv: Sequence[str] | None = None) -> int:
        """Execute the task-context command."""
        arguments = _parser().parse_args(argv)
        try:
            repository_root = _resolved(
                arguments.repository_root, "repository root"
            )
            worktree = _resolved_optional(arguments.worktree, "worktree")
            artifact_root = _resolved_optional(
                arguments.artifact_root, "artifact root"
            )
            request = TaskContextRequest(
                repository_root=repository_root,
                worktree=worktree,
                task_path=(
                    arguments.task_path.as_posix()
                    if arguments.task_path is not None
                    else None
                ),
                owner=arguments.owner,
                session_name=arguments.session,
                artifact_root=artifact_root,
                artifact_root_not_applicable=arguments.no_artifact_root,
                require_verified=arguments.require_verified,
            )
            result = self._resolver(request)
        except (BridgeError, OSError, TaskContextError) as error:
            exit_code = (
                error.exit_code if isinstance(error, TaskContextError) else 2
            )
            print(f"error: {error}", file=sys.stderr)
            return exit_code
        sys.stdout.buffer.write(canonical_task_context_bytes(result))
        return 0

    @staticmethod
    def _resolve_through_bridge(
        request: TaskContextRequest,
    ) -> TaskContextDocument:
        environment = dict(os.environ)
        command = _bridge_command(environment)
        composed: list[TaskContextDocument] = []
        composition_errors: list[TaskContextError] = []
        callback_results: list[Mapping[str, object]] = []

        def compose(params: object) -> Mapping[str, object]:
            if callback_results:
                raise TaskContextError(
                    "bridge requested task-context composition more than once"
                )
            try:
                document = _compose_bridge_request(params, request)
            except TaskContextError as error:
                composition_errors.append(error)
                result: Mapping[str, object] = {
                    "error": {
                        "exitCode": error.exit_code,
                        "message": str(error),
                    },
                    "ok": False,
                }
            else:
                composed.append(document)
                result = {
                    "document": dict(document.to_dict()),
                    "ok": True,
                }
            callback_results.append(result)
            return result

        try:
            with BridgeProcess(
                command,
                environment=environment,
                handlers={"taskContext.compose": compose},
            ) as bridge:
                bridge.initialize(
                    local_capabilities=("taskContext.compose",),
                    required_capabilities=("taskContext.resolve",),
                )
                response = bridge.request(
                    "taskContext.resolve",
                    {
                        "repositoryRoot": request.repository_root,
                        "request": dict(request.to_dict()),
                    },
                    timeout_seconds=60.0,
                )
        except FileNotFoundError as error:
            raise BridgeError(
                f"bridge executable is unavailable: {error}"
            ) from error
        if len(callback_results) != 1 or not isinstance(response, Mapping):
            raise BridgeError(
                "bridge did not complete task-context composition"
            )
        if dict(response) != dict(callback_results[0]):
            raise BridgeError("bridge altered the composition response")
        if composition_errors:
            raise composition_errors[0]
        if len(composed) != 1:
            raise BridgeError("bridge returned no composed task context")
        return composed[0]


def _compose_bridge_request(
    params: object,
    expected_request: TaskContextRequest,
) -> TaskContextDocument:
    """Expose pure Python composition to a TypeScript-initiated request."""
    if not isinstance(params, Mapping):
        raise TaskContextError(
            "taskContext.compose parameters must be an object"
        )
    request_value = params.get("request")
    evidence_value = params.get("evidence")
    if not isinstance(request_value, Mapping):
        raise TaskContextError("taskContext.compose request is invalid")
    try:
        request = TaskContextRequest.from_dict(request_value)  # type: ignore[arg-type]
    except (TypeError, ValueError) as error:
        raise TaskContextError(
            f"taskContext.compose request is invalid: {error}"
        ) from error
    if request != expected_request:
        raise TaskContextError("taskContext.compose request changed in transit")
    evidence = TaskContextEvidence.from_bridge(evidence_value)
    return compose_task_context(request, evidence)


def _bridge_command(environment: Mapping[str, str]) -> BridgeCommand:
    explicit = environment.get("PROJECTKOIOS_TASK_CONTEXT_BRIDGE")
    if explicit is not None:
        path = Path(explicit).expanduser()
        if not path.is_absolute() or not path.is_file():
            raise BridgeError(
                "PROJECTKOIOS_TASK_CONTEXT_BRIDGE must name an absolute file"
            )
        return BridgeCommand((str(path),))

    repository_root = Path(__file__).resolve().parents[5]
    tsx = repository_root / "typescript" / "node_modules" / ".bin" / "tsx"
    peer = (
        repository_root
        / "typescript"
        / "src"
        / "projectkoios"
        / "bootstrap"
        / "bridge"
        / "task-context-peer.ts"
    )
    if not tsx.is_file() or not peer.is_file():
        raise BridgeError(
            "task-context bridge is unavailable; run npm install under "
            "typescript or set PROJECTKOIOS_TASK_CONTEXT_BRIDGE"
        )
    return BridgeCommand((str(tsx), str(peer)))


def _resolved(path: Path, label: str) -> str:
    try:
        return str(path.expanduser().resolve(strict=True))
    except OSError as error:
        raise TaskContextError(
            f"{label} could not be resolved: {error}"
        ) from error


def _resolved_optional(path: Path | None, label: str) -> str | None:
    return None if path is None else _resolved(path, label)


def main(argv: Sequence[str] | None = None) -> int:
    """Execute the task-context command."""
    return TaskContextCommand().run(argv)


if __name__ == "__main__":
    raise SystemExit(main())
