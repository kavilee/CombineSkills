---
name: debugging
description: "Systematic root-cause debugging and diagnosis loop for bugs, test failures, unexpected behavior, build failures, flaky tests, and performance regressions. Enforces root-cause investigation and a tight red-capable reproduction loop before any fix is proposed, followed by minimal reproduction, ranked falsifiable hypotheses, targeted instrumentation, regression-test-first fixing, defense-in-depth, and a 3-fix architectural circuit breaker. Use whenever encountering any bug, failing test, error, slowness, or unexpected behavior before proposing fixes."
license: MIT
metadata:
  category: engineering
  version: "1.0.0"
  sources:
    - obra-superpowers/systematic-debugging
    - mattpocock-skills/diagnosing-bugs
---

# Systematic Debugging & Diagnosis Loop

**Core principle:** ALWAYS find the root cause through a tight, red-capable feedback loop before attempting any fix. Symptom fixes are failure.

```
NO FIXES WITHOUT ROOT CAUSE INVESTIGATION FIRST
NO HYPOTHESISING WITHOUT A TIGHT RED-CAPABLE FEEDBACK LOOP
```

Use this process for test failures, production bugs, unexpected behavior, performance regressions, build failures, and integration issues — especially under time pressure or after a failed quick fix.

---

## Pre-Flight: Context & Secret Redaction

- Read `GLOSSARY.md` and nearby ADRs (if present) to ground module names and invariants.
- **Redact every secret** before showing commands, logs, or captured artifacts: replace credentials with `<REDACTED>`, build repro loops against environment variables, and quote only signal-carrying lines from captured headers/traces.

---

## Phase 1: Tight Feedback Loop & Root Cause Investigation

Do **not** propose fixes or speculate before completing Phase 1.

### 1. Read Errors & Check Recent Changes
- Read error messages and full stack traces carefully (line numbers, file paths, error codes — they often name the cause).
- Inspect recent changes (`git diff`, recent commits, dependency updates, config/environment differences).

### 2. Build and Tighten a Red-Capable Feedback Loop
If you have a fast, deterministic pass/fail command that goes **red on this exact bug**, bisection and hypothesis testing become mechanical. Spend disproportionate effort building it, choosing the tightest option available:

1. **Failing test** at the seam that reaches the bug (unit, integration, e2e).
2. **Curl / HTTP script** against a local dev server.
3. **CLI invocation** with a fixture input, diffing stdout against expected output.
4. **Headless browser script** (Playwright/Puppeteer) driving UI and asserting DOM/console/network.
5. **Captured trace replay** (saved payload/event log replayed in isolation).
6. **Throwaway harness** spinning up a minimal subset of the system.
7. **Property / fuzz loop** (1000+ randomized inputs for intermittent wrong-output bugs).
8. **Bisection harness** (`git bisect run`) when a regression appeared between two known commits/states.
9. **Differential loop** (old version vs. new version on identical input).
10. **HITL script** (last resort when human UI interaction is required): copy and run [scripts/hitl-loop.template.sh](scripts/hitl-loop.template.sh).

**Tighten the loop:** make it **fast** (seconds, not minutes), **sharp** (assert the user's exact symptom, not just "didn't crash"), and **deterministic** (pin time, seed RNG, isolate FS). For flaky/non-deterministic bugs, raise the reproduction rate (100x loop, stress, parallel runs, narrowed timing windows) until it reproduces reliably.

If you genuinely cannot build a loop, **stop** — list what you tried and ask the user for environment access, a redacted artifact (HAR/logs/core dump), or temporary diagnostic instrumentation.

### 3. Reproduce & Minimise
- Confirm the loop triggers the **user's exact failure mode**, not an unrelated nearby error.
- Shrink the scenario (cut inputs, callers, config, steps one at a time, re-running after each cut) until **every remaining element is load-bearing** (removing any element turns it green).

### 4. Multi-Component Instrumentation & Deep Tracing
- **Multi-layer pipelines** (e.g., CI → build → signing, API → service → DB): before guessing, log inputs, outputs, and env/config state at each component boundary, run once, and pinpoint which boundary fails.
- **Deep call-stack errors:** trace backward from symptom to original trigger and fix at the source — see [references/root-cause-tracing.md](references/root-cause-tracing.md).
- **Test pollution:** bisect which test creates unwanted files or state using [scripts/find-polluter.sh](scripts/find-polluter.sh).
- **Flaky timing tests:** replace arbitrary `sleep`/`setTimeout` delays with condition polling — see [references/condition-based-waiting.md](references/condition-based-waiting.md) and [references/condition-based-waiting-example.ts](references/condition-based-waiting-example.ts).

**Phase 1 Exit Criterion:** You can name **one concrete, agent-runnable command** you have already executed that deterministically goes red on the minimised symptom.

---

## Phase 2: Pattern Analysis & Ranked Hypotheses

1. **Compare working vs. broken:** Find similar working code in the codebase, read reference implementations completely (never skim), and list every difference — code, dependencies, config, and environment.
2. **Generate 3–5 ranked, falsifiable hypotheses** before testing any of them (avoid anchoring on the first plausible guess). Each must state a concrete prediction:
   > *"If `<X>` is the cause, then `<changing Y>` will make the bug disappear / `<changing Z>` will make it worse."*
   Discard vibes that cannot state a falsifiable prediction.
3. **Share the ranked list** with the user when helpful (they often spot eliminated paths or recent deploys immediately), without blocking if they are away.

---

## Phase 3: Targeted Instrumentation & Hypothesis Testing

Probe one hypothesis and **one variable at a time**:

- **Tool preference:** Debugger / REPL breakpoint > targeted boundary logs > never "log everything and grep".
- **Tag every temporary debug log** with a unique prefix (e.g., `[DEBUG-a4f2]`) so cleanup is a single `grep`.
- **Performance regressions:** Establish a baseline measurement (`performance.now()`, profiler, query plan) before changing anything, then bisect. Measure first, fix second.
- If a hypothesis is falsified, **revert the probe** and test the next ranked hypothesis — never stack untested changes on top of each other.
- If you don't understand a subsystem, state `"I don't understand X"` and investigate or ask rather than guessing.

---

## Phase 4: Root-Cause Fix, Regression Test & Defense-in-Depth

### 1. Capture a Failing Regression Test First
Write the regression test **before applying the fix**, at a **correct seam** (a public call-site boundary that exercises the real bug pattern).
- Watch it fail for the expected reason.
- If no correct seam exists (e.g., only a shallow mocked unit test is possible), **report that architectural gap explicitly** — do not create false confidence.

### 2. Implement a Single Fix & Add Defense-in-Depth
- Fix the **root cause at the source**, one change at a time. No bundled refactoring or "while I'm here" edits.
- Where invalid data bypassed a check, add layered validation (entry boundary, business logic, environment guards, debug forensics) so the bug becomes structurally impossible — see [references/defense-in-depth.md](references/defense-in-depth.md).

### 3. The 3-Fix Architectural Circuit Breaker
- If a fix fails and you have tried **< 3 fixes**: return to Phase 1 and re-analyze with the new evidence.
- If **≥ 3 fixes have failed**: **STOP.** Do **not** attempt Fix #4. Pattern signals (each fix exposes coupling or breaks something elsewhere, or requires sprawling workarounds) mean the **architecture is wrong**, not the hypothesis. Discuss fundamentals with the user before proceeding.

---

## Phase 5: Cleanup & Verification

Before claiming the bug is resolved:

- [ ] Original (un-minimised) Phase 1 feedback loop passes cleanly
- [ ] Regression test passes, and the full test suite passes (no regressions)
- [ ] All `[DEBUG-...]` instrumentation removed (`grep` for the prefix)
- [ ] Any throwaway repro harnesses deleted (or moved to a clearly marked debug location)
- [ ] Root cause / confirmed hypothesis recorded in the commit or PR message

---

## Red Flags & Common Rationalizations

| Excuse | Reality |
|--------|---------|
| "Quick fix for now, investigate later" | Symptom fixes mask root causes and guarantee rework. |
| "Issue is simple, skip the process" | Simple bugs still have root causes; the loop takes minutes. |
| "Just try changing X and see" / multiple fixes at once | Can't isolate what worked and often introduces new bugs. |
| "I'll write the test after confirming the fix" | Untested fixes don't stick; watching the test fail proves it catches the bug. |
| "One more fix attempt" (after 2+ failures) | 3+ failed fixes = architectural defect. Stop and question fundamentals. |

If systematic investigation proves the issue is genuinely external/environmental (not a code defect), document everything investigated, add resilient handling (retry/timeout/clear error), and add diagnostic logging.
