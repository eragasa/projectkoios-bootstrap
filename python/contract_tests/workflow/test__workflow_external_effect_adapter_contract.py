"""Verify Bootstrap's test-only Workflow external-effect adapter contract."""

from __future__ import annotations

import inspect
import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from projectkoios.workflow.core.identities import WorkflowRunIdentity
from projectkoios.workflow.persistence.sqlite import SQLiteAtomicRevisionStore
from projectkoios.workflow.runtime.development.coordinator import (
    DevelopmentRunCoordinator,
    DevelopmentRunCoordinatorResult,
    DevelopmentRunCoordinatorStatus,
)
from projectkoios.workflow.runtime.development.effects import (
    DevelopmentEffectPort,
)
from projectkoios.workflow.runtime.development.engine import (
    SnakesDevelopmentCpnEngine,
)
from projectkoios.workflow.runtime.development.net import (
    DeterministicDevelopmentTaskNet,
)
from projectkoios.workflow.runtime.development.records import (
    DevelopmentEffectOutcome,
    DevelopmentEffectRequest,
    DevelopmentEffectResult,
    MothershipTaskReference,
)
from projectkoios.workflow.runtime.records import (
    WorkflowRuntimeEvent,
    WorkflowRuntimeEventIdentity,
    WorkflowRuntimeEventKind,
)
from projectkoios.workflow.runtime.repository import (
    WorkflowEventAppendResult,
    WorkflowEventAppendStatus,
    WorkflowHistoryLoadResult,
    WorkflowRuntimeRepository,
)

_FIXTURE_PATH: Final = (
    Path(__file__).parent / "fixtures/external_effect_contract.json"
)


@dataclass(frozen=True, slots=True)
class _Contract:
    """Hold exact immutable revision and fake outcome contract values."""

    merged_revision: str
    source_revision: str
    source_tree: str
    outcomes: tuple[tuple[str, int, str], ...]
    excluded_operations: tuple[str, ...]

    @staticmethod
    def from_fixture(*, path: Path) -> _Contract:
        """Construct the complete contract from one closed JSON fixture.

        Parameters
        ----------
        path
            Existing contract fixture path.

        Returns
        -------
        _Contract
            Complete immutable compatibility contract.
        """
        values: object = json.loads(path.read_text(encoding="utf-8"))
        if type(values) is not dict:
            raise TypeError("contract fixture must be an object")
        if values.get("schema") != (
            "projectkoios.bootstrap.workflow-external-effect-contract:1"
        ):
            raise ValueError("contract fixture schema is invalid")
        route: object = values.get("route")
        excluded: object = values.get("excludedOperations")
        if type(route) is not list or type(excluded) is not list:
            raise TypeError("contract fixture collections are invalid")
        outcomes: list[tuple[str, int, str]] = []
        for entry in route:
            if type(entry) is not dict:
                raise TypeError("contract route entry must be an object")
            kind: object = entry.get("kind")
            attempt: object = entry.get("attempt")
            outcome: object = entry.get("outcome")
            if (
                type(kind) is not str
                or type(attempt) is not int
                or type(outcome) is not str
            ):
                raise TypeError("contract route entry values are invalid")
            outcomes.append((kind, attempt, outcome))
        if any(type(operation) is not str for operation in excluded):
            raise TypeError("excluded operations are invalid")
        merged_revision: object = values.get("authoritativeMergedRevision")
        source_revision: object = values.get("localSourceRevision")
        source_tree: object = values.get("sourceTree")
        if any(
            type(identity) is not str
            for identity in (
                merged_revision,
                source_revision,
                source_tree,
            )
        ):
            raise TypeError("contract source identities are invalid")
        return _Contract(
            merged_revision=merged_revision,
            source_revision=source_revision,
            source_tree=source_tree,
            outcomes=tuple(outcomes),
            excluded_operations=tuple(excluded),
        )

    def outcome_for(self, *, request: DevelopmentEffectRequest) -> str:
        """Return the exact fake facility outcome for one Workflow request.

        Parameters
        ----------
        request
            Exact committed Workflow development-effect request.

        Returns
        -------
        str
            Closed fake facility outcome value.

        Raises
        ------
        KeyError
            The request is outside the pinned deterministic route.
        """
        for kind, attempt, outcome in self.outcomes:
            if request.kind.value == kind and request.attempt == attempt:
                return outcome
        raise KeyError("request is outside the fake effect contract")


_CONTRACT: Final = _Contract.from_fixture(path=_FIXTURE_PATH)


class _FakeBootstrapFacility:
    """Retain primitive fake observations and ordered adapter-call evidence."""

    __slots__ = ("calls", "observations")

    def __init__(self) -> None:
        """Create one empty disposable fake facility authority."""
        self.calls: list[tuple[str, str]] = []
        self.observations: dict[str, str] = {}


class _BootstrapEffectAdapter(DevelopmentEffectPort):
    """Map exact Workflow requests to fake Bootstrap facility observations."""

    __slots__ = ("_contract", "_facility")

    def __init__(
        self, *, contract: _Contract, facility: _FakeBootstrapFacility
    ) -> None:
        """Bind one immutable contract and disposable fake facility."""
        self._contract = contract
        self._facility = facility

    def observe(
        self, *, request: DevelopmentEffectRequest
    ) -> DevelopmentEffectResult | None:
        """Observe one exact request without entering an external effect."""
        request_identity: str = request.identity.value
        self._facility.calls.append(("observe", request_identity))
        outcome: str | None = self._facility.observations.get(request_identity)
        return (
            None
            if outcome is None
            else self._result(request=request, outcome=outcome)
        )

    def dispatch(
        self, *, request: DevelopmentEffectRequest
    ) -> DevelopmentEffectResult:
        """Record one first fake dispatch and reject every redispatch call."""
        request_identity: str = request.identity.value
        self._facility.calls.append(("dispatch", request_identity))
        if request_identity in self._facility.observations:
            raise AssertionError("completed fake effect was redispatched")
        outcome: str = self._contract.outcome_for(request=request)
        self._facility.observations[request_identity] = outcome
        return self._result(request=request, outcome=outcome)

    def _result(
        self, *, request: DevelopmentEffectRequest, outcome: str
    ) -> DevelopmentEffectResult:
        """Construct one Workflow result from a primitive fake observation.

        Parameters
        ----------
        request
            Exact request whose identity is retained by Workflow.
        outcome
            Closed primitive outcome observed at the fake facility.

        Returns
        -------
        DevelopmentEffectResult
            Nominal Workflow result correlated to ``request``.
        """
        return DevelopmentEffectResult(
            request_identity=request.identity,
            outcome=DevelopmentEffectOutcome(outcome),
        )


class _RejectingBootstrapEffectAdapter(DevelopmentEffectPort):
    """Reject every Bootstrap facility access attempted during replay."""

    def observe(
        self, *, request: DevelopmentEffectRequest
    ) -> DevelopmentEffectResult | None:
        """Fail if Workflow replay attempts external observation."""
        del request
        raise AssertionError("Workflow replay observed a Bootstrap facility")

    def dispatch(
        self, *, request: DevelopmentEffectRequest
    ) -> DevelopmentEffectResult:
        """Fail if Workflow replay attempts external dispatch."""
        del request
        raise AssertionError("Workflow replay dispatched a Bootstrap effect")


class _ConflictOnceRuntimeHistory(WorkflowRuntimeRepository):
    """Inject one Workflow result-retention conflict after fake completion."""

    def __init__(self, *, store: SQLiteAtomicRevisionStore) -> None:
        """Bind the Workflow store and arm one result-retention conflict."""
        super().__init__(store)
        self.reject_effect_result: bool = True

    def append(
        self,
        event: WorkflowRuntimeEvent,
        *,
        expected_event_identity: WorkflowRuntimeEventIdentity | None,
        idempotency_identity: str,
    ) -> WorkflowEventAppendResult:
        """Reject the first result event, then delegate exact later appends."""
        if (
            self.reject_effect_result
            and event.kind is WorkflowRuntimeEventKind.EFFECT_RESULT_RETAINED
        ):
            self.reject_effect_result = False
            return WorkflowEventAppendResult(
                status=WorkflowEventAppendStatus.CONFLICT,
                event=event,
                diagnostics=("bootstrap_contract_injected_conflict",),
            )
        return super().append(
            event,
            expected_event_identity=expected_event_identity,
            idempotency_identity=idempotency_identity,
        )


class TestWorkflowExternalEffectAdapterContract:
    """Own the exact-revision Bootstrap/Workflow compatibility contract."""

    def _history(self, *, database: Path) -> WorkflowRuntimeRepository:
        """Construct a fresh Workflow-owned repository for one database."""
        store: SQLiteAtomicRevisionStore = SQLiteAtomicRevisionStore(database)
        return WorkflowRuntimeRepository(store)

    def _adapter(
        self, *, facility: _FakeBootstrapFacility
    ) -> _BootstrapEffectAdapter:
        """Construct a fresh adapter around one external fake facility."""
        return _BootstrapEffectAdapter(
            contract=_CONTRACT,
            facility=facility,
        )

    def _coordinator(
        self, *, database: Path, effects: DevelopmentEffectPort
    ) -> DevelopmentRunCoordinator:
        """Construct a fresh Workflow coordinator for restart evidence."""
        return DevelopmentRunCoordinator(
            net=DeterministicDevelopmentTaskNet(),
            engine=SnakesDevelopmentCpnEngine(),
            runtime_history=self._history(database=database),
            effects=effects,
        )

    def _task_reference(self) -> MothershipTaskReference:
        """Construct the immutable synthetic Task reference."""
        return MothershipTaskReference(
            document_identity="projectkoios.tasks.bootstrap-workflow-contract",
            document_version="1.0.0",
            task_identity="fake-external-effect-observation",
            canonical_sha256="b" * 64,
        )

    def _complete_route(
        self,
        *,
        database: Path,
        facility: _FakeBootstrapFacility,
        run: WorkflowRunIdentity,
    ) -> DevelopmentRunCoordinatorResult:
        """Complete the deterministic route through fresh collaborators."""
        started: DevelopmentRunCoordinatorResult = self._coordinator(
            database=database,
            effects=self._adapter(facility=facility),
        ).start(
            task_reference=self._task_reference(),
            run_identity=run,
        )
        assert started.status is DevelopmentRunCoordinatorStatus.STARTED
        for _route_entry in _CONTRACT.outcomes:
            dispatched: DevelopmentRunCoordinatorResult = self._coordinator(
                database=database,
                effects=self._adapter(facility=facility),
            ).advance(run_identity=run)
            assert (
                dispatched.status
                is DevelopmentRunCoordinatorStatus.DISPATCH_COMMITTED
            )
            settled: DevelopmentRunCoordinatorResult = self._coordinator(
                database=database,
                effects=self._adapter(facility=facility),
            ).settle_effect(run_identity=run)
            assert (
                settled.status
                is DevelopmentRunCoordinatorStatus.EFFECT_RESULT_RETAINED
            )
            admitted: DevelopmentRunCoordinatorResult = self._coordinator(
                database=database,
                effects=self._adapter(facility=facility),
            ).advance(run_identity=run)
            assert (
                admitted.status
                is DevelopmentRunCoordinatorStatus.ADMISSION_COMMITTED
            )
        return self._coordinator(
            database=database,
            effects=self._adapter(facility=facility),
        ).advance(run_identity=run)

    def test__contract__pins_exact_source_and_excludes_cancellation(
        self,
    ) -> None:
        """Require exact source origins and no-cancellation seam."""
        workflow_root: Path = Path(
            os.environ["PROJECTKOIOS_WORKFLOW_CONTRACT_ROOT"]
        ).resolve(strict=True)
        assert os.environ["PROJECTKOIOS_WORKFLOW_MERGED_REVISION"] == (
            _CONTRACT.merged_revision
        )
        assert os.environ["PROJECTKOIOS_WORKFLOW_SOURCE_REVISION"] == (
            _CONTRACT.source_revision
        )
        assert os.environ["PROJECTKOIOS_WORKFLOW_SOURCE_TREE"] == (
            _CONTRACT.source_tree
        )
        declarations: tuple[type[object], ...] = (
            DevelopmentEffectPort,
            DevelopmentRunCoordinator,
            DevelopmentEffectRequest,
            DevelopmentEffectResult,
        )
        for declaration in declarations:
            source: Path = Path(inspect.getfile(declaration)).resolve(
                strict=True
            )
            assert source.is_relative_to(workflow_root)
        assert DevelopmentEffectPort.__abstractmethods__ == {
            "dispatch",
            "observe",
        }
        assert "cancel" in _CONTRACT.excluded_operations
        assert not hasattr(DevelopmentEffectPort, "cancel")
        assert not hasattr(DevelopmentRunCoordinator, "cancel")

    def test__adapter__restarts_without_storing_workflow_state(
        self,
        tmp_path: Path,
    ) -> None:
        """Reconstruct every collaborator while Workflow alone stores state."""
        bootstrap_root: Path = Path(
            os.environ["PROJECTKOIOS_BOOTSTRAP_CONTRACT_ROOT"]
        ).resolve(strict=True)
        production_source_paths: tuple[Path, ...] = tuple(
            (bootstrap_root / "python/src/projectkoios/bootstrap").rglob("*.py")
        )
        assert all(
            "projectkoios.workflow" not in source.read_text(encoding="utf-8")
            for source in production_source_paths
        )

        database: Path = tmp_path / "workflow-owned-state.sqlite"
        facility: _FakeBootstrapFacility = _FakeBootstrapFacility()
        terminal: DevelopmentRunCoordinatorResult = self._complete_route(
            database=database,
            facility=facility,
            run=WorkflowRunIdentity("bootstrap-contract-restart"),
        )

        assert (
            terminal.status
            is DevelopmentRunCoordinatorStatus.HUMAN_DECISION_REQUIRED
        )
        identities: tuple[str, ...] = tuple(facility.observations)
        expected_calls: tuple[tuple[str, str], ...] = tuple(
            call
            for identity in identities
            for call in (("observe", identity), ("dispatch", identity))
        )
        assert len(identities) == 4
        assert tuple(facility.calls) == expected_calls
        assert all(
            type(value) is str for value in facility.observations.values()
        )
        assert _BootstrapEffectAdapter.__slots__ == (
            "_contract",
            "_facility",
        )
        loaded: WorkflowHistoryLoadResult = self._history(
            database=database
        ).load("bootstrap-contract-restart")
        assert loaded.history is not None
        assert len(loaded.history.events) == 13

    def test__adapter__does_not_redispatch_an_uncertain_completed_effect(
        self,
        tmp_path: Path,
    ) -> None:
        """Observe an uncertain completion without a second dispatch call."""
        database: Path = tmp_path / "workflow-owned-conflict-state.sqlite"
        facility: _FakeBootstrapFacility = _FakeBootstrapFacility()
        run: WorkflowRunIdentity = WorkflowRunIdentity(
            "bootstrap-contract-uncertain"
        )
        store: SQLiteAtomicRevisionStore = SQLiteAtomicRevisionStore(database)
        conflicted_history: _ConflictOnceRuntimeHistory = (
            _ConflictOnceRuntimeHistory(store=store)
        )
        coordinator: DevelopmentRunCoordinator = DevelopmentRunCoordinator(
            net=DeterministicDevelopmentTaskNet(),
            engine=SnakesDevelopmentCpnEngine(),
            runtime_history=conflicted_history,
            effects=self._adapter(facility=facility),
        )
        started: DevelopmentRunCoordinatorResult = coordinator.start(
            task_reference=self._task_reference(),
            run_identity=run,
        )
        assert started.status is DevelopmentRunCoordinatorStatus.STARTED
        dispatched: DevelopmentRunCoordinatorResult = coordinator.advance(
            run_identity=run
        )
        assert (
            dispatched.status
            is DevelopmentRunCoordinatorStatus.DISPATCH_COMMITTED
        )

        conflicted: DevelopmentRunCoordinatorResult = coordinator.settle_effect(
            run_identity=run
        )
        recovered: DevelopmentRunCoordinatorResult = self._coordinator(
            database=database,
            effects=self._adapter(facility=facility),
        ).settle_effect(run_identity=run)

        assert conflicted.status is DevelopmentRunCoordinatorStatus.CONFLICT
        assert (
            recovered.status
            is DevelopmentRunCoordinatorStatus.EFFECT_RESULT_RETAINED
        )
        request_identity: str = next(iter(facility.observations))
        assert facility.calls == [
            ("observe", request_identity),
            ("dispatch", request_identity),
            ("observe", request_identity),
        ]

    def test__adapter__replay_performs_no_bootstrap_effect(
        self,
        tmp_path: Path,
    ) -> None:
        """Replay retained Workflow state with zero Bootstrap effect access."""
        database: Path = tmp_path / "workflow-owned-replay-state.sqlite"
        facility: _FakeBootstrapFacility = _FakeBootstrapFacility()
        run: WorkflowRunIdentity = WorkflowRunIdentity(
            "bootstrap-contract-replay"
        )
        terminal: DevelopmentRunCoordinatorResult = self._complete_route(
            database=database,
            facility=facility,
            run=run,
        )
        assert terminal.state is not None

        replayed: DevelopmentRunCoordinatorResult = self._coordinator(
            database=database,
            effects=_RejectingBootstrapEffectAdapter(),
        ).replay(run_identity=run)

        assert replayed.status is DevelopmentRunCoordinatorStatus.REPLAYED
        assert replayed.state is not None
        assert replayed.state == terminal.state
        outcomes: tuple[DevelopmentEffectOutcome, ...] = tuple(
            result.outcome for result in replayed.state.results
        )
        assert outcomes == (
            DevelopmentEffectOutcome.COMPLETED,
            DevelopmentEffectOutcome.CHANGES_REQUIRED,
            DevelopmentEffectOutcome.COMPLETED,
            DevelopmentEffectOutcome.NO_BLOCKING_FINDINGS,
        )
