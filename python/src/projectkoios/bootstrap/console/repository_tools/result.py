"""Bounded serialization for successful Pi repository-tool results."""

from __future__ import annotations

import json
from collections.abc import Mapping

from projectkoios.bootstrap.console.config import PiToolResultConfiguration
from projectkoios.bootstrap.console.repository_tools.base import (
    JsonObject,
    PiToolError,
)


class PiToolResultEncoder:
    """Build one bounded versioned Pi tool-result projection."""

    def __init__(self, configuration: PiToolResultConfiguration) -> None:
        if not isinstance(configuration, PiToolResultConfiguration):
            raise TypeError("configuration must be PiToolResultConfiguration")
        self._configuration = configuration

    def encode(self, action: str, data: Mapping[str, object]) -> JsonObject:
        value: JsonObject = {
            "schema": "projectkoios.control.pi-tool-result:1",
            "action": action,
            "data": dict(data),
        }
        text = json.dumps(
            value,
            ensure_ascii=False,
            allow_nan=False,
            separators=(",", ":"),
        )
        if len(text) > self._configuration.max_characters:
            raise PiToolError("Pi tool result exceeds its configured limit")
        return {
            "content": [{"type": "text", "text": text}],
            "details": value,
            "isError": False,
        }


__all__ = ["PiToolResultEncoder"]
