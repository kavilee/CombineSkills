# Anti-AI-Slop Craft Floor & Critique Rubric

Distilled from Impeccable (`craft-floor.md` and `critique-rubric.md`). Use this reference when auditing, critiquing, or polishing UI quality, cognitive load, and usability. For the full interactive command suite (`critique`, `audit`, `polish`, `bolder`, `quieter`, `distill`, `harden`, `extract`, `live`, etc.), use the dedicated `impeccable` skill in `packs/ui-polish-suite/impeccable/`.

---

## 1. The Craft Floor (Verify on the Rendered Result)

Inspect the built UI at real shipping breakpoints and check these together in one batched review pass:

- **Contrast:** Body and placeholder text >= 4.5:1; large text >= 3:1. On colored surfaces, tint secondary text from that hue or the foreground rather than flat gray.
- **Depth:** Shadows carry an offset and soft blur. A zero-offset colored halo is decoration. Declare elevation once (border OR shadow — never a 1px border plus a wide soft shadow "ghost card").
- **Spacing:** Tight groups, generous separation, more space above a heading than below it. Verify computed values.
- **Typography:** Body measure 65–75ch, display max ~6rem, tracking floor `-0.04em` (`-0.02em` to `-0.03em` usually reads better), balanced headings (`text-wrap: balance`), clear scale and weight steps. Test real copy at every breakpoint and fix overflow.
- **Motion:** One authored moment, not scattered effects and not an identical entrance on every section. Exponential ease-out from an already-visible default; respect `prefers-reduced-motion`.
- **States:** Implement hover, disabled, loading, error, and empty states with real content, working controls, responsive composition, and visible keyboard focus.
- **Browser Surfaces:** Theme the parts you did not draw — text selection (`::selection`), caret (`caret-color`), custom scrollbars, focus rings (`:focus-visible`), underline offset, and `tabular-nums` in numeric data.
- **Copy:** Use the product's own language. Controls name their action; errors name the problem and recovery step.
- **Coverage:** Every requirement in the brief is present and findable within seconds.

### Defaults to Refuse (Unless Earned by the Brief)

- **Page Scaffolds:** Identical card grids (icon + heading + text), nested cards, the hero-metric template (big number + small label + stats + gradient accent), kickers/eyebrows above headings (delete and let the heading speak), arbitrary section numbers (`01 / 02 / 03`) on non-sequential content, or modals for tasks that do not need interruption.
- **Surface Habits:** Gradient text, decorative glass/blur, one-sided accent bars on rounded boxes, hard offset shadows (`4px 4px 0`) outside genuine neobrutalism, fake sparklines/progress rings standing in for real content, monospace as a "technical" costume rather than for code/data/measurement, system display fonts (Impact/Arial Black) on bespoke brand pages, emoji standing in for icons, geometric cutouts approximating organic photo subjects, `repeating-linear-gradient` / blueprint grids without an actual canvas/measuring tool underneath.

---

## 2. Cognitive Load Assessment

### Three Types of Cognitive Load
- **Intrinsic Load (Task Complexity):** Structure with discrete steps, scaffolding (defaults, templates, examples), progressive disclosure, and grouped decisions.
- **Extraneous Load (Bad Design):** Eliminate ruthlessly — confusing navigation, unclear labels, visual clutter, inconsistent patterns, unnecessary steps.
- **Germane Load (Learning Effort):** Support with progressive reveal, consistent patterns, confirming feedback, and learning-by-doing onboarding.

### 8-Point Cognitive Load Checklist
- [ ] **Single focus:** Primary task completable without distraction from competing elements.
- [ ] **Chunking:** Digestible groups (<= 4 items per group).
- [ ] **Grouping:** Related items visually grouped (proximity, borders, shared background).
- [ ] **Visual hierarchy:** Immediately clear what is most important.
- [ ] **One thing at a time:** Single decision per step before moving on.
- [ ] **Minimal choices:** <= 4 visible options at any decision point (Cowan's working memory limit; 5–7 pushes boundary, 8+ causes skips/misclicks).
- [ ] **Working memory:** No "memory bridges" forcing users to recall info from previous screens.
- [ ] **Progressive disclosure:** Complexity revealed only when needed.

**Scoring:** 0–1 failures = low cognitive load (good); 2–3 = moderate (address soon); 4+ = high (critical fix).

---

## 3. Nielsen's 10 Usability Heuristics (0–4 Scale)

Score each heuristic honestly (0 = broken, 1 = poor, 2 = partial, 3 = good, 4 = genuinely excellent):

1. **Visibility of System Status:** Loading indicators, action confirmations, multi-step progress, active nav state, inline validation.
2. **Match Between System and Real World:** Plain user language, logical order, recognizable icons/metaphors, natural reading flow.
3. **User Control and Freedom:** Undo/redo, cancel on forms/modals, clear back/home exits, easy filter/search reset.
4. **Consistency and Standards:** Uniform terminology, predictable action results, platform conventions, visual consistency.
5. **Error Prevention:** Confirmations before destructive actions, constraining inputs (pickers, selects), smart defaults, autosave/draft recovery.
6. **Recognition Rather Than Recall:** Visible options, contextual tooltips/hints, recent history, autocomplete, text-labeled icons.
7. **Flexibility and Efficiency of Use:** Keyboard shortcuts, customization, favorites/recents, batch actions without cluttering basics.
8. **Aesthetic and Minimalist Design:** Only necessary info visible per step, clear hierarchy, no decorative noise.
9. **Recognize, Diagnose, and Recover from Errors:** Plain-language messages, specific diagnosis, actionable recovery, preserve user input.
10. **Help and Documentation:** Searchable, task-focused, concise, contextual help without leaving the workflow.

---

## 4. Persona-Based Design Testing

Select 2–3 relevant personas and walk through the primary flow to surface blind spots:

| Interface Type | Primary Personas | Focus |
|---|---|---|
| Landing / marketing | Jordan, Riley, Casey | Clarity, trust, mobile thumb reach |
| Dashboard / admin | Alex, Sam | Speed, keyboard nav, accessibility |
| E-commerce / checkout | Casey, Riley, Jordan | Mobile interruption, edge cases, clarity |
| Onboarding / forms | Jordan, Sam, Casey | Guidance, screen readers, minimal typing |

1. **Alex (Impatient Power User):** Skips onboarding, expects keyboard shortcuts, Esc to dismiss modals, batch actions, no slow unskippable animations.
2. **Jordan (Confused First-Timer):** Needs obvious first action in <5s, text-labeled icons, zero unexplained jargon, clear undo/back, explicit success confirmation.
3. **Sam (Accessibility-Dependent):** Keyboard-only navigation, visible focus rings, proper heading/ARIA structure, >= 4.5:1 contrast, `aria-live` announcements, no color-only meaning.
4. **Riley (Deliberate Stress Tester):** Tests empty states (0 items), dense states (1000 items), long strings/emoji/RTL, mid-flow refresh, multi-tab state, graceful error recovery.
5. **Casey (Distracted Mobile User):** One-handed thumb-zone actions (bottom half), >= 44x44pt tap targets, state preserved across app switches, smart defaults, lazy-loaded media.
