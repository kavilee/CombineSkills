---
name: skill-creator
description: Create, edit, validate, test, benchmark, and optimize agent skills. Use when building a new skill from scratch or a conversation workflow, refactoring an existing skill or AGENTS.md/CLAUDE.md instruction set, running subagent pressure tests or quantitative evals with viewer benchmarks, or tuning a skill description for accurate triggering.
license: Apache-2.0 and MIT (see LICENSE.txt, LICENSE-OBRA.txt, LICENSE-MATTPOCOCK.txt)
metadata:
  sources: anthropics-skills/skill-creator, openai-skills/skill-creator, obra-superpowers/writing-skills, mattpocock-skills/writing-for-agents
---

# Skill Creator

Design, build, test, and iterate on modular agent skills. Combines progressive disclosure & eval/benchmarking workflows (Anthropic), concise scaffolding & metadata standards (OpenAI), TDD pressure-testing against rationalization (Obra), and high-leverage writing-for-agents principles (Matt Pocock).

---

## 1. Core Design Principles

### Three-Level Progressive Disclosure
1. **Metadata (`name` + `description`)** — Always in context (~100 words). Determines whether the skill triggers.
2. **`SKILL.md` body** — Loaded only after triggering (<500 lines ideal). Holds core workflow, selection guidance, and context pointers.
3. **Bundled resources (`scripts/`, `references/`, `assets/`)** — Loaded or executed on demand. Keep references one level deep from `SKILL.md`, and add a table of contents for files >100 lines.

### Writing for Agents (Information Hierarchy & Pruning)
See [references/writing-for-agents.md](references/writing-for-agents.md) and [references/skill-mechanics.md](references/skill-mechanics.md) for the full theory.
- **Hierarchy:** Inline universal **steps** and core rules; push branch-specific or heavy (>100 lines) **reference** behind sharp **context pointers** stating *when* to read them.
- **Co-location & Single Source of Truth:** Keep a concept's rules and caveats together; never duplicate the same guidance across `SKILL.md` and `references/`, and never cache environment lookups (`package.json`, `--help`).
- **Degrees of Freedom:** Match specificity to fragility—text heuristics for high freedom, parameterized templates/scripts for medium freedom, deterministic black-box scripts for low-freedom/error-prone tasks.
- **Positive Framing & Leading Words:** State the target behavior ("write one-line comments") rather than negations that activate the forbidden habit. Use crisp **leading words** and explain **why** behind rules instead of shouting ALL-CAPS MUSTs.
- **Prune No-Ops & Sediment:** Cut instructions the model already obeys by default or prose that does not change behavior. Do not add extraneous docs (`README.md`, `CHANGELOG.md`, `INSTALLATION_GUIDE.md`) inside a skill.
- **Invocation Choice:** Keep a triggering `description` for model-invoked skills; set `disable-model-invocation: true` for human-only slash workflows; use a router skill when user-invoked skills proliferate.

---

## 2. Metadata & Triggering Standards

- **`name`:** Lowercase letters, digits, and hyphens only (`<= 64` chars), matching the folder name. Prefer short verb-led or tool-namespaced phrases (e.g., `gh-address-comments`).
- **`description`:** Third-person, `<= 1024` chars, no `<` or `>`. Include both **what it does** and **concrete triggering branches/symptoms** ("Use when...").
  - Combat undertriggering by naming real user contexts and adjacent symptoms—one trigger per distinct branch (collapse synonyms).
  - Avoid summarizing multi-step workflow details inside `description` so the agent does not short-circuit and skip reading `SKILL.md` (see [references/obra-discovery.md](references/obra-discovery.md)).
- **`agents/openai.yaml` (optional UI metadata):** Generate deterministically using `scripts/generate_openai_yaml.py` after reading [references/openai_yaml.md](references/openai_yaml.md).

---

## 3. Skill Creation & Scaffolding Workflow

1. **Capture Intent & Concrete Examples:** Clarify what the skill enables, 2–3 concrete user prompts/symptoms that trigger it, expected output format, and whether outputs are objectively verifiable (good for quantitative evals) or discipline/behavior-shaping (good for TDD pressure tests).
2. **Plan Reusable Resources:** Identify repeated boilerplate → `assets/`, deterministic/repeated code → `scripts/` (invoke via explicit interpreter like `python scripts/...` or `bash scripts/...` in case execute bits are stripped), heavy schemas/domain docs → `references/`.
3. **Initialize (for new skills):**
   ```bash
   python scripts/init_skill.py <skill-name> --path <output-dir> --resources scripts,references,assets
   ```
4. **Author `SKILL.md` & Resources:** Follow Section 1–2. If using Graphviz flowcharts for non-obvious decisions, see [references/obra-flowcharts.md](references/obra-flowcharts.md), [references/obra-graphviz-conventions.dot](references/obra-graphviz-conventions.dot), and `node scripts/render-graphs.js <skill-dir>`.
5. **Validate Structure:**
   ```bash
   python scripts/quick_validate.py <path/to/skill-folder>
   ```
6. **Test, Evaluate & Iterate** (Sections 4 & 5).
7. **Package (when distributing `.skill` archives):**
   ```bash
   python -m scripts.package_skill <path/to/skill-folder>
   ```

---

## 4. TDD & Pressure Testing (Discipline / Behavior-Shaping Skills)

When a skill enforces discipline or shapes agent output, follow **RED-GREEN-REFACTOR** (detailed in [references/obra-testing-skills-with-subagents.md](references/obra-testing-skills-with-subagents.md) and [references/obra-bulletproofing.md](references/obra-bulletproofing.md)):

1. **RED (Baseline Without Skill):** Run realistic pressure scenarios (combining time pressure, sunk cost, exhaustion, authority) with a fresh subagent *without* the skill. Record exact failures and verbatim rationalizations.
2. **Match Form to Failure:**
   - *Discipline failure* (knows rule, skips under pressure) → explicit prohibitions + rationalization table + red-flags list (see [references/obra-persuasion-principles.md](references/obra-persuasion-principles.md)).
   - *Shaping failure* (wrong output structure) → positive recipe/contract listing exact parts in order (avoid prohibition lists, which backfire under competing incentives).
   - *Omission failure* → required slot/field directly in the output template.
   - *Conditional behavior* → explicit `if <observable predicate>` branch without vague "unless" exemptions.
3. **GREEN & Micro-Test:** Write the minimal skill addressing observed baseline failures. Micro-test wording across 5+ fresh samples against a no-guidance control (manually inspect flagged outputs for convergence), then re-run full pressure scenarios WITH the skill.
4. **REFACTOR:** Plug any new rationalizations until compliance holds under maximum pressure.

---

## 5. Quantitative Eval, Benchmark & Description Optimization Loop

For skills with verifiable deliverables or multi-iteration refinement (schemas in [references/schemas.md](references/schemas.md)):

1. **Save Test Prompts:** Write 2–3 realistic prompts to `evals/evals.json` inside the skill or workspace (`<skill-name>-workspace/iteration-N/`).
2. **Spawn Parallel Runs:** Launch **with-skill** and **baseline** (`without_skill` for new skills, or `old_skill` snapshot for edits) subagents in the same turn. While they run, draft objectively verifiable assertions (`expectations`). Save each run's `total_tokens` and `duration_ms` to `timing.json` immediately on completion.
3. **Grade & Aggregate:**
   - Grade assertions into `grading.json` (`text`, `passed`, `evidence`) using [agents/grader.md](agents/grader.md) (prefer programmatic scripts where possible).
   - Aggregate metrics (`benchmark.json` / `benchmark.md`):
     ```bash
     python -m scripts.aggregate_benchmark <workspace>/iteration-N --skill-name <name>
     ```
   - Inspect blind A/B quality or variance patterns using [agents/comparator.md](agents/comparator.md) and [agents/analyzer.md](agents/analyzer.md).
4. **Human Review via Viewer:** Always launch the eval viewer before iterating:
   ```bash
   python eval-viewer/generate_review.py <workspace>/iteration-N --skill-name "<name>" --benchmark <workspace>/iteration-N/benchmark.json
   ```
   Use `--static <output.html>` in headless environments; read `feedback.json` afterward.
5. **Generalize & Iterate:** Read execution transcripts (not just outputs) to spot wasted steps or repeated helper scripts to bundle in `scripts/`. Refine the skill, re-run into `iteration-<N+1>/` with `--previous-workspace`, and repeat until feedback is satisfied.
6. **Optimize Trigger Description:** Draft ~20 realistic queries (8–10 should-trigger, 8–10 hard near-miss should-not-trigger), review with [assets/eval_review.html](assets/eval_review.html), and run:
   ```bash
   python -m scripts.run_loop --eval-set <trigger-eval.json> --skill-path <skill-dir> --model <model-id> --max-iterations 5 --verbose
   ```
   Apply the returned `best_description` (selected on held-out test split).

---

## Bundled Files Reference

- **Scripts:** [scripts/init_skill.py](scripts/init_skill.py), [scripts/generate_openai_yaml.py](scripts/generate_openai_yaml.py), [scripts/quick_validate.py](scripts/quick_validate.py), [scripts/package_skill.py](scripts/package_skill.py), [scripts/aggregate_benchmark.py](scripts/aggregate_benchmark.py), [scripts/run_eval.py](scripts/run_eval.py), [scripts/run_loop.py](scripts/run_loop.py), [scripts/improve_description.py](scripts/improve_description.py), [scripts/generate_report.py](scripts/generate_report.py), [scripts/render-graphs.js](scripts/render-graphs.js)
- **Eval Viewer & Agents:** [eval-viewer/generate_review.py](eval-viewer/generate_review.py), [eval-viewer/viewer.html](eval-viewer/viewer.html), [agents/grader.md](agents/grader.md), [agents/comparator.md](agents/comparator.md), [agents/analyzer.md](agents/analyzer.md), [assets/eval_review.html](assets/eval_review.html)
- **Authoring References:** [references/writing-for-agents.md](references/writing-for-agents.md), [references/skill-mechanics.md](references/skill-mechanics.md), [references/schemas.md](references/schemas.md), [references/openai_yaml.md](references/openai_yaml.md), [references/obra-discovery.md](references/obra-discovery.md), [references/obra-bulletproofing.md](references/obra-bulletproofing.md), [references/obra-testing-skills-with-subagents.md](references/obra-testing-skills-with-subagents.md), [references/obra-claude-md-testing.md](references/obra-claude-md-testing.md), [references/obra-persuasion-principles.md](references/obra-persuasion-principles.md), [references/obra-flowcharts.md](references/obra-flowcharts.md), [references/obra-anthropic-best-practices.md](references/obra-anthropic-best-practices.md)
