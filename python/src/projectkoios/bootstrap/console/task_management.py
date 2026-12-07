"""Python-owned task-management application for the control console."""

from __future__ import annotations

import hashlib
import json
import os
import secrets
import stat
import tempfile
import threading
from abc import ABC, abstractmethod
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Final, cast

import jsonschema  # type: ignore[import-untyped]
from projectkoios.bootstrap.console.workspace import RepositoryWorkspaceContext
from projectkoios.bootstrap.integrations.git.client import (
    GitClient,
    GitCommandError,
    decode,
)
from projectkoios.docs.configuration import (
    DocumentFamily,
    DocumentFamilyConfiguration,
    DocumentFamilyName,
)
from projectkoios.docs.validator import JsonDocumentValidator, JsonObject
from projectkoios.tasks.docs.index import (
    DevelopmentTask,
    TaskDecompositionEdge,
    TaskDependencyEdge,
    TasksDocumentIndex,
    TaskSourceMaterial,
)
from projectkoios.tasks.docs.renderer import TasksDocumentRenderer
from projectkoios.tasks.docs.validator import (
    TasksDocumentValidator,
    ValidatedTasksDocument,
)

_TASK_PROJECT_SCHEMA: Final = "projectkoios.control.task-project:2"
_TASK_SNAPSHOT_SCHEMA: Final = "projectkoios.control.task:2"
_TASK_EDIT_SCHEMA: Final = "projectkoios.control.task-edit:1"
_TASK_EDIT_RESULT_SCHEMA: Final = "projectkoios.control.task-edit-result:1"
_TASK_GIT_REVIEW_SCHEMA: Final = "projectkoios.control.task-git-review:1"
_CONFIGURATION_SCHEMA = Path("schema/v0/schema.json")
_DIGEST_LENGTH: Final = 64
_EDIT_FIELDS: Final = frozenset(
    {
        "title",
        "objective",
        "inputs",
        "outputs",
        "changes",
        "acceptance",
        "nonGoals",
        "value",
        "estimatedSize",
        "sourceBindings",
    }
)


class TaskManagementError(RuntimeError):
    """Report a bounded task-management application failure."""


class TaskNotFoundError(TaskManagementError):
    """Report a requested task that is absent from the configured project."""


class TaskConflictError(TaskManagementError):
    """Report an edit whose source precondition is no longer current."""


class TaskValidationError(TaskManagementError):
    """Report an invalid task source or proposed task edit."""


class TaskMutationError(TaskManagementError):
    """Report a contained write or Git-review failure."""


class TaskManagementApplication(ABC):
    """Define Python-owned task reads and reviewed working-tree edits."""

    @abstractmethod
    def project(self) -> JsonObject:
        """Return the current bounded task-project projection."""

    @abstractmethod
    def task(self, task_id: str) -> JsonObject:
        """Return one current bounded task projection."""

    @abstractmethod
    def editable_task(self, task_id: str) -> JsonObject:
        """Return one editable task value and exact source precondition."""

    @abstractmethod
    def edit_task(
        self,
        *,
        task_id: str,
        source_digest: str,
        task: JsonObject,
    ) -> JsonObject:
        """Apply one validated task edit and return Git review evidence."""


@dataclass(frozen=True, slots=True)
class _LoadedDocument:
    source_path: Path
    output_path: Path
    source_bytes: bytes
    source_digest: str
    document: TasksDocumentIndex
    summary: JsonObject


@dataclass(frozen=True, slots=True)
class _LoadedProject:
    documents: tuple[_LoadedDocument, ...]
    tasks: tuple[JsonObject, ...]
    decomposition_edges: tuple[JsonObject, ...]
    dependency_edges: tuple[JsonObject, ...]


@dataclass(frozen=True, slots=True)
class _CandidateValidator:
    validated: ValidatedTasksDocument

    def validate(self) -> ValidatedTasksDocument:
        return self.validated


class PythonTaskManagementApplication(TaskManagementApplication):
    """Consume mothership task semantics inside one validated workspace."""

    def __init__(
        self,
        *,
        workspace: RepositoryWorkspaceContext,
        max_document_bytes: int,
        max_documents: int,
        max_diff_bytes: int,
    ) -> None:
        if not isinstance(workspace, RepositoryWorkspaceContext):
            raise TypeError("workspace must be a RepositoryWorkspaceContext")
        for label, value in (
            ("max_document_bytes", max_document_bytes),
            ("max_documents", max_documents),
            ("max_diff_bytes", max_diff_bytes),
        ):
            if type(value) is not int or value <= 0:
                raise ValueError(f"{label} must be a positive integer")
        self._workspace = workspace
        self._max_document_bytes = max_document_bytes
        self._max_documents = max_documents
        self._max_diff_bytes = max_diff_bytes
        self._lock = threading.RLock()
        self._git = GitClient(
            disable_optional_locks=True,
            preserve_global_config=False,
        )

    def project(self) -> JsonObject:
        """Return the current project with TypeScript-compatible semantics."""
        with self._lock:
            loaded = self._load_project()
            return {
                "schema": _TASK_PROJECT_SCHEMA,
                "documents": [
                    dict(document.summary) for document in loaded.documents
                ],
                "tasks": [dict(task) for task in loaded.tasks],
                "decompositionEdges": [
                    dict(edge) for edge in loaded.decomposition_edges
                ],
                "dependencyEdges": [
                    dict(edge) for edge in loaded.dependency_edges
                ],
                "dependencies": _analyze_dependencies(
                    loaded.tasks, loaded.dependency_edges
                ),
            }

    def task(self, task_id: str) -> JsonObject:
        """Return one task and its document-local evidence and graph edges."""
        with self._lock:
            loaded = self._load_project()
            document, task = self._find_task(loaded, task_id)
            document_id = cast(str, document.summary["documentId"])
            return {
                "schema": _TASK_SNAPSHOT_SCHEMA,
                "document": dict(document.summary),
                "task": dict(task),
                "sourceMaterials": [
                    _map_source_material(source)
                    for source in document.document.source_materials
                ],
                "decompositionEdges": [
                    dict(edge)
                    for edge in loaded.decomposition_edges
                    if edge["documentId"] == document_id
                    and (
                        edge["parentId"] == task_id
                        or edge["childId"] == task_id
                    )
                ],
                "dependencyEdges": [
                    dict(edge)
                    for edge in loaded.dependency_edges
                    if edge["documentId"] == document_id
                    and (
                        edge["prerequisiteId"] == task_id
                        or edge["dependentId"] == task_id
                    )
                ],
            }

    def editable_task(self, task_id: str) -> JsonObject:
        """Return editable task data without exposing a server path."""
        with self._lock:
            loaded = self._load_project()
            document, task = self._find_task(loaded, task_id)
            return {
                "schema": _TASK_EDIT_SCHEMA,
                "taskId": task_id,
                "sourceDigest": document.source_digest,
                "task": _editable_task(task),
            }

    def edit_task(
        self,
        *,
        task_id: str,
        source_digest: str,
        task: JsonObject,
    ) -> JsonObject:
        """Validate, render, atomically replace, and review one task edit."""
        if (
            type(source_digest) is not str
            or len(source_digest) != _DIGEST_LENGTH
            or any(
                character not in "0123456789abcdef"
                for character in source_digest
            )
        ):
            raise TaskValidationError("source digest is invalid")
        if type(task) is not dict or set(task) != _EDIT_FIELDS:
            raise TaskValidationError("task edit fields are invalid")
        with self._lock:
            loaded = self._load_project()
            document, current_task = self._find_task(loaded, task_id)
            if document.source_digest != source_digest:
                raise TaskConflictError(
                    "task source changed; reload before editing"
                )
            current_bytes = self._regular_file_bytes(
                document.source_path,
                root=self._workspace.task_source_root,
                label="task source",
            )
            if hashlib.sha256(current_bytes).hexdigest() != source_digest:
                raise TaskConflictError(
                    "task source changed; reload before editing"
                )
            values = _strict_json_object(current_bytes)
            tasks = values.get("tasks")
            if type(tasks) is not list:
                raise TaskValidationError("task document tasks are invalid")
            local_task_id = cast(str, current_task["taskId"])
            replacement = _authoritative_task_mapping(local_task_id, task)
            replacement_index = _task_index(tasks, local_task_id)
            tasks[replacement_index] = replacement
            try:
                candidate_bytes = (
                    json.dumps(
                        values,
                        ensure_ascii=False,
                        allow_nan=False,
                        indent=2,
                    )
                    + "\n"
                ).encode("utf-8")
            except (TypeError, ValueError) as error:
                raise TaskValidationError("task edit is invalid") from error
            if len(candidate_bytes) > self._max_document_bytes:
                raise TaskValidationError("task document exceeds byte limit")
            if candidate_bytes == current_bytes:
                return self._edit_result(
                    task_id=task_id,
                    document=document,
                    changed=False,
                )
            family = self._task_family()
            candidate = self._validated_candidate(
                family=family,
                document=document,
                source_bytes=candidate_bytes,
            )
            renderer = TasksDocumentRenderer(
                repository_root=self._workspace.worktree.root,
                validator=cast(
                    TasksDocumentValidator, _CandidateValidator(candidate)
                ),
            )
            try:
                output_path, output_bytes = renderer.validated_rendering()
            except (OSError, TypeError, ValueError) as error:
                raise TaskValidationError("task rendering failed") from error
            if len(output_bytes) > self._max_document_bytes:
                raise TaskValidationError(
                    "rendered task document exceeds byte limit"
                )
            if output_path.resolve(strict=False) != document.output_path:
                raise TaskValidationError(
                    "task output path changed unexpectedly"
                )
            prewrite = self._load_project()
            prewrite_document, _ = self._find_task(prewrite, task_id)
            if prewrite_document.source_digest != source_digest:
                raise TaskConflictError(
                    "task source changed; reload before editing"
                )
            self._require_candidate_evidence(
                loaded=prewrite,
                replacements={
                    document.source_path.relative_to(
                        self._workspace.worktree.root
                    ).as_posix(): candidate_bytes,
                    output_path.relative_to(
                        self._workspace.worktree.root
                    ).as_posix(): output_bytes,
                },
            )
            return self._write_pair(
                source_path=document.source_path,
                source_bytes=candidate_bytes,
                output_path=output_path,
                output_bytes=output_bytes,
                expected_digest=source_digest,
                after_write=lambda: self._validated_edit_result(
                    task_id=task_id,
                    changed=True,
                ),
            )

    def _load_project(self) -> _LoadedProject:
        family = self._task_family()
        source_paths = self._source_paths()
        documents: list[_LoadedDocument] = []
        tasks: list[JsonObject] = []
        decomposition_edges: list[JsonObject] = []
        dependency_edges: list[JsonObject] = []
        for source_path in source_paths:
            try:
                if source_path.stat().st_size > self._max_document_bytes:
                    raise TaskValidationError(
                        "task document exceeds byte limit"
                    )
                validated = TasksDocumentValidator(
                    repository_root=self._workspace.worktree.root,
                    family=family,
                    source_path=source_path,
                ).validate()
            except TaskManagementError:
                raise
            except (OSError, TypeError, ValueError) as error:
                raise TaskValidationError(
                    "task document validation failed"
                ) from error
            context = validated.context
            output_path = self._workspace.worktree.root / context.output_path
            if not output_path.is_relative_to(self._workspace.task_output_root):
                raise TaskValidationError("task output escapes configured root")
            source_digest = hashlib.sha256(validated.source_bytes).hexdigest()
            summary = _map_document(
                validated.document,
                source_path=context.source_path,
                output_path=context.output_path,
            )
            loaded_document = _LoadedDocument(
                source_path=source_path.resolve(strict=True),
                output_path=output_path,
                source_bytes=validated.source_bytes,
                source_digest=source_digest,
                document=validated.document,
                summary=summary,
            )
            documents.append(loaded_document)
        documents.sort(key=lambda item: cast(str, item.summary["documentId"]))
        for loaded_document in documents:
            document_id = loaded_document.document.document_id
            source_relative = cast(str, loaded_document.summary["sourcePath"])
            tasks.extend(
                _map_task(document_id, source_relative, domain_task)
                for domain_task in loaded_document.document.tasks
            )
            decomposition_edges.extend(
                _map_decomposition_edge(document_id, edge)
                for edge in loaded_document.document.decomposition_edges
            )
            dependency_edges.extend(
                _map_dependency_edge(document_id, edge)
                for edge in loaded_document.document.dependency_edges
            )
        return _LoadedProject(
            documents=tuple(documents),
            tasks=tuple(tasks),
            decomposition_edges=tuple(decomposition_edges),
            dependency_edges=tuple(dependency_edges),
        )

    def _task_family(self) -> DocumentFamily:
        configuration_path = self._regular_file(
            self._workspace.task_configuration_path,
            root=self._workspace.worktree.root,
            label="document-family configuration",
        )
        configuration_schema = self._regular_file(
            configuration_path.parent / _CONFIGURATION_SCHEMA,
            root=self._workspace.worktree.root,
            label="document-family configuration schema",
        )
        try:
            validated = JsonDocumentValidator(
                schema_path=configuration_schema,
                source_path=configuration_path,
            ).validate()
            family = DocumentFamilyConfiguration.from_mapping(
                values=validated.values
            ).require(name=DocumentFamilyName.TASKS)
        except (KeyError, TypeError, ValueError) as error:
            raise TaskValidationError(
                "Tasks document-family configuration is invalid"
            ) from error
        expected = (
            self._workspace.task_source_root,
            self._workspace.task_output_root,
            self._workspace.task_schema_path,
        )
        try:
            actual = (
                (
                    self._workspace.worktree.root / str(family.source_root)
                ).resolve(strict=True),
                (
                    self._workspace.worktree.root / str(family.output_root)
                ).resolve(strict=True),
                (
                    self._workspace.worktree.root / str(family.schema_path)
                ).resolve(strict=True),
            )
        except OSError as error:
            raise TaskValidationError(
                "Tasks document-family paths are unavailable"
            ) from error
        if actual != expected:
            raise TaskValidationError(
                "Tasks document-family paths changed after workspace validation"
            )
        return family

    def _source_paths(self) -> tuple[Path, ...]:
        sources: list[Path] = []
        pending = [self._workspace.task_source_root]
        while pending:
            directory = pending.pop()
            try:
                entries = sorted(
                    os.scandir(directory), key=lambda item: item.name
                )
            except OSError as error:
                raise TaskValidationError(
                    "Tasks source tree is unavailable"
                ) from error
            for entry in entries:
                if entry.name.startswith("."):
                    continue
                try:
                    if entry.is_symlink():
                        raise TaskValidationError(
                            "Tasks source tree contains a symbolic link"
                        )
                    if entry.is_dir(follow_symlinks=False):
                        pending.append(Path(entry.path))
                    elif entry.name.endswith(".json"):
                        if not entry.is_file(follow_symlinks=False):
                            raise TaskValidationError(
                                "task source must be a regular file"
                            )
                        path = Path(entry.path).resolve(strict=True)
                        if path != self._workspace.task_schema_path:
                            sources.append(path)
                            if len(sources) > self._max_documents:
                                raise TaskValidationError(
                                    "task catalog exceeds document limit"
                                )
                except OSError as error:
                    raise TaskValidationError(
                        "Tasks source tree is unavailable"
                    ) from error
        return tuple(sorted(sources))

    def _validated_candidate(
        self,
        *,
        family: DocumentFamily,
        document: _LoadedDocument,
        source_bytes: bytes,
    ) -> ValidatedTasksDocument:
        descriptor, temporary_name = tempfile.mkstemp(
            prefix=f".{document.source_path.name}.",
            suffix=".json",
            dir=document.source_path.parent,
        )
        temporary = Path(temporary_name)
        try:
            with os.fdopen(descriptor, "wb") as stream:
                stream.write(source_bytes)
                stream.flush()
                os.fsync(stream.fileno())
            try:
                validated_json = JsonDocumentValidator(
                    schema_path=self._workspace.task_schema_path,
                    source_path=temporary,
                ).validate()
                domain = TasksDocumentIndex.from_json(
                    validated_json.source_bytes
                )
            except (jsonschema.ValidationError, TypeError, ValueError) as error:
                raise TaskValidationError("task edit is invalid") from error
            if domain.document_id != document.document.document_id:
                raise TaskValidationError(
                    "task document identity cannot change"
                )
            return ValidatedTasksDocument(
                document=domain,
                source_bytes=source_bytes,
                context=family.rendering_context(
                    repository_root=self._workspace.worktree.root,
                    source_path=document.source_path,
                ),
            )
        finally:
            temporary.unlink(missing_ok=True)

    def _require_candidate_evidence(
        self,
        *,
        loaded: _LoadedProject,
        replacements: Mapping[str, bytes],
    ) -> None:
        """Reject a candidate that would stale retained source evidence."""
        for document in loaded.documents:
            for source in document.document.source_materials:
                candidate = replacements.get(source.repository_path)
                if candidate is None:
                    continue
                if (
                    len(candidate) != source.byte_count
                    or hashlib.sha256(candidate).hexdigest() != source.sha256
                ):
                    raise TaskValidationError(
                        "task edit would invalidate source material evidence"
                    )

    def _write_pair(
        self,
        *,
        source_path: Path,
        source_bytes: bytes,
        output_path: Path,
        output_bytes: bytes,
        expected_digest: str,
        after_write: Callable[[], JsonObject],
    ) -> JsonObject:
        """Commit one contained pair with post-write review rollback."""
        self._require_target(
            source_path,
            root=self._workspace.task_source_root,
            label="task source",
            allow_missing=False,
        )
        self._require_target(
            output_path,
            root=self._workspace.task_output_root,
            label="task output",
            allow_missing=True,
        )
        source_directory = -1
        output_directory = -1
        source_temporary: str | None = None
        output_temporary: str | None = None
        source_directory_identity: tuple[int, int] | None = None
        output_directory_identity: tuple[int, int] | None = None
        source_identity: tuple[int, int] | None = None
        output_identity: tuple[int, int] | None = None
        candidate_source_identity: tuple[int, int] | None = None
        candidate_output_identity: tuple[int, int] | None = None
        current_source: bytes | None = None
        original_output: bytes | None = None
        source_mode: int | None = None
        output_mode: int | None = None
        source_replaced = False
        output_replaced = False
        try:
            source_directory, source_directory_identity = (
                self._open_contained_directory(
                    directory=source_path.parent,
                    root=self._workspace.task_source_root,
                    label="task source parent",
                )
            )
            output_directory, output_directory_identity = (
                self._open_contained_directory(
                    directory=output_path.parent,
                    root=self._workspace.task_output_root,
                    label="task output parent",
                )
            )
            current_source, source_mode, source_identity = self._read_file_at(
                directory=source_directory,
                name=source_path.name,
                label="task source",
            )
            if hashlib.sha256(current_source).hexdigest() != expected_digest:
                raise TaskConflictError(
                    "task source changed; reload before editing"
                )
            assert source_mode is not None
            assert source_identity is not None
            try:
                original_output, output_mode, output_identity = (
                    self._read_file_at(
                        directory=output_directory,
                        name=output_path.name,
                        label="task output",
                    )
                )
            except FileNotFoundError:
                original_output = None
                output_mode = 0o644
                output_identity = None
            assert output_mode is not None
            source_temporary, candidate_source_identity = (
                self._temporary_file_at(
                    directory=source_directory,
                    target_name=source_path.name,
                    payload=source_bytes,
                    mode=source_mode,
                )
            )
            output_temporary, candidate_output_identity = (
                self._temporary_file_at(
                    directory=output_directory,
                    target_name=output_path.name,
                    payload=output_bytes,
                    mode=output_mode,
                )
            )
            self._require_directory_identity(
                directory=source_directory,
                path=source_path.parent,
                expected=source_directory_identity,
                label="task source parent",
            )
            self._require_directory_identity(
                directory=output_directory,
                path=output_path.parent,
                expected=output_directory_identity,
                label="task output parent",
            )
            self._require_file_state(
                directory=source_directory,
                name=source_path.name,
                expected_identity=source_identity,
                expected_digest=expected_digest,
                label="task source",
            )
            self._require_file_state(
                directory=output_directory,
                name=output_path.name,
                expected_identity=output_identity,
                expected_digest=(
                    None
                    if original_output is None
                    else hashlib.sha256(original_output).hexdigest()
                ),
                label="task output",
            )
            os.replace(
                output_temporary,
                output_path.name,
                src_dir_fd=output_directory,
                dst_dir_fd=output_directory,
            )
            output_temporary = None
            output_replaced = True
            os.replace(
                source_temporary,
                source_path.name,
                src_dir_fd=source_directory,
                dst_dir_fd=source_directory,
            )
            source_temporary = None
            source_replaced = True
            os.fsync(source_directory)
            if output_directory != source_directory:
                os.fsync(output_directory)
            try:
                return after_write()
            except Exception:
                try:
                    self._rollback_pair(
                        source_directory=source_directory,
                        source_path=source_path,
                        source_directory_identity=source_directory_identity,
                        candidate_source_identity=candidate_source_identity,
                        candidate_source_digest=hashlib.sha256(
                            source_bytes
                        ).hexdigest(),
                        original_source=current_source,
                        source_mode=source_mode,
                        source_replaced=source_replaced,
                        output_directory=output_directory,
                        output_path=output_path,
                        output_directory_identity=output_directory_identity,
                        candidate_output_identity=candidate_output_identity,
                        candidate_output_digest=hashlib.sha256(
                            output_bytes
                        ).hexdigest(),
                        original_output=original_output,
                        output_mode=output_mode,
                        output_replaced=output_replaced,
                    )
                except (OSError, TaskManagementError) as rollback_error:
                    raise TaskMutationError(
                        "task edit failed and outcome is uncertain"
                    ) from rollback_error
                source_replaced = False
                output_replaced = False
                raise
        except OSError as error:
            try:
                self._rollback_pair(
                    source_directory=source_directory,
                    source_path=source_path,
                    source_directory_identity=source_directory_identity,
                    candidate_source_identity=candidate_source_identity,
                    candidate_source_digest=hashlib.sha256(
                        source_bytes
                    ).hexdigest(),
                    original_source=current_source,
                    source_mode=source_mode,
                    source_replaced=source_replaced,
                    output_directory=output_directory,
                    output_path=output_path,
                    output_directory_identity=output_directory_identity,
                    candidate_output_identity=candidate_output_identity,
                    candidate_output_digest=hashlib.sha256(
                        output_bytes
                    ).hexdigest(),
                    original_output=original_output,
                    output_mode=output_mode,
                    output_replaced=output_replaced,
                )
            except (OSError, TaskManagementError) as rollback_error:
                raise TaskMutationError(
                    "task edit failed and outcome is uncertain"
                ) from rollback_error
            raise TaskMutationError("task edit could not be written") from error
        finally:
            if source_temporary is not None and source_directory >= 0:
                self._unlink_at(
                    directory=source_directory,
                    name=source_temporary,
                )
            if output_temporary is not None and output_directory >= 0:
                self._unlink_at(
                    directory=output_directory,
                    name=output_temporary,
                )
            if source_directory >= 0:
                os.close(source_directory)
            if output_directory >= 0:
                os.close(output_directory)

    def _validated_edit_result(
        self,
        *,
        task_id: str,
        changed: bool,
    ) -> JsonObject:
        """Reload the committed project and return required Git evidence."""
        refreshed = self._load_project()
        refreshed_document, _ = self._find_task(refreshed, task_id)
        return self._edit_result(
            task_id=task_id,
            document=refreshed_document,
            changed=changed,
        )

    def _edit_result(
        self,
        *,
        task_id: str,
        document: _LoadedDocument,
        changed: bool,
    ) -> JsonObject:
        review = self._git_review(
            source_path=document.source_path,
            output_path=document.output_path,
        )
        return {
            "schema": _TASK_EDIT_RESULT_SCHEMA,
            "changed": changed,
            "sourceDigest": document.source_digest,
            "task": self.task(task_id),
            "git": review,
        }

    def _git_review(
        self, *, source_path: Path, output_path: Path
    ) -> JsonObject:
        root = self._workspace.git_scope_root
        relative_paths = [
            source_path.relative_to(root).as_posix(),
            output_path.relative_to(root).as_posix(),
        ]
        try:
            status_result = self._git.run(
                root,
                "status",
                "--porcelain=v1",
                "-z",
                "--untracked-files=all",
                "--no-renames",
                "--",
                *relative_paths,
            )
            diff_result = self._git.run(
                root,
                "diff",
                "--no-ext-diff",
                "--no-textconv",
                "--no-color",
                "--no-renames",
                "--unified=3",
                "HEAD",
                "--",
                *relative_paths,
            )
            status_payload = status_result.stdout
            if len(status_payload) > 16_384:
                raise TaskMutationError("task Git status exceeds its bound")
            statuses = _parse_status(status_payload)
            diff_payload = diff_result.stdout
            truncated = len(diff_payload) > self._max_diff_bytes
            retained = diff_payload[: self._max_diff_bytes]
            diff_text = retained.decode("utf-8", errors="replace")
            source_sha256 = hashlib.sha256(source_path.read_bytes()).hexdigest()
            output_sha256 = hashlib.sha256(output_path.read_bytes()).hexdigest()
        except (GitCommandError, OSError, UnicodeError) as error:
            raise TaskMutationError(
                "task Git review could not complete"
            ) from error
        return {
            "schema": _TASK_GIT_REVIEW_SCHEMA,
            "paths": relative_paths,
            "status": statuses,
            "diff": diff_text,
            "diffTruncated": truncated,
            "sourceSha256": source_sha256,
            "outputSha256": output_sha256,
        }

    @staticmethod
    def _find_task(
        loaded: _LoadedProject,
        task_id: str,
    ) -> tuple[_LoadedDocument, JsonObject]:
        if type(task_id) is not str or not task_id:
            raise TaskNotFoundError("task does not exist")
        for task in loaded.tasks:
            if task["id"] != task_id:
                continue
            document_id = task["documentId"]
            for document in loaded.documents:
                if document.summary["documentId"] == document_id:
                    return document, task
        raise TaskNotFoundError("task does not exist")

    @staticmethod
    def _regular_file(path: Path, *, root: Path, label: str) -> Path:
        PythonTaskManagementApplication._require_target(
            path, root=root, label=label, allow_missing=False
        )
        return path.resolve(strict=True)

    @staticmethod
    def _regular_file_bytes(path: Path, *, root: Path, label: str) -> bytes:
        PythonTaskManagementApplication._require_target(
            path, root=root, label=label, allow_missing=False
        )
        try:
            return path.read_bytes()
        except OSError as error:
            raise TaskValidationError(f"{label} is unavailable") from error

    @staticmethod
    def _require_target(
        path: Path,
        *,
        root: Path,
        label: str,
        allow_missing: bool,
    ) -> None:
        canonical_root = root.resolve(strict=True)
        if not path.is_absolute() or not path.is_relative_to(canonical_root):
            raise TaskValidationError(f"{label} escapes its configured root")
        current = canonical_root
        relative = path.relative_to(canonical_root)
        for index, part in enumerate(relative.parts):
            current = current / part
            if (
                not current.exists()
                and index == len(relative.parts) - 1
                and allow_missing
            ):
                continue
            try:
                metadata = current.lstat()
            except OSError as error:
                raise TaskValidationError(f"{label} is unavailable") from error
            if stat.S_ISLNK(metadata.st_mode):
                raise TaskValidationError(
                    f"{label} must not use symbolic links"
                )
            if index < len(relative.parts) - 1 and not stat.S_ISDIR(
                metadata.st_mode
            ):
                raise TaskValidationError(f"{label} parent must be a directory")
            if index == len(relative.parts) - 1 and not stat.S_ISREG(
                metadata.st_mode
            ):
                raise TaskValidationError(f"{label} must be a regular file")
        if not path.resolve(strict=False).is_relative_to(canonical_root):
            raise TaskValidationError(f"{label} escapes its configured root")

    def _open_contained_directory(
        self,
        *,
        directory: Path,
        root: Path,
        label: str,
    ) -> tuple[int, tuple[int, int]]:
        """Open one directory through no-follow descriptors from its root."""
        canonical_root = root.resolve(strict=True)
        try:
            relative = directory.relative_to(canonical_root)
        except ValueError as error:
            raise TaskValidationError(
                f"{label} escapes its configured root"
            ) from error
        flags = (
            os.O_RDONLY
            | getattr(os, "O_DIRECTORY", 0)
            | getattr(os, "O_NOFOLLOW", 0)
        )
        descriptor = os.open(canonical_root, flags)
        try:
            for part in relative.parts:
                next_descriptor = os.open(part, flags, dir_fd=descriptor)
                os.close(descriptor)
                descriptor = next_descriptor
            metadata = os.fstat(descriptor)
            identity = (metadata.st_dev, metadata.st_ino)
            self._require_directory_identity(
                directory=descriptor,
                path=directory,
                expected=identity,
                label=label,
            )
            return descriptor, identity
        except BaseException:
            os.close(descriptor)
            raise

    @staticmethod
    def _require_directory_identity(
        *,
        directory: int,
        path: Path,
        expected: tuple[int, int],
        label: str,
    ) -> None:
        """Require a path to retain the exact opened directory identity."""
        try:
            opened = os.fstat(directory)
            current = path.lstat()
        except OSError as error:
            raise TaskConflictError(
                f"{label} changed during editing"
            ) from error
        if (
            not stat.S_ISDIR(opened.st_mode)
            or not stat.S_ISDIR(current.st_mode)
            or (opened.st_dev, opened.st_ino) != expected
            or (current.st_dev, current.st_ino) != expected
        ):
            raise TaskConflictError(f"{label} changed during editing")

    @staticmethod
    def _read_file_at(
        *,
        directory: int,
        name: str,
        label: str,
    ) -> tuple[bytes, int, tuple[int, int]]:
        """Read one regular no-follow file relative to an opened directory."""
        descriptor = os.open(
            name,
            os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0),
            dir_fd=directory,
        )
        try:
            metadata = os.fstat(descriptor)
            if not stat.S_ISREG(metadata.st_mode):
                raise TaskValidationError(f"{label} must be a regular file")
            with os.fdopen(descriptor, "rb", closefd=False) as stream:
                payload = stream.read()
            return (
                payload,
                stat.S_IMODE(metadata.st_mode),
                (metadata.st_dev, metadata.st_ino),
            )
        finally:
            os.close(descriptor)

    def _require_file_state(
        self,
        *,
        directory: int,
        name: str,
        expected_identity: tuple[int, int] | None,
        expected_digest: str | None,
        label: str,
    ) -> None:
        """Require one target to retain its exact identity and content."""
        if expected_identity is None:
            try:
                os.stat(name, dir_fd=directory, follow_symlinks=False)
            except FileNotFoundError:
                return
            raise TaskConflictError(f"{label} changed during editing")
        try:
            payload, _mode, identity = self._read_file_at(
                directory=directory,
                name=name,
                label=label,
            )
        except OSError as error:
            raise TaskConflictError(
                f"{label} changed during editing"
            ) from error
        if (
            identity != expected_identity
            or expected_digest is None
            or hashlib.sha256(payload).hexdigest() != expected_digest
        ):
            raise TaskConflictError(f"{label} changed during editing")

    @staticmethod
    def _temporary_file_at(
        *,
        directory: int,
        target_name: str,
        payload: bytes,
        mode: int,
    ) -> tuple[str, tuple[int, int]]:
        """Create and fsync one same-directory temporary file by descriptor."""
        flags = (
            os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
        )
        for _attempt in range(128):
            name = f".{target_name}.{secrets.token_hex(16)}.tmp"
            try:
                descriptor = os.open(
                    name,
                    flags,
                    mode,
                    dir_fd=directory,
                )
            except FileExistsError:
                continue
            try:
                os.fchmod(descriptor, mode)
                with os.fdopen(descriptor, "wb", closefd=False) as stream:
                    stream.write(payload)
                    stream.flush()
                os.fsync(descriptor)
                metadata = os.fstat(descriptor)
                return name, (metadata.st_dev, metadata.st_ino)
            except BaseException:
                try:
                    os.unlink(name, dir_fd=directory)
                except FileNotFoundError:
                    pass
                raise
            finally:
                os.close(descriptor)
        raise OSError("could not allocate task temporary file")

    def _replace_bytes_at(
        self,
        *,
        directory: int,
        target_name: str,
        payload: bytes,
        mode: int,
    ) -> None:
        """Replace one target from a fsynced descriptor-relative temporary."""
        temporary, _identity = self._temporary_file_at(
            directory=directory,
            target_name=target_name,
            payload=payload,
            mode=mode,
        )
        try:
            os.replace(
                temporary,
                target_name,
                src_dir_fd=directory,
                dst_dir_fd=directory,
            )
            os.fsync(directory)
        finally:
            self._unlink_at(directory=directory, name=temporary)

    @staticmethod
    def _unlink_at(*, directory: int, name: str) -> None:
        """Remove one descriptor-relative temporary when it remains."""
        try:
            os.unlink(name, dir_fd=directory)
        except FileNotFoundError:
            pass

    def _rollback_pair(
        self,
        *,
        source_directory: int,
        source_path: Path,
        source_directory_identity: tuple[int, int] | None,
        candidate_source_identity: tuple[int, int] | None,
        candidate_source_digest: str,
        original_source: bytes | None,
        source_mode: int | None,
        source_replaced: bool,
        output_directory: int,
        output_path: Path,
        output_directory_identity: tuple[int, int] | None,
        candidate_output_identity: tuple[int, int] | None,
        candidate_output_digest: str,
        original_output: bytes | None,
        output_mode: int | None,
        output_replaced: bool,
    ) -> None:
        """Restore originals only while both targets retain candidate state."""
        if not source_replaced and not output_replaced:
            return
        if (
            source_directory < 0
            or output_directory < 0
            or source_directory_identity is None
            or output_directory_identity is None
        ):
            raise TaskMutationError("task edit outcome is uncertain")
        self._require_directory_identity(
            directory=source_directory,
            path=source_path.parent,
            expected=source_directory_identity,
            label="task source parent",
        )
        self._require_directory_identity(
            directory=output_directory,
            path=output_path.parent,
            expected=output_directory_identity,
            label="task output parent",
        )
        if source_replaced:
            if (
                candidate_source_identity is None
                or original_source is None
                or source_mode is None
            ):
                raise TaskMutationError("task edit outcome is uncertain")
            self._require_file_state(
                directory=source_directory,
                name=source_path.name,
                expected_identity=candidate_source_identity,
                expected_digest=candidate_source_digest,
                label="task source",
            )
        if output_replaced:
            if candidate_output_identity is None or output_mode is None:
                raise TaskMutationError("task edit outcome is uncertain")
            self._require_file_state(
                directory=output_directory,
                name=output_path.name,
                expected_identity=candidate_output_identity,
                expected_digest=candidate_output_digest,
                label="task output",
            )
        if source_replaced:
            assert original_source is not None
            assert source_mode is not None
            self._replace_bytes_at(
                directory=source_directory,
                target_name=source_path.name,
                payload=original_source,
                mode=source_mode,
            )
        if output_replaced:
            if original_output is None:
                os.unlink(output_path.name, dir_fd=output_directory)
                os.fsync(output_directory)
            else:
                assert output_mode is not None
                self._replace_bytes_at(
                    directory=output_directory,
                    target_name=output_path.name,
                    payload=original_output,
                    mode=output_mode,
                )


def _strict_json_object(source: bytes) -> JsonObject:
    def unique(pairs: list[tuple[str, object]]) -> JsonObject:
        result: JsonObject = {}
        for name, value in pairs:
            if name in result:
                raise TaskValidationError("task document repeats a JSON field")
            result[name] = value
        return result

    def reject_constant(_value: str) -> object:
        raise TaskValidationError("task document contains a nonstandard number")

    try:
        value = json.loads(
            source.decode("utf-8"),
            object_pairs_hook=unique,
            parse_constant=reject_constant,
        )
    except (UnicodeError, json.JSONDecodeError) as error:
        raise TaskValidationError("task document is invalid JSON") from error
    if type(value) is not dict:
        raise TaskValidationError("task document must be a JSON object")
    return cast(JsonObject, value)


def _task_index(tasks: list[object], task_id: str) -> int:
    for index, value in enumerate(tasks):
        if type(value) is dict and value.get("task_id") == task_id:
            return index
    raise TaskNotFoundError("task does not exist")


def _authoritative_task_mapping(task_id: str, task: JsonObject) -> JsonObject:
    source_bindings = task.get("sourceBindings")
    if type(source_bindings) is not list:
        raise TaskValidationError("task source bindings are invalid")
    bindings: list[JsonObject] = []
    for binding in source_bindings:
        if type(binding) is not dict or set(binding) != {
            "sourceId",
            "sourceLabel",
        }:
            raise TaskValidationError("task source bindings are invalid")
        bindings.append(
            {
                "source_id": binding["sourceId"],
                "source_label": binding["sourceLabel"],
            }
        )
    return {
        "task_id": task_id,
        "title": task["title"],
        "objective": task["objective"],
        "inputs": task["inputs"],
        "outputs": task["outputs"],
        "changes": task["changes"],
        "acceptance": task["acceptance"],
        "non_goals": task["nonGoals"],
        "value": task["value"],
        "estimated_size": task["estimatedSize"],
        "source_bindings": bindings,
    }


def _qualified(document_id: str, task_id: str) -> str:
    return f"{document_id}#{task_id}"


def _map_document(
    document: TasksDocumentIndex,
    *,
    source_path: str,
    output_path: str,
) -> JsonObject:
    return {
        "documentId": document.document_id,
        "documentVersion": document.document_version,
        "status": document.status,
        "title": document.title,
        "purpose": document.purpose,
        "sourcePath": source_path,
        "outputPath": output_path,
        "taskCount": len(document.tasks),
    }


def _map_source_material(source: TaskSourceMaterial) -> JsonObject:
    return {
        "sourceId": source.source_id,
        "role": "requirements_source",
        "repositoryPath": source.repository_path,
        "sha256": source.sha256,
        "byteCount": source.byte_count,
    }


def _map_task(
    document_id: str,
    source_path: str,
    task: DevelopmentTask,
) -> JsonObject:
    return {
        "id": _qualified(document_id, task.task_id),
        "documentId": document_id,
        "taskId": task.task_id,
        "title": task.title,
        "objective": task.objective,
        "inputs": list(task.inputs),
        "outputs": list(task.outputs),
        "changes": list(task.changes),
        "acceptance": list(task.acceptance),
        "nonGoals": list(task.non_goals),
        "value": task.value,
        "estimatedSize": task.estimated_size,
        "sourceBindings": [
            {
                "sourceId": binding.source_id,
                "sourceLabel": binding.source_label,
            }
            for binding in task.source_bindings
        ],
        "sourcePath": source_path,
    }


def _editable_task(task: JsonObject) -> JsonObject:
    return {
        "title": task["title"],
        "objective": task["objective"],
        "inputs": list(cast(list[str], task["inputs"])),
        "outputs": list(cast(list[str], task["outputs"])),
        "changes": list(cast(list[str], task["changes"])),
        "acceptance": list(cast(list[str], task["acceptance"])),
        "nonGoals": list(cast(list[str], task["nonGoals"])),
        "value": task["value"],
        "estimatedSize": task["estimatedSize"],
        "sourceBindings": [
            dict(cast(JsonObject, binding))
            for binding in cast(list[object], task["sourceBindings"])
        ],
    }


def _map_decomposition_edge(
    document_id: str, edge: TaskDecompositionEdge
) -> JsonObject:
    return {
        "documentId": document_id,
        "parentTaskId": edge.parent_task_id,
        "childTaskId": edge.child_task_id,
        "parentId": _qualified(document_id, edge.parent_task_id),
        "childId": _qualified(document_id, edge.child_task_id),
        "contribution": edge.contribution,
    }


def _map_dependency_edge(
    document_id: str, edge: TaskDependencyEdge
) -> JsonObject:
    return {
        "documentId": document_id,
        "prerequisiteTaskId": edge.prerequisite_task_id,
        "prerequisiteId": _qualified(document_id, edge.prerequisite_task_id),
        "prerequisiteOutput": edge.prerequisite_output,
        "dependentTaskId": edge.dependent_task_id,
        "dependentId": _qualified(document_id, edge.dependent_task_id),
        "dependentInput": edge.dependent_input,
        "rationale": edge.rationale,
    }


def _analyze_dependencies(
    tasks: Iterable[JsonObject], edges: Iterable[JsonObject]
) -> JsonObject:
    task_ids = sorted(cast(str, task["id"]) for task in tasks)
    dependencies: dict[str, list[str]] = {task_id: [] for task_id in task_ids}
    dependents: dict[str, set[str]] = {}
    indegree = {task_id: 0 for task_id in task_ids}
    edge_values = tuple(edges)
    for edge in edge_values:
        prerequisite = cast(str, edge["prerequisiteId"])
        dependent = cast(str, edge["dependentId"])
        if dependent in dependencies:
            dependencies[dependent].append(prerequisite)
        dependents.setdefault(prerequisite, set()).add(dependent)
        indegree[dependent] = indegree.get(dependent, 0) + 1
    for values in dependencies.values():
        values.sort()
    available = sorted(
        task_id for task_id in task_ids if indegree.get(task_id) == 0
    )
    topological_order: list[str] = []
    while available:
        task_id = available.pop(0)
        topological_order.append(task_id)
        for dependent in sorted(dependents.get(task_id, set())):
            next_value = indegree.get(dependent, 0) - 1
            indegree[dependent] = next_value
            if next_value == 0:
                available.append(dependent)
                available.sort()

    def downstream_impact(task_id: str) -> int:
        seen: set[str] = set()
        pending = list(dependents.get(task_id, set()))
        while pending:
            dependent = pending.pop()
            if dependent in seen:
                continue
            seen.add(dependent)
            pending.extend(dependents.get(dependent, set()))
        return len(seen)

    return {
        "cycles": _cycles(task_ids, dependencies),
        "topologicalOrder": topological_order,
        "states": [
            {"taskId": task_id, "downstreamImpact": downstream_impact(task_id)}
            for task_id in task_ids
        ],
    }


def _cycles(
    task_ids: list[str], dependencies: Mapping[str, list[str]]
) -> list[list[str]]:
    index = 0
    indices: dict[str, int] = {}
    low_links: dict[str, int] = {}
    stack: list[str] = []
    on_stack: set[str] = set()
    cycles: list[list[str]] = []

    def visit(task_id: str) -> None:
        nonlocal index
        indices[task_id] = index
        low_links[task_id] = index
        index += 1
        stack.append(task_id)
        on_stack.add(task_id)
        for dependency in dependencies.get(task_id, []):
            if dependency not in indices:
                visit(dependency)
                low_links[task_id] = min(
                    low_links[task_id], low_links[dependency]
                )
            elif dependency in on_stack:
                low_links[task_id] = min(
                    low_links[task_id], indices[dependency]
                )
        if indices[task_id] != low_links[task_id]:
            return
        component: list[str] = []
        while stack:
            member = stack.pop()
            on_stack.remove(member)
            component.append(member)
            if member == task_id:
                break
        if len(component) > 1:
            cycles.append(sorted(component))

    for task_id in task_ids:
        if task_id not in indices:
            visit(task_id)
    return sorted(cycles, key=lambda component: component[0])


def _parse_status(payload: bytes) -> list[JsonObject]:
    if not payload:
        return []
    records: list[JsonObject] = []
    for raw in payload.split(b"\0"):
        if not raw:
            continue
        if len(raw) < 4 or raw[2:3] != b" ":
            raise TaskMutationError("task Git status is invalid")
        code = raw[:2].decode("ascii", errors="strict")
        path = decode(raw[3:], "Git status path")
        records.append({"path": path, "code": code})
    return records


__all__ = [
    "PythonTaskManagementApplication",
    "TaskConflictError",
    "TaskManagementApplication",
    "TaskManagementError",
    "TaskMutationError",
    "TaskNotFoundError",
    "TaskValidationError",
]
