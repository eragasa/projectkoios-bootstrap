---
description: Recommend the next Bootstrap task from current task-context evidence
argument-hint: "[additional constraints]"
deterministic:
  run: ./scripts/task-context --repository-root .
  handoff: always
  timeout: 60000
---

Use the repository-local `technical-recommendation` skill. Read
`.agents/skills/technical-recommendation/SKILL.md` if it is not already loaded.

The deterministic output above is current Bootstrap task-context evidence.
Inspect the authoritative task documents and live-session evidence needed to
interpret it. Rank actual ready work; do not infer priority from the latest
conversational subject. Keep technical priority separate from authorization.

Additional constraints:

$@
