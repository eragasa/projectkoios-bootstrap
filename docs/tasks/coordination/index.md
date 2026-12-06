# Coordination tasks

This collection records bounded tasks for Project Koios coordinator startup,
repository-session launch policy, cross-worktree evidence, and guarded remote
communication. An unchecked item is a proposed or deferred task, not authority
to implement, commit, or push it.

## Priority policy

Status, technical priority, and operator authorization are separate facts.
`Next` identifies the selected ready task, `Later` identifies ready work that is
not selected, `Deprioritized` records an explicit operator decision, and
`None` means completed work has no remaining implementation priority. A task
entry never grants mutation authority.

There is currently no `Next` coordination task.

| Domain | Task | Status | Current priority |
| --- | --- | --- | --- |
| Coordinator startup | [Add a Herdr version preflight](herdr-version-preflight/) | Complete | None |
| Coordinator startup | [Shorten the coordinator startup prompt](shorten-coordinator-startup-prompt/) | Complete | None |
| Repository sessions | [Keep one repository-session implementation](deduplicate-repository-session-launcher/) | Complete | None |
| Repository sessions | [Prevent duplicate named sessions](prevent-duplicate-session-names/) | Complete | None |
| Repository sessions | [Add repository-session dry-run output](repository-session-dry-run/) | Complete | None |
| Coordination reliability | [Verify task context across linked worktrees](task-context-preflight/) | Complete | None |
| Coordination reliability | [Track response-required remote sessions](track-remote-session-responses/) | Blocked | Deprioritized |
| Coordination reliability | [Harden the coordination guard for linked worktrees](harden-linked-worktree-coordination-guard/) | Deferred | Deprioritized |

## Task checklist

### Coordinator startup

- [x] **Ask:** [Add a Herdr version preflight](herdr-version-preflight/)
  before starting the coordinator or creating a repository tab.
- [x] **Ask:** [Shorten the coordinator startup prompt](shorten-coordinator-startup-prompt/)
  and leave durable policy in `AGENTS.md` and the repository map.

### Repository sessions

- [x] **Ask:** [Keep one repository-session implementation](deduplicate-repository-session-launcher/)
  behind a thin executable wrapper.
- [x] **Ask:** [Prevent duplicate named sessions](prevent-duplicate-session-names/)
  before creating another `<repository>:<task>` tab.
- [x] **Ask:** [Add repository-session dry-run output](repository-session-dry-run/)
  so launch identity and commands can be inspected before creating a remote
  session.

### Coordination reliability

- [x] **Ask:** [Verify task context across linked worktrees](task-context-preflight/)
  before next-task claims, missing-task claims, duplicate-task creation, or
  owner rerouting, with separate bounded physical-scan and unique-content
  accounting for repositories with many repeated worktrees.
- [ ] **Ask:** [Track response-required remote sessions](track-remote-session-responses/)
  so delivery is not mistaken for a reply or completed work. This task is
  blocked and currently deprioritized.
- [ ] **Ask:** [Harden the coordination guard for linked worktrees](harden-linked-worktree-coordination-guard/)
  while retaining one-recipient request scope. This task is deferred and has no
  current action.
