# Local technical-recommendation skill and prompts

## Lifecycle

**First-use local candidate.** The skill and prompt templates are intentionally
repository-local while their usefulness and failure modes are evaluated. They
do not modify global Pi instructions.

## Purpose

The candidate helps the agent make one evidence-backed recommendation for
material architecture, prioritization, comparison, and critique questions. It
is intended to reduce agreement and recency bias without adding a decision
engine or forcing a checklist onto routine work.

## Components

- `.agents/skills/technical-recommendation/SKILL.md` contains the detailed
  recommendation discipline and routing description.
- `.pi/prompts/recommend.md` provides the explicit `/recommend` command.
- `.pi/prompts/next.md` provides a Bootstrap-specific `/next` command that runs
  `scripts/task-context` before asking for a priority recommendation. Its
  deterministic pre-step requires the installed `pi-prompt-template-model`
  extension; without that extension, run task-context explicitly before using
  `/recommend`.

The skill may load automatically when its description matches the request. The
slash commands provide an explicit path when recommendation quality matters or
automatic skill selection is uncertain.

## Boundaries

- The candidate does not make product-value or protected operator decisions.
- It does not authorize implementation, commits, pushes, delegation, or remote
  mutation.
- It does not persist decisions, scores, queues, conversations, or task state.
- It does not require every response to use a formal review template.
- `/next` ranks Bootstrap work only; owner-repository claims still require that
  repository's own task-context preflight.

## Evaluation

Evaluate the candidate against bounded cases:

- an item explicitly described as “later” is recorded but not promoted to next;
- “what next?” uses task and live-state evidence rather than conversational
  recency;
- an exploratory directory-layout question does not trigger mutation before a
  recommended topology is stated;
- the response names one recommendation and explains why the strongest
  alternative ranks lower; and
- technical priority remains separate from required operator authorization.

Retain the candidate locally until repeated use shows that it improves decisions
without creating unnecessary ceremony. Promotion to global operator tooling
requires separate evidence and explicit acceptance of that owner.
