"""Exact-revision binding to the mothership-owned Task family."""

from __future__ import annotations

import json
from importlib.metadata import PackageNotFoundError, distribution
from typing import Final

from projectkoios.tasks import (
    ArchitectureTask,
    DevelopmentTask,
    ImplementationTask,
    Task,
)
from projectkoios.tasks.docs.index import TasksDocumentIndex

from projectkoios.bootstrap.adapters.base import Binding

MOTHERSHIP_REPOSITORY_URL: Final = "https://github.com/eragasa/projectkoios.git"
MOTHERSHIP_TASK_FAMILY_REVISION: Final = (
    "bdf34889f26b8b71f4855f1f99c9b281361f855e"
)
MOTHERSHIP_TASK_COMPATIBILITY_CONTRACT: Final = (
    "projectkoios.tasks.development-task-wire@0"
)


class MothershipTaskFamilyBindingError(RuntimeError):
    """Report an unavailable or incorrectly pinned mothership dependency."""


class MothershipTaskFamilyBinding(Binding):
    """Delegate Task semantics to one exact installed mothership revision.

    Construction verifies the PEP 610 direct-URL record for the installed
    ``projectkoios`` distribution. The binding then exposes only canonical
    mothership classes and reconstruction behavior; it defines no Bootstrap
    Task model, schema, validator, renderer, fixture, or compatibility logic.
    """

    __slots__ = ()

    def __init__(self) -> None:
        """Require the installed dependency to match the reviewed Git pin."""
        self._require_installed_revision()

    @property
    def revision(self) -> str:
        """Return the exact reviewed mothership Git revision."""
        return MOTHERSHIP_TASK_FAMILY_REVISION

    @property
    def compatibility_contract(self) -> str:
        """Return the reviewed unchanged-wire compatibility identity."""
        return MOTHERSHIP_TASK_COMPATIBILITY_CONTRACT

    @property
    def task_types(
        self,
    ) -> tuple[
        type[Task],
        type[DevelopmentTask],
        type[ArchitectureTask],
        type[ImplementationTask],
    ]:
        """Return canonical mothership Task-family class identities."""
        return (
            Task,
            DevelopmentTask,
            ArchitectureTask,
            ImplementationTask,
        )

    def document_from_json(self, *, source: bytes) -> TasksDocumentIndex:
        """Reconstruct one Task document through mothership semantics.

        Parameters
        ----------
        source
            Canonical JSON bytes for one Tasks document.

        Returns
        -------
        TasksDocumentIndex
            Canonical mothership domain value.
        """
        return TasksDocumentIndex.from_json(source)

    @staticmethod
    def _require_installed_revision() -> None:
        try:
            metadata = distribution("projectkoios")
        except PackageNotFoundError as error:
            raise MothershipTaskFamilyBindingError(
                "projectkoios distribution is not installed"
            ) from error
        direct_url_text = metadata.read_text("direct_url.json")
        if direct_url_text is None:
            raise MothershipTaskFamilyBindingError(
                "projectkoios installation lacks direct_url.json"
            )
        try:
            direct_url = json.loads(direct_url_text)
        except json.JSONDecodeError as error:
            raise MothershipTaskFamilyBindingError(
                "projectkoios direct_url.json is invalid"
            ) from error
        if type(direct_url) is not dict:
            raise MothershipTaskFamilyBindingError(
                "projectkoios direct URL must be a mapping"
            )
        vcs_info = direct_url.get("vcs_info")
        if type(vcs_info) is not dict:
            raise MothershipTaskFamilyBindingError(
                "projectkoios direct URL lacks Git metadata"
            )
        if direct_url.get("url") != MOTHERSHIP_REPOSITORY_URL:
            raise MothershipTaskFamilyBindingError(
                "projectkoios repository URL does not match the reviewed pin"
            )
        if vcs_info.get("vcs") != "git":
            raise MothershipTaskFamilyBindingError(
                "projectkoios dependency is not a Git installation"
            )
        if (
            vcs_info.get("requested_revision")
            != MOTHERSHIP_TASK_FAMILY_REVISION
            or vcs_info.get("commit_id") != MOTHERSHIP_TASK_FAMILY_REVISION
        ):
            raise MothershipTaskFamilyBindingError(
                "projectkoios Git revision does not match the reviewed pin"
            )


__all__ = [
    "MOTHERSHIP_REPOSITORY_URL",
    "MOTHERSHIP_TASK_COMPATIBILITY_CONTRACT",
    "MOTHERSHIP_TASK_FAMILY_REVISION",
    "MothershipTaskFamilyBinding",
    "MothershipTaskFamilyBindingError",
]
