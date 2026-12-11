---
name: code-review
description: "Conduct rigorous code reviews and handle review feedback with technical verification. Supports two modes: (1) Giving or requesting a review — parallel two-axis review (Standards + Spec/Architecture), risk-proportional differential security and git-blame blast-radius checks, subagent reviewer dispatch, and structured PR/skill validation; (2) Receiving review feedback — anti-sycophancy technical verification, YAGNI checks, reasoned pushback, and ordered implementation. Use when reviewing a branch, PR, commit, or diff; requesting review after completing a task or feature; validating a skills PR; or responding to code review comments."
license: MIT
metadata:
  category: engineering
  version: "1.0.0"
  sources:
    - mattpocock-skills/code-review
    - obra-superpowers/requesting-code-review
    - obra-superpowers/receiving-code-review
    - minimax-skills/pr-review
    - trailofbits-skills/differential-review (distilled; full skill in packs/security-trailofbits/)
---

# Code Review

Rigorous, evidence-based code review across two complementary workflows:

1. **Mode A — Reviewing & Requesting Review:** Evaluate changes since a fixed point along separated axes (Standards vs. Spec/Architecture), triage security risk and blast radius proportionally, dispatch fresh-context reviewer subagents, and run structured PR checks.
2. **Mode B — Receiving & Acting on Feedback:** Evaluate incoming review comments with technical verification rather than performative agreement, clarify ambiguities before editing, push back with evidence when wrong, and implement verified fixes one by one.

> **Security audits:** This skill distills differential risk triage and git-blame blast-radius checks for everyday PRs. For full adversarial security audits of critical subsystems, use the dedicated `differential-review` skill in `packs/security-trailofbits/`.

---

## Mode A: Reviewing & Requesting Review

### 1. Pin and Verify the Diff

Resolve a concrete baseline reference (`<fixed-point>`: commit SHA, branch, tag, `main`, `HEAD~1`, or `git merge-base origin/main HEAD`). If unspecified, ask for it.

```bash
git rev-parse <fixed-point>
git log <fixed-point>..HEAD --oneline
git diff --merge-base <fixed-point>
git ls-files --others --exclude-standard
```

Confirm the ref resolves and the diff is non-empty before dispatching reviewers.

### 2. Risk-Proportional Differential Security & Blast-Radius Triage

Classify the change by **risk**, never by diff size — a two-line change in auth or validation can be critical.

| Risk Level | Triggers | Required Depth |
|------------|----------|----------------|
| **HIGH** | Auth, crypto, value transfer, external calls, validation/guard removal, access-control changes | Deep trace, git-blame regression check, caller blast radius, test coverage check |
| **MEDIUM** | Business logic, state transitions, schema changes, new public APIs, refactors | Standard review + 1-hop callers + edge-case tests |
| **LOW** | Comments, formatting, docs, logging, isolated UI/test tweaks | Standard Standards + Spec check |

Adapt scope to codebase size: **SMALL** (<20 files: inspect all deps & git blame), **MEDIUM** (20–200 files: 1-hop deps & priority paths), **LARGE** (200+ files: surgical focus on critical paths).

For **HIGH-risk** changes or removed guards:
- **Check git history for regressions:** Search removed or re-added code to ensure a prior security or bug fix is not being undone:
  ```bash
  git log -S "<removed_or_readded_symbol>" --all --oneline
  git blame <fixed-point> -- <file>
  ```
  Flag removals from `"fix"`, `"security"`, or `"CVE"` commits as **Critical**.
- **Measure blast radius:** Count callers of modified functions (`1–5` Low, `6–20` Medium, `21–50` High, `50+` Critical). High blast radius + HIGH risk demands caller-by-caller verification.
- **Check test coverage of modified logic:** Compare changed production files against changed test files. New logic or modified validation without corresponding test updates elevates risk.

### 3. Gather Spec and Standards Sources

- **Spec / Requirements** (check in order):
  1. Issue references in commit messages (`#123`, `Closes #45`)
  2. Explicit spec/plan path passed by the user
  3. Matching files under `docs/`, `specs/`, or `.scratch/`
  4. If none exists, ask; if there is no spec, note `"no spec available"` and evaluate against reasonable user expectations.
- **Standards:** Locate `CODING_STANDARDS.md`, `CONTRIBUTING.md`, linters/configs, and `GLOSSARY.md`/ADRs. Always include the **Fowler Code Smells Baseline** below (skipping anything automated tooling already enforces; documented repo standards always override the baseline, and smells are always framed as judgement calls, never hard violations):
  - **Mysterious Name** — name hides intent → rename until honest.
  - **Duplicated Code** — repeated logic shape across hunks/files → extract shared helper.
  - **Feature Envy** — method reaches into another object's data more than its own → move onto the envied data.
  - **Data Clumps** — same fields/params travel together → bundle into a type.
  - **Primitive Obsession** — raw primitive/string standing in for a domain concept → wrap in a small type.
  - **Repeated Switches** — recurring `switch`/`if`-cascade on the same type → polymorphism or shared dispatch table.
  - **Shotgun Surgery** — one logical change scatters edits across many files → consolidate co-changing logic.
  - **Divergent Change** — one module edited for unrelated reasons → split by responsibility.
  - **Speculative Generality** — unused hooks, params, or abstractions → delete and inline until needed.
  - **Message Chains** — deep `a.b().c().d()` walks → hide behind one method.
  - **Middle Man** — class/function merely forwards calls → call target directly.
  - **Refused Bequest** — subclass ignores/overrides most inherited behavior → prefer composition.

### 4. Dispatch Fresh-Context Reviewers

Review early and often (after each task in subagent-driven work, after major features, before merge, or when stuck). **Never review large diffs inline as the coordinator** if subagents are available — reviewing inline burns coordinator context, and author self-review carries author blind spots.

Give reviewers **precisely crafted context** (diff commands, commit list, spec/standards paths), never your session history. Reviewers are strictly read-only on the checkout and never spawn nested subagents.

Choose the dispatch pattern that fits the task:

- **Two-Axis Parallel Review (Branch / Feature Audit):** Spawn two fresh subagents in parallel so neither axis pollutes or masks the other:
  1. **Standards Reviewer:** Checks documented repo standards (citing file + rule) and baseline smells (quoting hunk), skipping tooling-enforced rules.
  2. **Spec & Architecture Reviewer:** Checks missing/partial requirements (quoting spec), unrequested scope creep, incorrect behavior, security/blast-radius flags, and test gaps.
- **Holistic Task / Plan Review:** Use the prompt template in [references/code-reviewer-prompt.md](references/code-reviewer-prompt.md) (passes `DESCRIPTION`, `PLAN_OR_REQUIREMENTS`, `BASE_SHA`, `HEAD_SHA`; treats the spec as a vision document where silence is not permission for broken UX; requires a `"Declined to judge"` list so nothing set aside is dropped silently).

### 5. Structured PR & Skill Validation Checklist

When reviewing a pull request (and especially skill/plugin repositories):

- **Skill repositories — run hard automated validation first:**
  ```bash
  python scripts/validate_skills.py
  ```
  All ERROR-level checks (`SKILL.md` present, parseable YAML frontmatter, `name` matches directory, non-empty `description`, no hardcoded secrets) must pass before content review. See [references/structure-rules.md](references/structure-rules.md) and [references/quality-guidelines.md](references/quality-guidelines.md).
- **General PR Checklist:**
  - *Blockers (Must Pass):* automated checks/tests pass, conventional/clear PR title, one PR = one purpose, no secrets or unmitigated HIGH-risk regressions.
  - *Should Pass:* no redundant overlap with existing modules/skills, clear trigger descriptions/docs, reasonable file sizes, credentials via environment variables only, docs/README synced.

### 6. Aggregate and Act on Findings

Keep **Standards** and **Spec/Architecture** reports under separate headings (`## Standards`, `## Spec`) — do not merge or rerank across axes, because passing one never excuses failing the other (clean code that builds the wrong thing still fails Spec; right behavior that breaks conventions still fails Standards). End each axis with a count and its worst finding.

Act by calibrated severity:
- **Critical (Must Fix):** Bugs, security regressions, data loss, broken core behavior → fix immediately.
- **Important (Should Fix):** Architecture issues, missing spec requirements, poor error handling, test gaps → fix before proceeding/merging.
- **Minor (Nice to Have):** Style polish, minor optimization, doc tweaks → note for later or defer explicitly.

---

## Mode B: Receiving & Acting on Code Review Feedback

Code review reception demands **technical rigor and verification**, never performative agreement or blind edits.

### 1. The 6-Step Response Pattern

1. **READ** the complete feedback before reacting.
2. **UNDERSTAND** every item — restate the technical requirement in your own words.
3. **VERIFY** against actual codebase reality (grep callers, read build targets, run tests).
4. **EVALUATE** whether it is technically sound for *this* codebase.
5. **RESPOND** with factual acknowledgment or reasoned technical pushback.
6. **IMPLEMENT** one verified item at a time, testing each individually.

### 2. Clarify Before Implementing

If any subset of feedback is ambiguous, **stop and ask before editing anything** — items are often coupled, and partial understanding produces wrong fixes.

> *"I understand items 1, 2, 3, and 6. Need clarification on 4 and 5 before proceeding."*

### 3. No Performative Agreement

Never write `"You're absolutely right!"`, `"Great point!"`, `"Excellent feedback!"`, or `"Thanks for catching that!"`. Actions prove you heard the feedback:
- Restate the technical requirement, ask a concrete question, push back with evidence, or simply fix it and state what changed (`"Fixed — added null guard in src/auth.ts:42."`).

### 4. Verify Reviewer Claims & Check YAGNI

Treat external reviewer suggestions skeptically until verified against the repo:
1. Does it break existing functionality or invariants?
2. Is there a compatibility, platform, or legacy reason for the current code?
3. Does the reviewer lack surrounding context or conflict with prior architectural decisions?
4. **YAGNI check:** If a reviewer asks to "implement X properly" (e.g., metrics, extra endpoints, configurability), `grep` the codebase for callers. If unused, confirm with your partner before building unrequested scope.

If you cannot verify a claim without external info, state the gap explicitly and ask how to proceed.

### 5. Push Back (and Correct Yourself) Factually

Push back with code, tests, or concrete constraints when a suggestion breaks functionality, violates YAGNI, conflicts with prior decisions, or misunderstands the stack.

If you pushed back and later discover the reviewer was right, correct yourself in one factual line without long apologies:
> *"Verified against `build.gradle` — you were right, minSdk is 26 so the fallback isn't needed. Removing it now."*

### 6. Ordered Implementation & Thread Replies

Implement verified fixes in order:
1. **Blocking issues** (breakage, security, failing tests)
2. **Simple fixes** (typos, imports, naming)
3. **Complex fixes** (logic changes, refactoring)

Test each fix individually and run the full suite to verify zero regressions. When replying to inline GitHub PR review comments, reply directly in the comment thread (`gh api repos/{owner}/{repo}/pulls/{pr}/comments/{id}/replies`) rather than posting disconnected top-level PR comments.
