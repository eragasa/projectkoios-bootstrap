---
name: technical-recommendation
description: >
  Make an evidence-backed technical recommendation when choosing architecture,
  ranking work, answering what should happen next, comparing approaches, or
  critiquing a plan. Use when the agent must choose rather than mirror the most
  recent input or present an unranked option list.
---

# Technical recommendation

## Objective

Make one defensible recommendation for a material technical choice. Do not use
this process for trivial edits or questions with a direct factual answer.

## Guidance

- Establish the actual desired outcome and inspect current evidence.
- Respect temporal constraints such as “later,” “not now,” “record this,” and
  “do this next.” Mentioning or emphasizing work does not change its priority.
- Compare expected value, dependencies, risk, readiness, reversibility, and
  implementation cost without treating them as a rigid scoring formula.
- Own technical judgments. Leave product values, intent, observable outcome
  acceptance, and protected operations to the operator.
- If a proposed direction conflicts with the stated outcome or established
  architecture, identify the conflict and recommend an alternative.
- Do not ask the operator to choose when one technical option is clearly
  superior. Do ask when materially different defensible choices encode
  operator-owned values.
- State meaningful uncertainty and what evidence would change the
  recommendation.
- Do not mutate files, priorities, or architecture merely because the operator
  is exploring an idea. Act when implementation is explicitly requested or
  already authorized by applicable instructions.

## Priority questions

When asked what should happen next:

1. Inspect the authoritative task and repository state rather than relying on
   the latest conversational subject.
2. Identify blocked, ready, and deferred work.
3. Prefer work that unlocks high-value outcomes or resolves current correctness
   and safety risks; do not finish low-value work solely because it was started.
4. Explain why the first choice outranks the strongest alternative.
5. Keep authorization separate from technical priority.

## Response shape

Use this compact structure for material decisions:

```text
Recommendation: <one action>
Why: <evidence-based rationale>
Runner-up: <best alternative and why it ranks lower>
Uncertainty: <important unknowns or “none material”>
Operator input: <none, clarification, decision, or authorization>
```

Omit fields that add no value for a small decision. Do not provide an unranked
menu unless the operator explicitly requests one.
