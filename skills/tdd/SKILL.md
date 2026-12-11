---
name: tdd
description: "Enforce strict Test-Driven Development (Red-Green-Refactor) using vertical tracer-bullet slicing, pre-agreed public seams, boundary-only mocking, and behavior-focused tests. Use whenever implementing new features, fixing bugs, refactoring behavior, writing integration tests, or working test-first — before writing any production code."
license: MIT
metadata:
  category: engineering
  version: "1.0.0"
  sources:
    - obra-superpowers/test-driven-development
    - mattpocock-skills/tdd
---

# Test-Driven Development (TDD)

Write the failing test first. Watch it fail for the right reason. Write the minimal code to pass it. Repeat one vertical slice at a time.

```
NO PRODUCTION CODE WITHOUT A FAILING TEST FIRST
```

**Core principle:** If you didn't watch the test fail against real code, you don't know if it tests the right thing. Wrote production code before the test? **Delete it** (don't keep it as "reference" or "adapt" it) and start fresh from tests.

**Exceptions (require explicit user permission):** throwaway prototypes, generated code, pure configuration files.

---

## Pre-Loop Setup: Vocabulary & Seams

1. **Match project language:** Read `GLOSSARY.md` and nearby ADRs (if present) so test names and public APIs match the project's domain vocabulary.
2. **Agree on seams up front:** A **seam** is the public boundary where behavior is observed without reaching into internals. Before writing tests, identify the candidate seams (with one line each on what they catch and what they miss) and confirm them with the user when the interface isn't already fixed.
   - If module depth or seam placement is unclear, consult the `codebase-design` skill for seam/interface vocabulary.

---

## Vertical Slicing (Tracer Bullets, Not Horizontal Dumps)

Work in **vertical slices**: one seam, one test → watch fail → one minimal implementation → watch pass → repeat.

Never **horizontal-slice** (writing a full suite of tests for imagined internals before implementing anything). Bulk upfront tests verify *imagined* shape rather than real behavior, couple to guessed structure, and resist learning from the first slice. Each test should act as a tracer bullet shaped by what the previous cycle taught you.

---

## The Red-Green-Refactor Cycle

### 1. RED — Write One Minimal Failing Test
- Test **observable behavior through public interfaces** — describe *WHAT* the caller experiences, never *HOW* internals collaborate.
- One logical behavior per test (if the test name contains `"and"`, split it).
- **Name the break** before writing the test body: what production bug would make this test fail?
- **Derive expected values independently:** use hand-checked literals or spec fixtures — never recompute expectations with the code under test or its helpers (tautological tests pass by construction).
- Use real collaborators wherever possible.

### 2. Verify RED — Mandatory
Run the targeted test and **watch it fail**:
- Confirm it fails (not errors on syntax/imports) for the **expected reason** (the feature is missing, not a typo).
- **If it passes immediately:** you are testing existing behavior or wrote a tautology — fix the test before touching production code.

### 3. GREEN — Minimal Code
Write the simplest code that makes this single test pass.
- Do not add speculative options, extra branches, future-proofing, or unrelated cleanup (YAGNI).
- Do not touch other tests to force a pass.

### 4. Verify GREEN — Mandatory
1. Run the targeted test and confirm it passes cleanly with pristine output (no unexpected warnings/errors).
2. Before declaring a slice or task complete, run the **full project test suite** (`pytest`, `npm test`, `cargo test`, etc.), not only the file you edited. Report every failing test in the suite by name, even pre-existing ones.

### 5. REFACTOR — Clean Up Safely
Only while green:
- Remove duplication, clarify names, extract cohesive helpers.
- Do **not** add new behavior during refactor; keep tests green after every cleanup.
- Defer broader cross-module refactoring to the post-implementation review stage (`code-review`), not mid-red-green speculation.

---

## Test Quality & Mocking Boundaries

Consult the supporting guides before and during the loop:
- **Mocking boundaries** — [references/mocking.md](references/mocking.md): Mock **system boundaries only** (external APIs, time/randomness, sometimes FS/DB — prefer a real test DB). Never mock your own classes or internal collaborators. Inject dependencies and prefer SDK-style interfaces over generic fetchers.
- **Behavior-focused test examples** — [references/tests.md](references/tests.md): Good integration-style tests vs. implementation-detail, side-channel DB, and tautological anti-patterns.
- **Honest test rules & Mutation Check** — [references/writing-good-tests.md](references/writing-good-tests.md):
  - Never assert on a mock itself (`expect(mock).toHaveBeenCalled...` when checking mock existence instead of real behavior).
  - Mirror complete real structures in boundary fixtures (partial mocks hide integration breaks).
  - Keep test-only cleanup/helpers in test utilities, never in production classes.
  - Avoid change-detector tests that assert constants or exact prose rather than consumer-visible behavior.
  - Before finishing, run a mental **Mutation Check**: for realistic mutations (wrong constant/branch, missing side effect, empty/nil input), verify at least one test catches each.

---

## Bug Fix Integration

Never fix a bug without a failing test first:
1. Write a minimal failing test reproducing the exact bug at a real seam (see `debugging` skill for isolating hard bugs).
2. Watch it fail.
3. Apply the minimal root-cause fix.
4. Watch it and the full suite pass.

---

## When Stuck

| Problem | Solution |
|---------|----------|
| Don't know how to test | Write the wished-for public API and assertion first; clarify the seam with your partner. |
| Test or setup is huge | Design is too coupled — simplify the interface or extract test setup helpers. |
| Must mock everything | Missing dependency injection — pass boundary clients in rather than constructing internally. |

---

## Red Flags — STOP and Start Over

- Writing production code before the test exists
- Bulk-writing all tests before implementing any slice (horizontal slicing)
- Test passes on the first run before implementation
- Keeping pre-written code "as reference" while writing tests
- Asserting on internal mocks, private methods, or recomputed expectations
- Rationalizing `"too simple to test"`, `"I already manually tested"`, or `"I'll test after"`

## Verification Checklist

- [ ] Seams agreed/confirmed before writing tests
- [ ] Every new behavior/bugfix had a failing test watched fail *first*
- [ ] Tests use public interfaces, independent literals, and boundary-only mocks
- [ ] Minimal implementation written one vertical slice at a time
- [ ] Targeted tests and full project test suite pass with clean output
- [ ] Mental mutation check passes (no unprotected branches or tautologies)
