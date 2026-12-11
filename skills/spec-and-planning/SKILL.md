---
name: spec-and-planning
description: "End-to-end engineering specification, breakdown, and disciplined execution workflow: (1) synthesize discussions into structured specs with agreed testing seams, (2) break specs into dependency-graphed tracer-bullet tickets or bite-sized TDD implementation plans, and (3) execute specs/tickets/plans via parallel worktree subagents or ledger-backed inline execution with rulings and verification checkpoints. Use when turning a discussion or design into a spec, slicing work into vertical tickets, writing a detailed implementation plan before coding, or executing a spec, ticket set, or plan."
license: MIT
metadata:
  category: engineering
  version: "1.0.0"
  sources:
    - mattpocock-skills/to-spec
    - mattpocock-skills/to-tickets
    - mattpocock-skills/implement-spec
    - mattpocock-skills/implement
    - obra-superpowers/writing-plans
    - obra-superpowers/executing-plans
---

# Spec & Planning Workflow

An end-to-end pipeline from problem understanding to verified code:

```
Stage 1: Spec Synthesis  →  Stage 2: Breakdown (Tickets or Plan)  →  Stage 3: Disciplined Execution  →  Stage 4: Review & Finish
```

Enter at the stage matching what already exists (e.g., skip Stage 1 if you already have a spec; enter at Stage 3 if you already have an approved plan or ticket graph).

---

## Stage 1: Synthesize the Specification

Turn existing conversation context and codebase understanding into a clear spec **without re-interviewing the user** on things already discussed.

1. **Explore & ground vocabulary:** Inspect the relevant codebase areas. Use `GLOSSARY.md` domain terms and respect nearby ADRs.
2. **Agree on testing seams:** Propose the public seams where the feature will be tested (prefer existing seams and the highest boundary possible; ideally one seam, as few as needed). Confirm these seams with the user before locking the spec.
3. **Write & publish the spec:** Use the template in [references/spec-and-ticket-templates.md](references/spec-and-ticket-templates.md) (`Problem Statement`, `Solution`, extensive `User Stories`, `Implementation Decisions`, `Testing Decisions`, `Out of Scope`, `Further Notes`). Avoid brittle file paths or full code snippets (except trimmed, decision-dense prototype schemas/types/state machines). Publish to the configured issue tracker (with `ready-for-agent` label if applicable) or save in the repo's spec directory.

---

## Stage 2: Break Down into Tickets or a Bite-Sized Plan

Choose **Path A** for multi-ticket / tracker-driven / parallel feature delivery, or **Path B** for single-branch step-by-step TDD planning (or both: tickets first, then a bite-sized plan per complex ticket).

### Path A: Tracer-Bullet Ticket Graph
1. **Prefactor first if needed:** *"Make the change easy, then make the easy change."*
2. **Draft vertical tracer-bullet slices:** Each ticket cuts a narrow, **complete end-to-end path** across every layer (schema, API, UI, tests), is independently demoable/verifiable, and fits in a single fresh context window. Never split into horizontal single-layer tickets.
   - **Exception — Wide Refactors:** Mechanical high-blast-radius changes (renaming a column, retyping a shared symbol across hundreds of callers) cannot slice vertically. Sequence them as **Expand → Batched Migrate → Contract** so CI stays green batch to batch (or onto a shared integration branch).
3. **Declare blocking edges:** Record what gates each ticket (`Blocked by`), forming a DAG whose unblocked nodes are the runnable **frontier**.
4. **Confirm & publish:** Present Title, Blocked by, and What it delivers to the user; tune granularity and edges until approved. Publish one file per ticket (`.scratch/<slug>/issues/<NN>-<slug>.md`) or tracker sub-issues using [references/spec-and-ticket-templates.md](references/spec-and-ticket-templates.md). Do not close parent specs.

### Path B: Bite-Sized Implementation Plan
Save to `docs/superpowers/plans/YYYY-MM-DD-<feature-name>.md` (unless overridden).

1. **Scope check:** If the spec covers multiple independent subsystems, split into separate per-subsystem plans.
2. **Map file structure & decomposition:** Split by responsibility (not technical layer) with clear interfaces; prefer small, focused files unless repo conventions dictate otherwise.
3. **Right-size tasks & steps:** Each task is the smallest unit carrying its own test cycle and reviewer gate, with explicit `Files` and `Interfaces` (`Consumes` / `Produces`). Each step is one verifiable TDD action: write failing test → watch fail → implement minimal code → watch pass → commit.
4. **Author using template & Review Focus:** Include `Goal`, `Architecture`, `Tech Stack`, `Spec`, verbatim `Global Constraints`, and `Review Focus` (up to 5 implicit failure modes/edge inputs pinned by tests). See [references/plan-template.md](references/plan-template.md).
5. **Run the 5-Point Self-Review:** Verify spec coverage, unambiguous steps (no `"TBD"` or full-code transcripts), cross-task type consistency, Review Focus coverage, and proportion.
6. **Execution Handoff:** Ask the user to review the plan and confirm execution mode:
   - **Subagent-driven** (`subagent-driven-development`): fresh implementer + per-task reviewer per task + final branch review (best for larger/parallelizable plans).
   - **Inline / Native** (Stage 3 Mode B below): sequential in-session execution with a durable ledger + TDD + final whole-branch review (lowest token cost, ideal when tasks are sequential or subagents are unavailable).

---

## Stage 3: Disciplined Execution

Never start implementation on `main`/`master` without explicit user consent; use an isolated worktree (`using-git-worktrees`) whenever appropriate.

### Mode A: Spec & Ticket Graph Execution (Multi-Ticket or Single-Ticket)
- **Single ticket / direct spec:** Fetch ticket + spec, confirm title, implement via the `tdd` skill at pre-agreed seams, run typechecking + targeted tests continuously and the full suite at the end, commit, run `code-review`, and commit fixes.
- **Full ticket graph (`implement-spec`):**
  1. *(Optional)* Dispatch an **exploration subagent** to write shared codebase/doc research notes outside the repo so implementers stay focused.
  2. Create a single **integration branch** (open a draft PR referencing the spec/tickets after the first merge if the repo uses PRs).
  3. Work the **frontier** of unblocked tickets in parallel: launch a fresh **implementer subagent** per unblocked ticket in its own worktree based on the integration branch. Communicate via sparse **context pointers** (spec, ticket, research notes, commits). Each implementer builds with `tdd` and merges the integration branch tip before reporting done.
  4. Land completed branches onto the integration branch via a **merger subagent**, then immediately launch newly unblocked frontier tickets.
  5. When all tickets land, run `code-review` on the integration branch, fix findings in a fresh implementer subagent, update/mark PR ready (or close tickets per tracker rules), and clean up implementer worktrees.

### Mode B: Ledger-Backed Inline Plan Execution
When executing a bite-sized plan directly in the current session:

1. **Setup & durable ledger:**
   - Initialize the shared plan workspace (`../subagent-driven-development/scripts/sdd-workspace PLAN_FILE` or inspect `<repo-root>/.superpowers/sdd/<plan-basename>/progress.md`). After context compaction, **trust `progress.md` and `git log` over memory** — never re-run tasks marked `Task <N>: complete`.
   - Read the plan, `Global Constraints`, and the `Spec` (binding authority). Load the `tdd` skill before Task 1.
   - Run a **pre-flight interface scan** across `Consumes`/`Produces` blocks and record any conflicts + rulings in the ledger (`Pre-flight: no shared interfaces` if none).
2. **Continuous execution & Rulings, not stalls:**
   - Do **not** pause between tasks for progress check-ins or `"should I continue?"`.
   - Stop **only** for: (a) irreversible/destructive actions, (b) security-sensitive operations, (c) external side effects (push to shared branch, merge, publish), or (d) a plan so broken every path is a guess.
   - Resolve minor ambiguities/plan defects against the spec and record in the ledger:
     `Ruling: <what you decided> — <why> — <what it costs if wrong>`.
3. **Per-task loop:**
   - **Start:** Run `bash scripts/task-start PLAN_FILE N` (extracts brief + records `BASE` commit SHA). Read the brief every time.
   - **Work steps in RED→GREEN order:** Write failing test first, run and compare every `Expected:` output.
     - Matches → next step.
     - Code wrong → use `debugging` skill (find root cause; never patch symptoms).
     - Plan wrong → rule smallest spec-compliant fix and ledger `Task <N>: Ruling: ...`.
   - **Commit** per plan steps; verify the completion contract (every brief test ran and read, every `Expected:` matched, every deviation ruled).
   - **Close:** Run `bash scripts/task-done PLAN_FILE N BASE -- <test command>` (logs output, verifies exit 0, appends `Task <N>: complete (...)` to `progress.md`). Only a passing `task-done` closes the task.

---

## Stage 4: Final Review, Verification & Finish

1. **Whole-branch review:** Generate a review package (or diff since merge-base) and run `code-review` via a fresh reviewer subagent (including `Spec`, `Review Focus`, and ledger `Ruling:` lines). If no subagent tool exists, perform a separate self-review pass and record `Final review: self-review (no subagent tool)` in the ledger and final message.
2. **Re-grade & fix in ONE TDD pass:** Grade every finding (including `"Declined to judge"` items) by real-world user impact — not spec silence.
   - **Critical & Important:** Fix in one pass; every fix requires a `RED→GREEN` test + full suite pass (`Final: fixed <finding> — <test> RED→GREEN, suite N/N`).
   - **Minor:** Defer to ledger (`Final: minor (deferred): <one-liner>`).
   - Unfixed findings become explicit `Final: Ruling:` entries.
3. **Handoff & cleanup:** Report exhaustive `Rulings I made` and `Deferred minors` to the user, remove the temporary `.superpowers/sdd/<plan>` workspace once clean and committed, and finish via `finishing-a-development-branch` (or `verification-before-completion`).
