"""Serializable object representation of one Git repository worktree."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from types import MappingProxyType

from projectkoios.bootstrap.integrations.git.repository.base import (
    GitRepository,
)
from projectkoios.repository.base import RepositoryWorktree
from projectkoios.serialization.records import BaseTypedRecord
from projectkoios.serialization.typed_values import SerializableValue

_KNOWN_PORCELAIN_FIELDS = frozenset(
    {
        "HEAD",
        "bare",
        "branch",
        "detached",
        "locked",
        "prunable",
        "worktree",
    }
)
_SERIALIZED_FIELDS = frozenset(
    {
        "bare",
        "branch_ref",
        "detached",
        "extra_fields",
        "head",
        "locked",
        "locked_reason",
        "prunable",
        "prunable_reason",
        "repository",
        "root",
    }
)
_REPOSITORY_FIELDS = frozenset(
    {
        "common_directory",
        "name",
        "remote_url",
    }
)


class GitRepositoryWorktreeError(ValueError):
    """Git repository worktree data could not form a valid object."""


@dataclass(frozen=True, slots=True)
class GitRepositoryWorktree(RepositoryWorktree, BaseTypedRecord):
    """Represent one Git-specific worktree associated with a repository.

    The object preserves reported Git porcelain values without requiring the
    worktree path to exist. The explicit factories additionally validate a live
    local worktree root and derive the repository's shared common Git directory.
    """

    repository: GitRepository
    head: str | None = None
    branch_ref: str | None = None
    bare: bool = False
    detached: bool = False
    locked: bool = False
    locked_reason: str | None = None
    prunable: bool = False
    prunable_reason: str | None = None
    extra_fields: Mapping[str, str | bool] = field(
        default_factory=dict,
        repr=False,
    )

    def __post_init__(self) -> None:
        """Validate fields and retain immutable additional metadata."""
        if not isinstance(self.repository, GitRepository):
            raise TypeError("repository must be a GitRepository")
        if not isinstance(self.root, Path):
            raise TypeError("root must be a pathlib Path")
        if not self.root.is_absolute():
            raise GitRepositoryWorktreeError(
                "worktree root must be an absolute path"
            )
        for text_name, text_value in (
            ("head", self.head),
            ("branch_ref", self.branch_ref),
            ("locked_reason", self.locked_reason),
            ("prunable_reason", self.prunable_reason),
        ):
            if text_value is not None and type(text_value) is not str:
                raise TypeError(
                    f"{text_name} must be a built-in string or null"
                )
        for boolean_name, boolean_value in (
            ("bare", self.bare),
            ("detached", self.detached),
            ("locked", self.locked),
            ("prunable", self.prunable),
        ):
            if type(boolean_value) is not bool:
                raise TypeError(f"{boolean_name} must be a built-in boolean")
        if sum((self.bare, self.detached, self.branch_ref is not None)) > 1:
            raise GitRepositoryWorktreeError(
                "bare, detached, and attached-branch states conflict"
            )
        if self.locked_reason is not None and not self.locked:
            raise GitRepositoryWorktreeError("locked_reason requires locked")
        if self.prunable_reason is not None and not self.prunable:
            raise GitRepositoryWorktreeError(
                "prunable_reason requires prunable"
            )
        if not isinstance(self.extra_fields, Mapping):
            raise TypeError("extra_fields must be a mapping")
        copied: dict[str, str | bool] = {}
        for extra_name, extra_value in self.extra_fields.items():
            if type(extra_name) is not str or not extra_name:
                raise TypeError("extra_fields keys must be nonempty strings")
            if extra_name in _KNOWN_PORCELAIN_FIELDS:
                raise GitRepositoryWorktreeError(
                    f"extra_fields cannot replace recognized field {extra_name}"
                )
            if type(extra_value) is not str and type(extra_value) is not bool:
                raise TypeError(
                    "extra_fields values must be built-in strings or booleans"
                )
            copied[extra_name] = extra_value
        object.__setattr__(
            self,
            "extra_fields",
            MappingProxyType(dict(sorted(copied.items()))),
        )

    @property
    def path(self) -> str:
        """Return the worktree root in Git's string vocabulary."""
        return str(self.root)

    @classmethod
    def from_worktree_root(
        cls,
        root: Path,
        *,
        remote_url: str | None = None,
    ) -> GitRepositoryWorktree:
        """Create a worktree identity from an absolute local Git root."""
        if not isinstance(root, Path):
            raise TypeError("root must be a pathlib Path")
        if not root.is_absolute():
            raise GitRepositoryWorktreeError(
                "worktree root must be an absolute path"
            )
        try:
            canonical = root.resolve(strict=True)
        except OSError as error:
            raise GitRepositoryWorktreeError(
                f"worktree root could not be resolved: {error}"
            ) from error
        if not canonical.is_dir():
            raise GitRepositoryWorktreeError(
                "worktree root must be a directory"
            )
        common_directory = cls._common_directory(canonical)
        repository_name = (
            common_directory.parent.name
            if common_directory.name == ".git"
            else common_directory.name.removesuffix(".git")
        )
        repository = GitRepository(
            name=repository_name,
            remote_url=remote_url,
            common_directory=common_directory,
        )
        return cls(repository=repository, root=canonical)

    @classmethod
    def from_canonical_worktree_root(
        cls,
        root: Path,
        *,
        remote_url: str | None = None,
    ) -> GitRepositoryWorktree:
        """Create a worktree identity from an already canonical Git root."""
        worktree = cls.from_worktree_root(root, remote_url=remote_url)
        if worktree.root != root:
            raise GitRepositoryWorktreeError(
                f"worktree root must be canonical: {worktree.root}"
            )
        return worktree

    @classmethod
    def from_porcelain_mapping(
        cls,
        repository: GitRepository,
        values: Mapping[str, str | bool],
    ) -> GitRepositoryWorktree:
        """Construct one associated worktree from a porcelain record."""
        if not isinstance(repository, GitRepository):
            raise TypeError("repository must be a GitRepository")
        if not isinstance(values, Mapping):
            raise TypeError("porcelain values must be a mapping")
        path = cls._required_porcelain_text(values=values, name="worktree")
        head = cls._optional_porcelain_text(values=values, name="HEAD")
        branch_ref = cls._optional_porcelain_text(
            values=values,
            name="branch",
        )
        bare = cls._porcelain_flag(values=values, name="bare")
        detached = cls._porcelain_flag(values=values, name="detached")
        locked, locked_reason = cls._porcelain_flag_or_reason(
            values=values,
            name="locked",
        )
        prunable, prunable_reason = cls._porcelain_flag_or_reason(
            values=values,
            name="prunable",
        )
        return cls(
            repository=repository,
            root=Path(path),
            head=head,
            branch_ref=branch_ref,
            bare=bare,
            detached=detached,
            locked=locked,
            locked_reason=locked_reason,
            prunable=prunable,
            prunable_reason=prunable_reason,
            extra_fields={
                name: value
                for name, value in values.items()
                if name not in _KNOWN_PORCELAIN_FIELDS
            },
        )

    def to_porcelain_mapping(self) -> Mapping[str, str | bool]:
        """Project the object back to Git porcelain field names."""
        values = dict(self.extra_fields)
        values["worktree"] = self.path
        if self.head is not None:
            values["HEAD"] = self.head
        if self.branch_ref is not None:
            values["branch"] = self.branch_ref
        if self.bare:
            values["bare"] = True
        if self.detached:
            values["detached"] = True
        if self.locked:
            values["locked"] = (
                self.locked_reason if self.locked_reason is not None else True
            )
        if self.prunable:
            values["prunable"] = (
                self.prunable_reason
                if self.prunable_reason is not None
                else True
            )
        return MappingProxyType(dict(sorted(values.items())))

    def _mapping(self) -> Mapping[str, SerializableValue]:
        return {
            "bare": self.bare,
            "branch_ref": self.branch_ref,
            "detached": self.detached,
            "extra_fields": self.extra_fields,
            "head": self.head,
            "locked": self.locked,
            "locked_reason": self.locked_reason,
            "prunable": self.prunable,
            "prunable_reason": self.prunable_reason,
            "repository": {
                "common_directory": str(self.repository.common_directory),
                "name": self.repository.name,
                "remote_url": self.repository.remote_url,
            },
            "root": str(self.root),
        }

    @classmethod
    def _from_mapping(
        cls,
        values: Mapping[str, SerializableValue],
    ) -> GitRepositoryWorktree:
        if set(values) != _SERIALIZED_FIELDS:
            raise GitRepositoryWorktreeError(
                "GitRepositoryWorktree fields do not match"
            )
        repository_values = values["repository"]
        if not isinstance(repository_values, Mapping):
            raise TypeError("repository must decode to a mapping")
        if set(repository_values) != _REPOSITORY_FIELDS:
            raise GitRepositoryWorktreeError(
                "GitRepository fields do not match"
            )
        extra = values["extra_fields"]
        if not isinstance(extra, Mapping):
            raise TypeError("extra_fields must decode to a mapping")
        extra_fields: dict[str, str | bool] = {}
        for name, value in extra.items():
            if type(name) is not str:
                raise TypeError("extra_fields keys must be built-in strings")
            if type(value) is not str and type(value) is not bool:
                raise TypeError(
                    "extra_fields values must decode to strings or booleans"
                )
            extra_fields[name] = value
        repository = GitRepository(
            name=cls._serialized_text(
                values=repository_values,
                name="name",
            ),
            remote_url=cls._serialized_optional_text(
                values=repository_values,
                name="remote_url",
            ),
            common_directory=Path(
                cls._serialized_text(
                    values=repository_values,
                    name="common_directory",
                )
            ),
        )
        return cls(
            repository=repository,
            root=Path(cls._serialized_text(values=values, name="root")),
            head=cls._serialized_optional_text(values=values, name="head"),
            branch_ref=cls._serialized_optional_text(
                values=values,
                name="branch_ref",
            ),
            bare=cls._serialized_boolean(values=values, name="bare"),
            detached=cls._serialized_boolean(values=values, name="detached"),
            locked=cls._serialized_boolean(values=values, name="locked"),
            locked_reason=cls._serialized_optional_text(
                values=values,
                name="locked_reason",
            ),
            prunable=cls._serialized_boolean(values=values, name="prunable"),
            prunable_reason=cls._serialized_optional_text(
                values=values,
                name="prunable_reason",
            ),
            extra_fields=extra_fields,
        )

    @staticmethod
    def _common_directory(root: Path) -> Path:
        marker = root / ".git"
        try:
            if marker.is_dir():
                git_directory = marker.resolve(strict=True)
            elif marker.is_file():
                line = marker.read_text(encoding="utf-8").strip()
                prefix = "gitdir: "
                if not line.startswith(prefix) or not line[len(prefix) :]:
                    raise GitRepositoryWorktreeError(
                        "worktree .git file is malformed"
                    )
                supplied = Path(line[len(prefix) :])
                git_directory = (
                    supplied
                    if supplied.is_absolute()
                    else marker.parent / supplied
                ).resolve(strict=True)
                if not git_directory.is_dir():
                    raise GitRepositoryWorktreeError(
                        "worktree Git directory is not a directory"
                    )
            else:
                raise GitRepositoryWorktreeError(
                    "worktree root is not a Git worktree"
                )
            commondir = git_directory / "commondir"
            if not commondir.exists():
                return git_directory
            if not commondir.is_file():
                raise GitRepositoryWorktreeError(
                    "Git commondir marker is not a file"
                )
            supplied_common = commondir.read_text(encoding="utf-8").strip()
            if not supplied_common:
                raise GitRepositoryWorktreeError(
                    "Git commondir marker is empty"
                )
            common_path = Path(supplied_common)
            common_directory = (
                common_path
                if common_path.is_absolute()
                else git_directory / common_path
            ).resolve(strict=True)
            if not common_directory.is_dir():
                raise GitRepositoryWorktreeError(
                    "Git common directory is not a directory"
                )
            return common_directory
        except GitRepositoryWorktreeError:
            raise
        except (OSError, UnicodeError) as error:
            raise GitRepositoryWorktreeError(
                f"Git worktree metadata could not be resolved: {error}"
            ) from error

    @staticmethod
    def _required_porcelain_text(
        *,
        values: Mapping[str, str | bool],
        name: str,
    ) -> str:
        value = values.get(name)
        if type(value) is not str or not value:
            raise GitRepositoryWorktreeError(
                f"Git worktree porcelain requires text field {name}"
            )
        return value

    @staticmethod
    def _optional_porcelain_text(
        *,
        values: Mapping[str, str | bool],
        name: str,
    ) -> str | None:
        value = values.get(name)
        if value is None:
            return None
        if type(value) is not str:
            raise GitRepositoryWorktreeError(
                f"Git worktree porcelain field {name} must contain text"
            )
        return value

    @staticmethod
    def _porcelain_flag(
        *,
        values: Mapping[str, str | bool],
        name: str,
    ) -> bool:
        value = values.get(name)
        if value is None:
            return False
        if value is not True:
            raise GitRepositoryWorktreeError(
                f"Git worktree porcelain field {name} must be a flag"
            )
        return True

    @staticmethod
    def _porcelain_flag_or_reason(
        *,
        values: Mapping[str, str | bool],
        name: str,
    ) -> tuple[bool, str | None]:
        value = values.get(name)
        if value is None:
            return False, None
        if value is True:
            return True, None
        if type(value) is str:
            return True, value
        raise GitRepositoryWorktreeError(
            f"Git worktree porcelain field {name} must be a flag or text"
        )

    @staticmethod
    def _serialized_text(
        *,
        values: Mapping[str, SerializableValue],
        name: str,
    ) -> str:
        value = values[name]
        if type(value) is not str:
            raise TypeError(f"{name} must decode to a built-in string")
        return value

    @staticmethod
    def _serialized_optional_text(
        *,
        values: Mapping[str, SerializableValue],
        name: str,
    ) -> str | None:
        value = values[name]
        if value is not None and type(value) is not str:
            raise TypeError(f"{name} must decode to a built-in string or null")
        return value

    @staticmethod
    def _serialized_boolean(
        *,
        values: Mapping[str, SerializableValue],
        name: str,
    ) -> bool:
        value = values[name]
        if type(value) is not bool:
            raise TypeError(f"{name} must decode to a built-in boolean")
        return value
