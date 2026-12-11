---
name: frontend-design
description: Design and build distinctive, accessible, production-grade web interfaces, landing pages, dashboards, and generative visual experiences. Use when creating or reshaping UI, choosing typography, palette, layout, or motion, generating local media assets, writing product/conversion copy, or auditing UI code against Web Interface Guidelines and anti-AI-slop design craft.
license: Apache-2.0 and MIT (see LICENSE.txt, LICENSE-MINIMAX.txt, LICENSE-IMPECCABLE.txt)
metadata:
  sources: anthropics-skills/frontend-design, minimax-skills/frontend-dev, vercel-agent-skills/web-design-guidelines, pbakaus-impeccable, google-labs-code/design.md, google-gemini/demolab
---

# Frontend Design & Engineering

Build intentional, distinctive, production-grade web interfaces without falling into generic AI-generated templates. Combines bold editorial aesthetic direction (Anthropic), design/motion/media engineering (MiniMax), Web Interface Guidelines compliance auditing (Vercel), and anti-AI-slop craft & critique standards (Impeccable).

> For full interactive polish/critique/extraction commands (`critique`, `audit`, `polish`, `bolder`, `quieter`, `distill`, `harden`, `extract`, `live`), see the dedicated `impeccable` skill in `packs/ui-polish-suite/impeccable/`.

---

## 1. Grounding & Aesthetic Direction

### Ground in the Subject Matter
Before writing code, identify the concrete **subject**, **audience**, **primary job**, and **surface mode**:
- **Persuade** (landing pages, marketing, pricing): design is the product; earn attention and action with real imagery and clear hierarchy.
- **Operate** (dashboards, editors, admin, settings): scanability, consistency, keyboard speed, and restrained precision outrank decoration.
- **Read** (docs, articles, guides): optimize measure, rhythm, and comprehension.
- **Experience** (portfolios, galleries, interactive art): let the artifact lead from the first viewport; chrome recedes.

- **Specific Reference > Adjectives:** Anchor aesthetic choices in a concrete cultural, editorial, or physical reference (e.g., *"1970s graduate lecture handout"* or *"Swiss railway timetable"*) rather than vague adjectives (*"modern, clean, premium"*). A strong concrete reference brings natural negative constraints—pair it with a crisp, intentional list of Do's & Don'ts rather than sprawling rules.

**The brief always wins.** Honor pinned aesthetics, palettes, or typography from the user brief or project `DESIGN.md` (follow [references/design-md-spec.md](references/design-md-spec.md) when authoring or updating one). Where the brief leaves axes free, make deliberate choices rooted in the subject's materials and vernacular—never spend that freedom on generic defaults.

### Two-Pass Design Plan
1. **Plan tokens first (and optionally persist to `DESIGN.md`):**
   - **Color:** 4–6 named hex values (surface, foreground, muted, 1 primary accent under 80% saturation). Avoid pure `#000` or generic purple/blue gradients.
   - **Type:** 1–2 distinct families (never reach for Inter/Arial by reflex; no serif body on dense operational dashboards).
   - **Layout:** One-sentence concept + ASCII wireframe + explicit alignment strategy; vary symmetry (`min-h-[100dvh]` over `h-screen`, CSS Grid over flex percentage math, `max-w-7xl` / `max-w-[1400px]`).
   - **Principles:** One memorable focal moment; keep everything around it disciplined.
   - If saving a project `DESIGN.md`, validate token references and WCAG contrast with `npx @google/design.md lint DESIGN.md`.
2. **Self-check against AI-slop defaults before coding:** Revise any choice that reads like a template you would produce for an unrelated prompt (e.g., warm cream `#F4F1EA` + terracotta `#D97757`, near-black + acid-green, identical 3-column rounded SaaS cards, tracked-out ALL-CAPS kickers/eyebrows above every heading, middle-dot meta strings `A · B · C`, arbitrary `01 / 02 / 03` numbering on non-sequential items, `→` on every button, gradient text, or ghost cards with both a 1px border and a wide shadow).

---

## 2. Typography, Color & Anti-Slop Craft Floor

Check [references/craft-and-critique.md](references/craft-and-critique.md) for the full craft floor, cognitive load checklist, Nielsen's 10 heuristics, and persona testing rubric.

- **Typography & 3-Size Body Discipline:** Use at most 2 font families across the project—do not add a 3rd monospace font for prices, timers, or counts (use `font-variant-numeric: tabular-nums` on the body font unless building a code/terminal tool). Lock at most **3 font sizes across body content** (differentiate subheadings, buttons, and labels via weight, family, and color; hero display `<h1>` and navbar wordmark are exempt, and never place `< 13px` text above the fold). Render body paragraphs and bullet/numbered lists at the same body scale (no oversized `.lead` intros or caption-sized body lists). Keep body line length 65–75ch (<80ch), use `text-wrap: balance` on headings, tracking floor `-0.04em`, real ellipsis `…`, curly quotes `“”`, non-breaking spaces for units (`10&nbsp;MB`), and sentence-case UI labels rather than forced ALL-CAPS.
- **Visual Structure:** Borders, dividers, and numbering must encode information, not decorate. Use spacing or `divide-y`/`border-t` instead of wrapping every group in cards; never nest cards inside cards. Declare elevation once (border OR shadow, not both).
- **Icons & Media:** Never use emojis as UI icons—use a consistent icon library (Phosphor, Radix, Lucide) or crisp authored SVG geometry. Never use external placeholder URLs (`unsplash`, `picsum`, `placehold.co`, `via.placeholder`, `dummyimage`).
- **Browser Surfaces & States:** Theme `::selection`, `caret-color`, `:focus-visible` rings, scrollbars, and `color-scheme: dark` on dark pages. Always implement **loading** (skeleton), **empty** (actionable), **error** (diagnostic + recovery), **disabled**, and **hover/tactile** (`scale-[0.98]`) states.

---

## 3. Motion Engineering

One orchestrated reveal or purposeful state-change transition lands better than identical fade-and-slide-up animations on every section.

| Need | Tool | Rules |
|---|---|---|
| UI enter/exit/layout | Framer Motion (`AnimatePresence`, `layoutId`, springs) | Keep perpetual animations in `React.memo` leaf components |
| Scroll storytelling (pin, scrub) | GSAP + ScrollTrigger (lazy-load) | Never mix GSAP + Framer in the same component; clean up with `ctx.revert()`; disable pin `< 768px` |
| Looping icons / 3D WebGL | Lottie / Three.js + R3F (lazy-load) | Isolate `<Canvas>` in its own `"use client"` boundary; cap mobile particles |
| Hover, focus, native scroll | CSS (`transition`, `animation-timeline: scroll()`) | List properties explicitly—never `transition: all` |
| 4K 2.5D parallax microsites | Multi-plane `z-scene` / `z-mid` / `z-near` + Playwright contrast QA | Follow [references/parallax-25d-storytelling.md](references/parallax-25d-storytelling.md); use native RGBA foregrounds and Z-sandwiched cover titles |

**Performance & Accessibility:**
- Animate **GPU-composited properties only**: `transform`, `opacity`, `filter`, `clip-path` (never `width`, `height`, `top`, `left`, `margin`, `padding`).
- Respect `prefers-reduced-motion` across all JS and CSS motion; disable parallax/3D on `pointer: coarse`; never flash >3/sec; provide pause controls for >5s autoplay motion.
- Ready-to-use snippets: [references/motion-recipes.md](references/motion-recipes.md).

---

## 4. Copywriting & UX Writing

Words are interface architecture, not filler—never ship "Lorem ipsum".
- **Perspective & Voice:** Write from the user's mental model in active voice and conversational sentence case ("Save API Key", not "Submit" or "Continue"). Keep action vocabulary consistent end-to-end ("Publish" button → "Published" toast).
- **Error & Empty States:** Name what happened and the concrete recovery step without apologizing or exposing raw stack codes. Treat empty states as an invitation to act.
- **Conversion Copy (for Persuade surfaces):** Apply **AIDA** (Attention → Interest → Desire → Action), **PAS** (Problem → Agitate → Solution), or **FAB** (Feature → Advantage → Benefit). Lead headlines with measurable outcomes; pair CTAs with `[Action Verb] + [Value]`.

---

## 5. Local Media Assets & Generative Visual Art

When a build needs custom images, video, TTS, or background audio, generate and save assets locally under `public/assets/{images,videos,audio}/` (or `./assets/` for pure HTML) using `{type}-{descriptor}-{timestamp}.{ext}`. Always confirm prompts with the user before running generation scripts.

### Media Generation Scripts & Guides
- **Scripts:** [scripts/minimax_image.py](scripts/minimax_image.py), [scripts/minimax_video.py](scripts/minimax_video.py), [scripts/minimax_tts.py](scripts/minimax_tts.py), [scripts/minimax_music.py](scripts/minimax_music.py) (requires `MINIMAX_API_KEY`; see [references/env-setup.md](references/env-setup.md) and [references/troubleshooting.md](references/troubleshooting.md)).
- **Guides:** [references/minimax-cli-reference.md](references/minimax-cli-reference.md), [references/asset-prompt-guide.md](references/asset-prompt-guide.md), [references/minimax-image-guide.md](references/minimax-image-guide.md), [references/minimax-video-guide.md](references/minimax-video-guide.md), [references/minimax-tts-guide.md](references/minimax-tts-guide.md), [references/minimax-voice-catalog.md](references/minimax-voice-catalog.md), [references/minimax-music-guide.md](references/minimax-music-guide.md).

### Generative & Canvas Art
- **Interactive p5.js Art:** Base on [templates/viewer.html](templates/viewer.html) and [templates/generator_template.js](templates/generator_template.js) with seeded randomness (`randomSeed(seed); noiseSeed(seed);`).
- **Static Editorial/Poster Art:** Pair sparse typography from [canvas-fonts/](canvas-fonts/) with disciplined geometric composition and articulated visual philosophy.

---

## 6. Web Interface Guidelines Audit (Vercel)

When asked to **"review UI"**, **"check accessibility"**, **"audit design"**, or **"review UX"**, or as a final pre-ship audit:
1. Read [references/vercel-web-interface-guidelines.md](references/vercel-web-interface-guidelines.md) in full.
2. Inspect the target files against every category (Accessibility, Focus States, Forms, Animation, Typography, Content Handling, Images, Performance, Navigation/URL State, Touch/Interaction, Safe Areas, Dark Mode, Locale/`Intl.*`, Hydration Safety).
3. Output terse, high-signal findings grouped by file in `file:line` format.

---

## 7. Pre-Ship Verification Checklist

- [ ] Rendered UI inspected across desktop and mobile breakpoints (zero clipping, horizontal overflow, or placeholder URLs).
- [ ] All interactive controls are semantic (`<button>`, `<a>`/`<Link>`, `<label>`), keyboard reachable, and show `:focus-visible` rings.
- [ ] Forms preserve paste, use `autocomplete` + proper `type`/`inputmode`, validate inline, and focus first error on submit.
- [ ] Contrast >= 4.5:1 body / >= 3:1 large text; `prefers-reduced-motion` honored; async updates use `aria-live="polite"`.
- [ ] Dependencies verified in `package.json` (Tailwind v3/v4 syntax consistent, React Server/Client boundaries clean).
