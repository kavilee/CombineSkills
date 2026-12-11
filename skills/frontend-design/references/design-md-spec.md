# DESIGN.md Specification & Philosophy

Reference guide adapted from [`google-labs-code/design.md`](https://github.com/google-labs-code/design.md) (Apache-2.0) for giving coding agents a persistent, structured understanding of a project's visual identity.

---

## 1. Core Philosophy

1. **A specific reference carries more than a list of adjectives:**
   - *"A 1970s graduate lecture handout in the tradition of an old and established university"* anchors a complete world (single ink color, generous margins, serif body, zero decoration).
   - *"Modern, clean, trustworthy, premium"* describes a vague region and produces generic AI templates. Adjectives describe a region; a specific reference describes a point.
2. **Negative constraints define character:**
   - A strong concrete reference brings most boundaries automatically. Pair it with a concise, intentional **Do's and Don'ts** list.
   - If your Don'ts list grows long and rambling, the core reference itself is too vague—sharpen the reference first.
3. **Tokens are context, not rendering instructions:**
   - Machine-readable tokens give exact values; Markdown prose explains *why* those values exist and *when* to apply or withhold them.
   - Standardize the minimal universal categories (`colors`, `typography`, `rounded`, `spacing`, `components`) and add domain-specific sections (e.g., `motion`, `elevation`, `iconography`) as needed.

---

## 2. File Structure (Dual-Layer Format)

A `DESIGN.md` file combines:
1. **YAML Design Tokens** — Either in top `---` frontmatter or interleaved as fenced ` ```yaml ` blocks inside `##` sections.
2. **Markdown Body** — Rationale, hierarchy rules, and Do's/Don'ts organized under `##` headings. Prose can reference tokens by path (e.g., `{colors.tertiary}`, `{motion.feedback}`).

### Token Schema Overview

```yaml
version: "alpha"          # optional
name: <string>            # required
description: <string>     # optional
omitted: <string[]>       # optional sections intentionally omitted
colors:
  <token-name>: <Color>   # or nested <group-name>: { <token-name>: <Color> }
typography:
  <token-name>: <Typography>
rounded:
  <scale-level>: <Dimension>
spacing:
  <scale-level>: <Dimension | number>
motion:                   # extensible custom category
  <token-name>: <Motion>
components:
  <component-name>:
    <token-name>: <string | token reference>
```

---

## 3. Minimal Starter `DESIGN.md` Template

```markdown
---
name: Heritage
colors:
  primary: "#1A1C1E"
  secondary: "#6C7278"
  tertiary: "#B8422E"
  neutral: "#F7F5F2"
typography:
  h1:
    fontFamily: Public Sans
    fontSize: 3rem
  body-md:
    fontFamily: Public Sans
    fontSize: 1rem
  label-caps:
    fontFamily: Space Grotesk
    fontSize: 0.75rem
rounded:
  sm: 4px
  md: 8px
spacing:
  sm: 8px
  md: 16px
motion:
  feedback: 120ms
  content: 250ms
  easing: "cubic-bezier(0.2, 0, 0, 1)"
---

## Overview

Architectural Minimalism meets Journalistic Gravitas — evoking a contemporary gallery catalog or broadsheet with matte paper tactility.

## Colors

- **Primary ({colors.primary}):** Deep ink for headlines and core body text.
- **Secondary ({colors.secondary}):** Slate for hairline borders, captions, and metadata.
- **Tertiary ({colors.tertiary}):** Single accent reserved strictly for primary actions.
- **Neutral ({colors.neutral}):** Warm limestone canvas, softer than pure white.

## Typography

Use Public Sans across headlines and body copy; reserve Space Grotesk exclusively for compact metadata labels. Maintain consistent body scale without oversized `.lead` intros.

## Motion

Interactive feedback takes {motion.feedback} with {motion.easing}; panel/dialog transitions take {motion.content}. Collapse all durations to `0ms` under `prefers-reduced-motion`.

## Do's and Don'ts

- **Do** preserve visible open whitespace and clear typographic contrast.
- **Do** restrict `{colors.tertiary}` to interactive CTAs and active states.
- **Don't** introduce gradients, drop shadows, glassmorphism, or decorative badges.
- **Don't** pair more than two font families.
```

---

## 4. Validation & Regression Checking

Validate `DESIGN.md` against the specification, catch broken `{token.ref}` references, check WCAG contrast ratios, and detect token/prose regressions across versions:

```bash
# Lint DESIGN.md (outputs structured JSON findings with errors/warnings/infos)
npx @google/design.md lint DESIGN.md

# Compare two revisions for token changes and lint regressions
npx @google/design.md diff DESIGN.md DESIGN-v2.md
```
