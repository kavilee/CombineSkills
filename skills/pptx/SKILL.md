---
name: pptx
description: "Create, read, analyze, edit, restyle, validate, and visually verify PowerPoint presentations and templates (.pptx, .potx, legacy .ppt). Use when building decks from scratch with PptxGenJS (theme-driven structured decks or modular multi-slide builds), extracting slide text/tables/charts/notes, adapting existing templates via XML workflows (slide duplication, reordering, cleanup, formatting), selecting palettes/fonts/radius-spacing style recipes, or running OOXML schema validation and LibreOffice/Poppler visual QA."
---

# PPTX Creation, Editing, Design System & Visual QA

Choose the right workflow for the deck, enforce visual craft and PptxGenJS/OOXML invariants, and finish with content, schema, and visual page-rendering QA.

## Overview & Mode Selection

| Task | Primary Path | Key References & Scripts |
|------|--------------|--------------------------|
| **Create new deck (Theme-driven, editable PowerPoint)** | `pptxgenjs` + `THEME` + `defineSlideMaster()` + [scripts/apply_theme.js](scripts/apply_theme.js) | [references/pptxgenjs.md](references/pptxgenjs.md), [references/design-system.md](references/design-system.md) |
| **Create large/modular deck (per-slide JS modules)** | `slides/slide-XX.js` (`createSlide(pres, theme)`) + `slides/compile.js` | [references/ppt-orchestra.md](references/ppt-orchestra.md), [references/slide-making.md](references/slide-making.md), [references/slide-types.md](references/slide-types.md) |
| **Edit existing deck or `.potx` template** | Unpack ZIP → `add_slide.py` / `<p:sldIdLst>` / `clean.py` → edit XML → zip → `validate.py` | [scripts/add_slide.py](scripts/add_slide.py), [scripts/clean.py](scripts/clean.py), [references/editing.md](references/editing.md), [references/ppt-editing.md](references/ppt-editing.md) |
| **Read / inspect deck content & layouts** | [scripts/slide_text.py](scripts/slide_text.py) + [scripts/thumbnail.py](scripts/thumbnail.py) (`markitdown` optional) | [scripts/slide_text.py](scripts/slide_text.py), [scripts/thumbnail.py](scripts/thumbnail.py) |
| **Legacy `.ppt` conversion** | LibreOffice headless | `python3 scripts/office/soffice.py --headless --convert-to pptx file.ppt` |

---

## Environment & Tooling

- **Node.js:** `pptxgenjs` (preinstalled — `require('pptxgenjs')` directly; `npm install pptxgenjs` only if missing); optional crisp vector-to-PNG icons via `react-icons`, `react`, `react-dom`, `sharp`.
- **Python:** `python-pptx`, `Pillow`, `defusedxml`, `lxml` (for bundled scripts and XML transforms); `markitdown[pptx]` optional for quick extraction.
- **Rendering & QA:** LibreOffice via [scripts/office/soffice.py](scripts/office/soffice.py) (prevents sandbox socket hangs), Poppler (`pdftoppm`), and [scripts/office/validate.py](scripts/office/validate.py).

---

## Step-by-Step Workflows

### Mode A: Create from Scratch

#### 1. Plan Narrative & Slide Types
- Use one message per slide and a clear arc (pyramid structure for executive decks: main takeaway → executive summary → themed sections → conclusion/next steps; ~1.5–2 min/slide for live talks).
- Classify every slide into one of the **5 page types** ([references/slide-types.md](references/slide-types.md)): **Cover**, **Table of Contents**, **Section Divider**, **Content** (Text, Mixed Media, Data Visualization, Comparison, Timeline/Process, Image Showcase), or **Summary / Closing**.
- Vary layouts across consecutive slides (2-column, icon+text rows, 2×2/2×3 grids, half-bleed imagery, 60–72pt stat callouts, comparison cards, process timelines). Never create plain bullet-only slides.

#### 2. Choose Architecture: Structured Theme Deck vs. Modular Per-Slide Build

**Option A1 — Structured Theme-Driven Deck (Recommended for unified PowerPoint theme restyling):**
1. Define `THEME = { name, headFontFace, bodyFontFace, colors: { dk1, lt1, dk2, lt2, accent1..accent6, hlink, folHlink } }`. Set `pres.theme` with the two fonts only; use `"+mj-lt"` / `"+mn-lt"` for chart `*FontFace` options.
2. Reference `const C = pres.SchemeColor` (`C.text1`/`dk1`, `C.background1`/`lt1`, `C.accent1`…) everywhere PowerPoint supports theme colors. Note hex-only fields that require literal hex from `THEME`: `valGridLine.color`, `catGridLine.color`, `shadow.color`, and multi-color `chartColors`/`invertedColors`.
3. Declare `pres.addSection({ title })` before each section and pass `sectionTitle` on every `addSlide` (and check `slide.newAutoPagedSlides` for table continuations).
4. Define reusable frames via `defineSlideMaster()` (title, divider, title-only, chart+commentary, table) with named placeholders carrying explicit `color`, margins clearing footers, and footer/slideNumber elements on the layout.
5. Fill by placeholder name (`addText("...", { placeholder: "title" })`), remembering that `addImage({ placeholder })` and `addTable({ placeholder })` only inherit `x`/`y` — pass explicit `w`/`h` (and `x`, `y`, `autoPageSlideStartY` on tables).
6. Write the `.pptx`, then inject theme colors:
   ```javascript
   await pres.writeFile({ fileName: "deck.pptx" });
   const { applyTheme } = require("./scripts/apply_theme.js");
   await applyTheme("deck.pptx", THEME);
   ```

**Option A2 — Modular Per-Slide Build (Recommended for large decks / parallel generation):**
- Create `slides/slide-01.js`, `slide-02.js`, … each exporting a **synchronous** `createSlide(pres, theme)` function and `slideConfig`, plus a `require.main === module` preview block writing `slide-XX-preview.pptx` ([references/slide-making.md](references/slide-making.md), [references/ppt-orchestra.md](references/ppt-orchestra.md)).
- Enforce the exact 5-key `theme` contract (`primary`, `secondary`, `accent`, `light`, `bg`) and combine via `slides/compile.js`.

#### 3. Critical PptxGenJS Pitfalls (Avoid File Corruption)
- **Canvas size:** Set `pres.layout = "LAYOUT_16x9"` (`10" × 5.625"`, default) or `"LAYOUT_WIDE"` (`13.3" × 7.5"`) before adding slides. Coordinates past bounds are written off-slide, not clamped.
- **Hex colors:** Use 6-char hex without `#` (`"FF0000"`). Adding `#` or 8-digit alpha (`"00000020"`) **corrupts the file**. Use `transparency: 0–100` on fills/images and `opacity: 0.0–1.0` on shadows.
- **Never share option objects:** PptxGenJS mutates options (e.g., `shadow`) in place to EMU on first use — construct a fresh object per `add*` call.
- **Shadows:** `offset` must be `>= 0` (negative offset corrupts). For upward shadows, use `angle: 270` with positive `offset`.
- **Text & lists:** Use `charSpacing` (not `letterSpacing`, which is ignored); set `isTextBox: true` on non-placeholder `addText` for accessibility; set `margin: 0` when aligning text flush with shapes/lines; use `bullet: true` + `breakLine: true` (all items except last) + `paraSpaceAfter` (never literal `•` or `lineSpacing`); put speaker notes in `slide.addNotes("...")`.
- **Shapes & backgrounds:** `rectRadius` works only on `ROUNDED_RECTANGLE` (not `RECTANGLE`); gradient fills are unsupported (use solid fills or a background gradient image).
- **Native charts:** Keep charts native via `addChart()` (use an image only for non-native types like Sankey/chord/network). Style charts cleanly (`showTitle`, `showValue: true`, `chartColors`, quiet gridlines). On stacked bar/column charts, `dataLabelPosition` must be `ctr`, `inEnd`, or `inBase` (`outEnd` **corrupts the file**). Combo charts using `secondaryValAxis`/`secondaryCatAxis` **must** specify both `valAxes` and `catAxes` (two entries each) or PowerPoint discards the chart.
- **XML escaping & presentation order:** Escape `&` as `&amp;` in `pres.company`, `defineSlideMaster` `title`, and matching `masterName`. Never reorder `<p:presentation>` children (`<p:notesMasterIdLst>` after `<p:sldIdLst>`).

---

### Mode B: Edit Existing Decks & Templates (`.pptx` / `.potx`)

Read [references/editing.md](references/editing.md) and [references/ppt-editing.md](references/ppt-editing.md).

1. **Inspect layouts & text first:**
   ```bash
   python3 scripts/slide_text.py template.pptx
   # Always pass a deck-specific prefix so grids never overwrite another deck's thumbnails
   python3 scripts/thumbnail.py template.pptx template-thumbs
   ```
   *(If input is `.potx`, copy to a `.pptx` filename for `thumbnail.py`, and keep `.potx` on the final packed output.)*
2. **Unpack safely and perform ALL structural changes before editing slide content:**
   ```bash
   python3 -c "import sys,zipfile; zipfile.ZipFile(sys.argv[1]).extractall('unpacked')" template.pptx
   python3 scripts/add_slide.py unpacked/ slide2.xml --after slide2.xml
   # Reorder or delete <p:sldId> entries in unpacked/ppt/presentation.xml, then purge orphans:
   python3 scripts/clean.py unpacked/
   ```
   - Never copy slide XML files manually (`add_slide.py` handles rels, notes refs, and `[Content_Types].xml`). Note that duplicating a slide shares underlying chart/SmartArt parts with its source.
   - Do not use `python-pptx` for template cloning (`add_slide(layout)` cannot duplicate slides, `text_frame.text = ...` wipes formatting, and `add_picture` rejects SVG/EMF).
3. **Edit slide XML (`unpacked/ppt/slides/slideN.xml`) carefully:**
   - If scripting transforms, parse with `defusedxml.minidom` — `xml.etree.ElementTree` rewrites namespace prefixes and corrupts decks.
   - Delete **entire groups** (image + shapes + text boxes) when source content has fewer items than template slots, and remove `<p:timing>` if deleting an animated shape so PowerPoint does not prompt for repair.
   - Use one `<a:p>` per list item/paragraph (copy sibling `<a:pPr>`), set `b="1"` on `<a:rPr>` for titles/headers/inline labels, let bullets inherit or override via `<a:buChar>`/`<a:buAutoNum>`/`<a:buNone>` (never literal `•`), use `xml:space="preserve"` for leading/trailing spaces, and encode smart quotes as `&#x201C;` / `&#x201D;` / `&#x2018;` / `&#x2019;`.
4. **Repack (removing stale archive first) and validate against original:**
   ```bash
   (cd unpacked && rm -f ../out.pptx && zip -XrDy ../out.pptx .)
   python3 scripts/office/validate.py out.pptx --original template.pptx
   ```

---

## Design, Palette, Typography & Style Recipes

Consult [references/color-font.md](references/color-font.md), [references/design-style.md](references/design-style.md), and [references/design-system.md](references/design-system.md) when selecting visuals:

1. **Color Discipline:**
   - Pick a domain-specific palette (18 curated schemes in [references/color-font.md](references/color-font.md) + 10 inspirations in this workflow) with 60–70% dominant weight, 1–2 supporting tones, and 1 sharp accent. Use dark/light contrast (e.g., dark cover & closer, light body) or full dark mode.
   - Stick strictly to the chosen palette; no CSS/PPT gradients and no animations/transitions.
2. **Style Recipes (consistent `rectRadius` & spacing on `10" × 5.625"`):**
   - **Sharp & Compact** (`0–0.05"` radius, `0.3"` margins) — data-heavy, financial, engineering
   - **Soft & Balanced** (`0.08–0.12"` radius, `0.4"` margins) — general corporate & executive
   - **Rounded & Spacious** (`0.15–0.25"` radius, `0.5"` margins) — product, marketing, modern storytelling
   - **Pill & Airy** (`0.3–0.5"` radius, `0.6"` margins) — launches, brand showcases
   - Maintain `outer container radius >= inner element radius`.
3. **Typography & LibreOffice QA Trustworthiness:**
   - **Safe fonts** (metric-accurate in both PowerPoint and LibreOffice QA): `Arial`, `Calibri`, `Cambria`, `Times New Roman`, `Courier New`, `Bookman Old Style`, `Century Schoolbook` (and `Microsoft YaHei` for Chinese).
   - Pair safe serif headers (`Cambria`, `Bookman Old Style`) with safe sans body (`Calibri`, `Arial`). Avoid `Aptos` (missing from LibreOffice and older Office). If using non-safe display fonts (`Georgia`, `Trebuchet MS`, `Consolas`, `Garamond`), leave ~10% container width slack.
   - Scale: Slide title `36–44pt` bold (no trailing period), section header `20–24pt` bold, body `14–16pt` (normal weight — never bold whole body paragraphs), captions/sources `10–12pt` muted (hard floor: `14pt` body / `10pt` captions on new decks).
4. **Hard Anti-Slop Prohibitions:**
   - **NEVER** draw accent lines under slide titles.
   - **NEVER** add decorative color bars or edge stripes (full-width header/footer bars, vertical side stripes, single-side card borders). Differentiate cards via subtle background tint, soft shadow, or icons.
   - Do not default to generic blue or unrequested warm-cream backgrounds (`F5F5DC`, `FAF0E6`, `FFF8E1`).
   - Include a subtle bottom-right page badge (`x: 9.3"`, `y: 5.1"`) on non-cover slides when not using a master `slideNumber`.

---

## Mandatory 3-Gate QA Loop

Assume the first render has defects ([references/pitfalls.md](references/pitfalls.md)). Complete all three gates and at least one fix-and-verify cycle:

### Gate 1: Content QA
```bash
python3 scripts/slide_text.py output.pptx
python3 scripts/slide_text.py output.pptx | grep -iE "\bx{3,}\b|lorem|ipsum|\bTODO|\[insert|this.*(page|slide).*layout"
```
Verify completeness, order, typos, and zero leftover placeholder strings.

### Gate 2: File & Schema QA
```bash
python3 scripts/office/validate.py output.pptx                      # built from scratch
python3 scripts/office/validate.py output.pptx --original src.pptx  # template-derived
```
Always pass `--original` for template-derived decks so inherited template schema warnings don't mask regressions. Fix every reported error in your generator or XML before continuing.

### Gate 3: Visual Page-Rendering QA
```bash
mkdir -p tmp/pptx_qa
python3 scripts/office/soffice.py --headless --convert-to pdf output.pptx --outdir tmp/pptx_qa
rm -f tmp/pptx_qa/slide-*.jpg
pdftoppm -jpeg -r 150 tmp/pptx_qa/output.pdf tmp/pptx_qa/slide
ls -1 "$PWD"/tmp/pptx_qa/slide-*.jpg
```
Inspect every rendered slide image directly:
- **Text overflow or clipping** at box/slide edges (check first; cut text, widen container, or split slide — never shrink body below `14pt` on new decks)
- **Overlapping shapes/text**, colliding footers/sources, `< 0.3"` gaps, or `< 0.5"` edge margins
- **Broken word/number wraps** (e.g., `"26"` / `"M"` split across lines)
- **Low-contrast text or icons**, orphaned template shapes, or drifting title positions / inconsistent chart styles across slides

After fixing any issue, re-run all conversion commands above (`soffice.py` → `pdftoppm`) and re-inspect affected slides. Delete `tmp/pptx_qa/` when done.

---

## Bundled Scripts & References

### References
- Planning & Modular Workflow: [references/ppt-orchestra.md](references/ppt-orchestra.md), [references/slide-types.md](references/slide-types.md), [references/slide-making.md](references/slide-making.md)
- PptxGenJS API & Pitfalls: [references/pptxgenjs.md](references/pptxgenjs.md), [references/pitfalls.md](references/pitfalls.md)
- Visual Design System: [references/design-system.md](references/design-system.md), [references/color-font.md](references/color-font.md), [references/design-style.md](references/design-style.md)
- Template & XML Editing: [references/editing.md](references/editing.md), [references/ppt-editing.md](references/ppt-editing.md)

### Scripts & Licenses
- Inspection & Thumbnails: [scripts/slide_text.py](scripts/slide_text.py), [scripts/thumbnail.py](scripts/thumbnail.py)
- Template / XML Package Ops: [scripts/add_slide.py](scripts/add_slide.py), [scripts/clean.py](scripts/clean.py), [scripts/apply_theme.js](scripts/apply_theme.js)
- Validation & LibreOffice Conversion: [scripts/office/validate.py](scripts/office/validate.py), [scripts/office/soffice.py](scripts/office/soffice.py)
- Licenses: [LICENSE.anthropic.txt](LICENSE.anthropic.txt), [LICENSE.minimax.txt](LICENSE.minimax.txt)

---

## Verification Checklist

- [ ] Varied layouts across slides; zero plain bullet-only slides; zero accent underlines under titles or decorative edge stripes.
- [ ] Content QA (`slide_text.py` + placeholder grep) clean.
- [ ] File QA (`scripts/office/validate.py`, with `--original` if template-based) passes with zero errors.
- [ ] Visual QA (`soffice.py` → `pdftoppm` → inspect every slide JPEG) confirms zero text overflow, overlap, low contrast, orphan shapes, or inconsistent title/chart placement.
- [ ] Temporary QA images/files cleaned up and final `.pptx`/`.potx` saved at target path.

---

## Upstream Attribution

Synthesized from:
- `anthropics/skills` (`skills/pptx`) — Apache 2.0 ([LICENSE.anthropic.txt](LICENSE.anthropic.txt))
- `MiniMax-AI/skills` (`skills/pptx-generator` & `plugins/pptx-plugin/skills/*`) — MIT ([LICENSE.minimax.txt](LICENSE.minimax.txt))
