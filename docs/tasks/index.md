# Bootstrap tasks

This directory records bounded improvement asks for the Project Koios
coordination bootstrap. An unchecked item is a proposed task, not authorization
to implement, commit, or push it.

## Next Bootstrap priority

- [ ] **Ask:** [Refresh candidate lifecycle labels](refresh-candidate-lifecycle-labels/)
  using existing repeated-use and validation evidence.

## Coordination harness

- [x] **Ask:** [Build the local read-only Pi/OpenUI control console](control-console/)
  as a self-hosting project and task dashboard.
- [x] **Ask:** [Keep one repository-session implementation](deduplicate-repository-session-launcher/)
  behind a thin executable wrapper.
- [x] **Ask:** [Add a Herdr version preflight](herdr-version-preflight/)
  before starting the coordinator or creating a repository tab.
- [x] **Ask:** [Prevent duplicate named sessions](prevent-duplicate-session-names/)
  before creating another `<repository>:<task>` tab.
- [x] **Ask:** [Add repository-session dry-run output](repository-session-dry-run/)
  so launch identity and commands can be inspected before creating a remote
  session.
- [x] **Ask:** [Verify task context across linked worktrees](task-context-preflight/)
  before next-task claims, missing-task claims, duplicate-task creation, or
  owner rerouting.
- [ ] **Ask:** [Track response-required remote sessions](track-remote-session-responses/)
  so delivery is not mistaken for a reply or completed work. This task is
  blocked and currently deprioritized.
- [ ] **Ask:** [Harden the coordination guard for linked worktrees](harden-linked-worktree-coordination-guard/)
  while retaining one-recipient request scope. This task is deferred and has no
  current action.
- [x] **Ask:** [Shorten the coordinator startup prompt](shorten-coordinator-startup-prompt/)
  and leave durable policy in `AGENTS.md` and the repository map.
- [ ] **Ask:** [Refresh candidate lifecycle labels](refresh-candidate-lifecycle-labels/)
  using existing repeated-use and validation evidence.
