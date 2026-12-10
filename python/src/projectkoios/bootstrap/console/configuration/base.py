"""Shared constants and validation helpers for console configuration models."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Final, cast

from projectkoios.json_schema import (
    JSON_SCHEMA_CONSTRAINTS,
    JSON_SCHEMA_ITEM_CONSTRAINTS,
)

CONTROL_CONSOLE_CONFIGURATION_SCHEMA: Final = (
    "projectkoios.bootstrap.control-console-configuration:1"
)
CONTROL_CONSOLE_CONFIGURATION_SCHEMA_ID: Final = (
    "https://projectkoios.com/specs/json/data-objects/bootstrap/"
    "control-console-configuration/schema/v1/schema.json"
)
CONTROL_CONSOLE_PEER_CONFIGURATION_SCHEMA: Final = (
    "projectkoios.bootstrap.control-console-peer-configuration:1"
)
CONTROL_CONSOLE_PEER_CONFIGURATION_SCHEMA_ID: Final = (
    "https://projectkoios.com/specs/json/data-objects/bootstrap/"
    "control-console-peer-configuration/schema/v1/schema.json"
)
CONTROL_CONSOLE_CONFIGURATION_VERSION: Final = "1.0.0"
SUPPORTED_REPOSITORY_TOOL_NAMES: Final = (
    "projectkoios_workspace",
    "projectkoios_read_file",
    "projectkoios_search",
    "projectkoios_edit_file",
    "projectkoios_write_file",
    "projectkoios_git_status",
    "projectkoios_git_diff",
)
SUPPORTED_REPOSITORY_TOOL_NAME_SET: Final = frozenset(
    SUPPORTED_REPOSITORY_TOOL_NAMES
)
PATH_PATTERN: Final = r"^(?!/)(?!.*(?:^|/)\.\.?/)(?!.*\\)[^\u0000-\u001f]+$"
PATH_NAME_PATTERN: Final = r"^(?!\.?\.?$)[^/\\\u0000-\u001f]+$"
SUFFIX_PATTERN: Final = r"^\.[^/\\\u0000-\u001f]+$"
TOOL_NAME_PATTERN: Final = r"^[a-z][a-z0-9_]{0,63}$"


class ControlConsoleConfigurationError(ValueError):
    """Report invalid control-console application configuration."""


def metadata(
    constraints: dict[str, object],
    *,
    item_constraints: dict[str, object] | None = None,
) -> dict[str, object]:
    result: dict[str, object] = {JSON_SCHEMA_CONSTRAINTS: constraints}
    if item_constraints is not None:
        result[JSON_SCHEMA_ITEM_CONSTRAINTS] = item_constraints
    return result


def bounded_text(value: object, *, name: str, maximum: int) -> str:
    if (
        type(value) is not str
        or not value
        or value != value.strip()
        or len(value) > maximum
        or any(ord(character) < 32 for character in value)
    ):
        raise ControlConsoleConfigurationError(
            f"{name} must be bounded nonempty text"
        )
    return value


def bounded_integer(
    value: object,
    *,
    name: str,
    minimum: int,
    maximum: int,
) -> int:
    if type(value) is not int or not minimum <= value <= maximum:
        raise ControlConsoleConfigurationError(f"{name} is outside its bounds")
    return value


def bounded_number(
    value: object,
    *,
    name: str,
    minimum: float,
    maximum: float,
) -> float:
    if type(value) not in {int, float}:
        raise ControlConsoleConfigurationError(f"{name} is outside its bounds")
    result = float(cast(int | float, value))
    if not minimum <= result <= maximum:
        raise ControlConsoleConfigurationError(f"{name} is outside its bounds")
    return result


def bounded_text_tuple(
    values: object,
    *,
    name: str,
    pattern: re.Pattern[str] | None = None,
    allow_empty: bool = True,
) -> tuple[str, ...]:
    if type(values) is not tuple or (not allow_empty and not values):
        raise ControlConsoleConfigurationError(f"{name} must be bounded text")
    if len(values) > 1_000:
        raise ControlConsoleConfigurationError(f"{name} must be bounded text")
    result: list[str] = []
    for value in values:
        normalized = bounded_text(value, name=name, maximum=1_024)
        if pattern is not None and pattern.fullmatch(normalized) is None:
            raise ControlConsoleConfigurationError(f"{name} is invalid")
        if normalized in result:
            raise ControlConsoleConfigurationError(
                f"{name} must not contain duplicates"
            )
        result.append(normalized)
    return tuple(result)


def relative_path(value: str, label: str) -> Path:
    path = Path(value)
    if path.is_absolute() or ".." in path.parts or not path.parts:
        raise ControlConsoleConfigurationError(
            f"{label} must be a contained relative path"
        )
    return path
