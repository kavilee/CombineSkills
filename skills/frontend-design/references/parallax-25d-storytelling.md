# 4K Multi-Plane 2.5D Scroll-Driven Parallax Storytelling

Workflow adapted from [`google-gemini/demolab`](https://github.com/google-gemini/demolab) (`nano-banana-parallax`, Apache-2.0) for building immersive, scroll-driven `4K` (`3840 × 2160`) 2.5D storytelling microsites with native RGBA transparent foreground layers and Playwright contrast QA.

---

## Stage 1: Shot, Sightline & Continuity Plan

Before generating images or writing code, plan **5 to 6 scenes** (a full-bleed opening cover, at least 3 distinct middle story chapters, and a closing finale):

1. **Opening Cover (`p = 0`) — Cinema Title Card with Hidden Top Chrome:**
   - Keep header elements hidden at `p = 0` (`opacity: 0; visibility: hidden; pointer-events: none` or `inert` so hidden links are not Tab-focusable).
   - Once scrolling begins, reveal only a bar-free corner header with generous top padding: brand wordmark top-left, 1–2 primary CTA buttons top-right (opening `<dialog>` modals). Avoid floating pill navs or top-center links that cut across focal imagery.
   - **Monumental Z-Sandwiched Cover Title:** Place the giant cover title inside the shared `16:9` layer stack, sandwiched in Z-order **between `z-scene` (behind) and `z-mid`/`z-near` (in front)**. Letting a foreground silhouette partially overlap the bottom or outer edge of the huge letters—while keeping copy legible—creates unmistakable 2.5D depth on frame one.

2. **3 Real Depth Planes Per Scene (`z-scene` + `z-mid` + `z-near`):**
   - **`z-scene` (`z-far`):** Opaque base plate with the primary focal landmark/subject and an open sightline.
   - **`z-mid`:** Grounded closer element bled off the bottom or side edge in an open counter-balance zone, drifting faster than `z-scene`.
   - **`z-near`:** Close framing element (`0.5–2m` from lens) along 1–2 outer borders or an aperture shell, drifting `2×–3×` faster than `z-scene` with subtle opposing pointer parallax and optional shallow-DOF bokeh.
   - **Open Copy Pocket:** Reserve `45–55%` calm, low-detail negative space (sky, shadow, wall, open water) tall enough to hold the headline and the last line of body/footer text without colliding with busy horizons.

---

## Stage 2: Layer-by-Layer Asset Generation & Visual Gates

1. **Generate `z-scene` first (`--background opaque`):**
   - Explicitly encode where the hero sightline sits, where the uncluttered copy pocket sits, and which corners remain simple for `z-mid`/`z-near`.
2. **Visually inspect `z-scene` *before* prompting foreground layers (Two Gates):**
   - **Gate A — Sightline & Foreground Pockets:** Confirm planned `z-mid` / `z-near` zones are unobstructed; move or re-roll if a focal landmark landed in a foreground zone.
   - **Gate B — Last-Line Vertical Clearance:** Trace where the lowest line of body, CTA, or footer text sits on a short `16:9` laptop screen (`1366 × 768`, typically `10%` to `56–62%` viewport height). Ensure no dark treeline or busy ledge cuts through that band.
3. **Generate `z-mid` and `z-near` with native RGBA transparency:**
   - Pass `--background transparent` alongside a `--ref` to the confirmed `z-scene` plate (e.g., via `gemini-nano-banana-3` or transparent PNG workflow).
   - Match `z-scene`'s exact **camera elevation angle, real-world physical scale, and believable surface contact** (avoid floating furniture or mismatched perspectives).
   - Clean RGBA edge bleed (`sharp` / alpha cleanup) and inspect non-transparent bounding boxes before compositing.

---

## Stage 3: Scene-Authentic Transitions & Optical Focus

Choose transitions native to the space and ensure moving foreground layers clear `100%` of the viewport before culling:
- **Zoom forward** through an aperture, doorway, or parted foliage already framing the outgoing scene.
- **Lateral track / vertical tilt** past a solid foreground spine (column, trunk, wall pier): keep both `4K` plates at `opacity: 1` and mask the incoming scene via `clip-path` inside the foreground object's opaque spine to prevent double-exposure ghosting.
- **Lift an overhead element** (awning, curtain, *noren*, low bough) off the top edge, or **part symmetrical doors/shutters** across the seam before swapping scenes.
- **Selective optical focus (1–3 moments max):** Apply `filter: blur(...)` when zooming past an ultra-close foreground layer or softly defocusing a busy background behind a reading beat, then reset `el.style.filter = "none"` once blur nears zero to free GPU surfaces.

---

## Stage 4: Natural Contrast & Playwright Pixel QA

- **Default to `text-shadow: none`** and transparent copy blocks by placing high-contrast ink over calm negative space.
- If QA shows marginal contrast where repositioning or rack-focus cannot solve it, add a softly feathered `::before` `radial-gradient(closest-side, ...)` scrim that fades to `0` well before any box edge; reserve subtle `text-shadow` strictly as a last resort on isolated lines.
- **Playwright QA Gate:** Capture and inspect desktop (`1440×900`, `1366×768`) and mobile (`390×844`) viewports across every chapter rest window to verify:
  - Copy remains clear of foreground silhouettes and edges;
  - Body text meets WCAG AA contrast (`>= 4.5:1`) against the actual rendered pixels behind each text block;
  - `prefers-reduced-motion` disables scroll scrubbing/pointer parallax cleanly while keeping all content reachable.
