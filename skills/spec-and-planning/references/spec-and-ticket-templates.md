# Spec & Tracer-Bullet Ticket Templates

## 1. Feature Specification Template

Use when synthesizing a conversation and codebase exploration into a spec. Keep implementation decisions focused on module boundaries, contracts, and schemas; avoid brittle file paths or full code snippets (unless a prototype produced a decision-dense type shape, schema, reducer, or state machine — trim to the decision-rich parts and note it came from a prototype).

```markdown
## Problem Statement

The problem that the user is facing, from the user's perspective.

## Solution

The solution to the problem, from the user's perspective.

## User Stories

Extensive numbered list covering all aspects of the feature:

1. As an <actor>, I want a <feature>, so that <benefit>

## Implementation Decisions

- Modules to build or modify
- Interfaces and API contracts modified
- Technical clarifications and architectural decisions
- Schema / state-transition changes
- Specific component interactions

## Testing Decisions

- Definition of a good test for this feature (external behavior at agreed seams, not internals)
- Which modules/seams will be tested
- Prior art in the codebase (similar existing test suites)

## Out of Scope

Explicitly excluded items and deferred follow-ups.

## Further Notes

Constraints, risks, ADRs referenced, or open dependencies.
```

---

## 2. Local Ticket File Template

Write one file per ticket under `.scratch/<feature-slug>/issues/<NN>-<slug>.md`, numbered from `01` in dependency order (blockers first).

```markdown
# <NN>: <Ticket title>

**What to build:** The end-to-end behaviour this ticket makes work, from the user's perspective, not a layer-by-layer implementation list.

**Blocked by:** Numbers/titles of gating tickets, or "None (can start immediately)".

**Status:** ready-for-agent

- [ ] Acceptance criterion 1
- [ ] Acceptance criterion 2
```

---

## 3. Issue Tracker Ticket Template

Use when publishing tickets to GitHub, Linear, or another configured tracker (applying `ready-for-agent` unless instructed otherwise).

```markdown
## Parent (optional)

Parent spec/issue title and tracker reference.

## What to build

The end-to-end behaviour this ticket makes work, from the user's perspective, not a layer-by-layer implementation list.

## Acceptance criteria

- [ ] Criterion 1
- [ ] Criterion 2

## Blocked by

- Reference to each blocking ticket, or "None (can start immediately)". (Omit when using native tracker blocking links.)
```
