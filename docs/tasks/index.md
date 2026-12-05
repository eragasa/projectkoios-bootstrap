# Bootstrap tasks

This directory records bounded improvement asks for the Project Koios
coordination bootstrap. An unchecked item is a proposed task, not authorization
to implement, commit, or push it.

## Priority policy

Status, technical priority, and operator authorization are separate. `Next`
identifies the selected ready task, `Later` identifies ready but unselected
work, `Deprioritized` records an explicit operator decision, and `None` means
completed work has no remaining implementation priority.

| Task or collection | Status | Current priority |
| --- | --- | --- |
| [Refresh candidate lifecycle labels](refresh-candidate-lifecycle-labels/) | Complete | None |
| [Coordination tasks](coordination/) | Mixed: complete, blocked, and deferred | No current action |
| [Build the local read-only Pi/OpenUI control console](control-console/) | Complete | None |
| [Add control-console start and stop commands](control-console-runtime/) | Complete | None |

## Next Bootstrap priority

There is currently no selected `Next` Bootstrap task.

## Task collections

- [Coordination tasks](coordination/) — coordinator startup,
  repository-session policy, cross-worktree evidence, and guarded remote
  communication.

## Applications

- [x] **Ask:** [Build the local read-only Pi/OpenUI control console](control-console/)
  as a self-hosting project and task dashboard.
- [x] **Ask:** [Add control-console start and stop commands](control-console-runtime/)
  for bounded local process management.

## Governance

- [x] **Ask:** [Refresh candidate lifecycle labels](refresh-candidate-lifecycle-labels/)
  using existing repeated-use and validation evidence.
