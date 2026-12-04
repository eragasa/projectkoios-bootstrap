"""Serializable object representation of one Git worktree record."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType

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
        "path",
        "prunable",
        "prunable_reason",
    }
)


class GitWorktreeError(ValueError):
    """Git worktree data could not form a valid object."""


@dataclass(frozen=True, slots=True)
class GitWorktree(BaseTypedRecord):
    """Represent one serializable worktree reported by Git.

    Parameters
    ----------
    path
        Nonempty worktree path exactly as reported by Git.
    head
        Listed HEAD object identifier, when present.
    branch_ref
        Full attached branch reference, when present.
    bare
        Whether Git supplied the ``bare`` flag.
    detached
        Whether Git supplied the ``detached`` flag.
    locked
        Whether Git supplied a lock flag or reason.
    locked_reason
        Optional lock reason.
    prunable
        Whether Git supplied a prunable flag or reason.
    prunable_reason
        Optional prunable reason.
    extra_fields
        Unrecognized porcelain fields preserved as immutable evidence.

    Raises
    ------
    TypeError
        If a field has the wrong concrete type.
    GitWorktreeError
        If fields violate a worktree invariant.

    Notes
    -----
    The object preserves reported values without resolving paths, inspecting
    the filesystem, or invoking Git. ``BaseTypedRecord`` supplies final typed
    mapping and canonical JSON boundaries.
    """

    path: str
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
        """Validate fields and retain immutable additional metadata.

        Raises
        ------
        TypeError
            If a field has the wrong concrete type.
        GitWorktreeError
            If fields violate a correlated invariant.
        """
        if type(self.path) is not str:
            raise TypeError("path must be a built-in string")
        if not self.path:
            raise GitWorktreeError("path must be nonempty")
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
            raise GitWorktreeError(
                "bare, detached, and attached-branch states conflict"
            )
        if self.locked_reason is not None and not self.locked:
            raise GitWorktreeError("locked_reason requires locked")
        if self.prunable_reason is not None and not self.prunable:
            raise GitWorktreeError("prunable_reason requires prunable")
        if not isinstance(self.extra_fields, Mapping):
            raise TypeError("extra_fields must be a mapping")
        copied: dict[str, str | bool] = {}
        for extra_name, extra_value in self.extra_fields.items():
            if type(extra_name) is not str or not extra_name:
                raise TypeError("extra_fields keys must be nonempty strings")
            if extra_name in _KNOWN_PORCELAIN_FIELDS:
                raise GitWorktreeError(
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

    @classmethod
    def from_porcelain_mapping(
        cls,
        values: Mapping[str, str | bool],
    ) -> GitWorktree:
        """Construct one worktree from a parsed porcelain record.

        Parameters
        ----------
        values
            One parsed ``git worktree list --porcelain`` record.

        Returns
        -------
        GitWorktree
            Validated serializable worktree object.

        Raises
        ------
        TypeError
            If the input or a recognized field has the wrong type.
        GitWorktreeError
            If a required field is absent or a recognized flag is malformed.
        """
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
            path=path,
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
        """Project the object back to Git porcelain field names.

        Returns
        -------
        Mapping[str, str | bool]
            Independent mapping preserving recognized and additional fields.
        """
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
            "path": self.path,
            "prunable": self.prunable,
            "prunable_reason": self.prunable_reason,
        }

    @classmethod
    def _from_mapping(
        cls,
        values: Mapping[str, SerializableValue],
    ) -> GitWorktree:
        if set(values) != _SERIALIZED_FIELDS:
            raise GitWorktreeError("GitWorktree fields do not match")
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
        return cls(
            path=cls._serialized_text(values=values, name="path"),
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
    def _required_porcelain_text(
        *,
        values: Mapping[str, str | bool],
        name: str,
    ) -> str:
        value = values.get(name)
        if type(value) is not str or not value:
            raise GitWorktreeError(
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
            raise GitWorktreeError(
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
            raise GitWorktreeError(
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
        raise GitWorktreeError(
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
