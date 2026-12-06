"""Compatibility imports for task-context composition and its CLI adapter."""

from projectkoios.bootstrap.cli.adapter import TaskContextCommand, main
from projectkoios.bootstrap.harness.task.context import (
    TaskContextDocument,
    TaskContextError,
    TaskContextEvidence,
    TaskContextRequest,
    canonical_task_context_bytes,
    compose_task_context,
)

__all__ = [
    "TaskContextCommand",
    "TaskContextDocument",
    "TaskContextError",
    "TaskContextEvidence",
    "TaskContextRequest",
    "canonical_task_context_bytes",
    "compose_task_context",
    "main",
]
