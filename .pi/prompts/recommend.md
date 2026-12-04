---
description: Make one evidence-backed technical recommendation
argument-hint: "<question or decision>"
---

Use the repository-local `technical-recommendation` skill. Read
`.agents/skills/technical-recommendation/SKILL.md` if it is not already loaded.

Inspect the current evidence needed for the decision rather than relying only
on the latest message. Make one recommendation, compare it with the strongest
alternative, identify meaningful uncertainty, and distinguish technical
judgment from operator-owned decisions and authorization. Every recommended
next action must be executable from the current state and name its completion
validation. Reject conditional future actions unless an existing tracked
trigger, detection mechanism, or named owner checkpoint will surface the
condition; when none exists, state that there is no current action.

Do not modify files or priorities unless the request explicitly asks for
implementation.

Question:

$@
