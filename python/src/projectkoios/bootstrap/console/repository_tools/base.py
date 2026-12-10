"""Nominal Python callback boundary for contained repository tools."""

from __future__ import annotations

import threading
from abc import ABC, abstractmethod

JsonObject = dict[str, object]


class PiToolError(RuntimeError):
    """Report a bounded path-free Pi repository-tool failure."""


class PiToolApplication(ABC):
    """Define the Python-owned effect boundary for Pi proxy tools."""

    @abstractmethod
    def tool_names(self) -> tuple[str, ...]:
        """Return the exact TypeScript proxy definitions enabled by Python."""

    @abstractmethod
    def invoke(
        self,
        *,
        name: str,
        tool_call_id: str,
        arguments: JsonObject,
        cancelled: threading.Event,
    ) -> JsonObject:
        """Execute one bounded callback and return a Pi tool result."""

    @abstractmethod
    def close(self) -> None:
        """Release disposable process-local and operating-system resources."""


__all__ = ["JsonObject", "PiToolApplication", "PiToolError"]
