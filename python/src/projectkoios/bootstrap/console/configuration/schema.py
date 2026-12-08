"""Generated JSON Schema artifacts for control-console configuration models."""

from __future__ import annotations

import json
from typing import cast

from projectkoios.bootstrap.console.configuration.application import (
    ControlConsolePeerTransportConfiguration,
    ControlConsoleSourceConfiguration,
)
from projectkoios.bootstrap.console.configuration.base import (
    CONTROL_CONSOLE_CONFIGURATION_SCHEMA_ID,
    CONTROL_CONSOLE_CONFIGURATION_VERSION,
    CONTROL_CONSOLE_PEER_CONFIGURATION_SCHEMA_ID,
)
from projectkoios.docs.validator import JsonObject
from projectkoios.json_schema import (
    DataObjectSchemaGenerationRequest,
    DataObjectSchemaGenerator,
)


def control_console_configuration_schema_bytes() -> bytes:
    return (
        DataObjectSchemaGenerator()
        .action(
            request=DataObjectSchemaGenerationRequest(
                model_type=ControlConsoleSourceConfiguration,
                schema_id=CONTROL_CONSOLE_CONFIGURATION_SCHEMA_ID,
                schema_version=CONTROL_CONSOLE_CONFIGURATION_VERSION,
                title="Project Koios Bootstrap control-console configuration",
                description=(
                    "Nested model-first configuration for one Bootstrap "
                    "console instance."
                ),
            )
        )
        .schema_bytes
    )


def control_console_configuration_schema() -> JsonObject:
    return cast(
        JsonObject,
        json.loads(control_console_configuration_schema_bytes()),
    )


def control_console_peer_configuration_schema_bytes() -> bytes:
    return (
        DataObjectSchemaGenerator()
        .action(
            request=DataObjectSchemaGenerationRequest(
                model_type=ControlConsolePeerTransportConfiguration,
                schema_id=CONTROL_CONSOLE_PEER_CONFIGURATION_SCHEMA_ID,
                schema_version=CONTROL_CONSOLE_CONFIGURATION_VERSION,
                title=(
                    "Project Koios Bootstrap control-console peer configuration"
                ),
                description=(
                    "Python-generated transport configuration consumed by the "
                    "TypeScript Pi peer."
                ),
            )
        )
        .schema_bytes
    )


def control_console_peer_configuration_schema() -> JsonObject:
    return cast(
        JsonObject,
        json.loads(control_console_peer_configuration_schema_bytes()),
    )
