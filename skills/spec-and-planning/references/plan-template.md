# Implementation Plan Template & Self-Review Checklist

Save plans to `docs/superpowers/plans/YYYY-MM-DD-<feature-name>.md` (unless the user specifies another path). Write for an engineer who has not seen this codebase or spec: document every decision they cannot deduce alone (exact file paths, symbols, signatures, spec values, and tests) without writing a full-code transcript.

---

## Plan Document Header

```markdown
# [Feature Name] Implementation Plan

> **For agentic workers:** Execute via `subagent-driven-development` (recommended for parallel/per-task review) or `spec-and-planning` inline execution (or `executing-plans`). Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** [One sentence describing what this builds]

**Architecture:** [2–3 sentences about approach]

**Tech Stack:** [Key technologies/libraries]

**Spec:** [Path or issue reference for the spec this plan implements]

## Global Constraints

[Project-wide requirements copied verbatim from the spec — version floors, dependency limits, naming/copy rules, platform requirements. Every task implicitly inherits these.]

## Review Focus

[Up to five input classes or failure modes the spec implies that are most likely to bite a real user (silence in the spec is not permission to break). One line each: input/condition + expected behavior. Add a test pinning each item to its owning task.]

---
```

---

## Task Structure

Right-size each task as the smallest independently testable unit worth a reviewer's gate (fold setup/config/docs into the task that needs them).

````markdown
### Task N: [Component Name]

**Files:**
- Create: `exact/path/to/file.py`
- Modify: `exact/path/to/existing.py:123-145`
- Test: `tests/exact/path/to/test.py`

**Interfaces:**
- Consumes: [Exact signatures from earlier tasks]
- Produces: [Exact function names, parameter types, and return types relied on by later tasks]

- [ ] **Step 1: Write the failing test**

```python
def test_specific_behavior():
    result = function(input)
    assert result == expected
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/path/test.py::test_specific_behavior -v`
Expected: FAIL with "function not defined" (or expected assertion failure)

- [ ] **Step 3: Implement `function(input: InputType) -> ResultType` in `exact/path/to/file.py`**

One line on the approach if signature + test leave a choice; include a code block only when an algorithm or exact copy is not already determined.

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/path/test.py::test_specific_behavior -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add tests/path/test.py src/path/file.py
git commit -m "feat: add specific feature"
```
````

### What Each Step Must Contain
- **Test step:** test name and assertions with exact spec values.
- **Code step:** exact signature (`name`, parameters, return type), target file, and pinned values (body only if algorithm isn't obvious from signature + tests).
- **Verification step:** exact command and expected passing output.
- **Cross-task reference:** rely on the earlier task's `Interfaces` block; never duplicate its code.

---

## 5-Point Plan Self-Review

Run this checklist yourself before handing off the plan:

1. **Spec coverage:** Every spec requirement maps to at least one task.
2. **Step scan:** Every step lets an implementer write exactly one reasonable thing — eliminate both vague placeholders (`"TBD"`, `"handle edge cases"`, `"add validation"`) and full-function transcripts.
3. **Type consistency:** Names, parameter types, and return types in `Consumes` match earlier `Produces` blocks identically.
4. **Review Focus:** The five most likely unexercised failure modes are listed in `Review Focus` and pinned by tests in their owning tasks (empty section means checked and none found).
5. **Proportion:** Plan is concise relative to the spec; if code bodies dominate, replace them with signatures, pinned values, and test assertions.
