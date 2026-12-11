---
name: pdf
description: "Create, read, extract, edit, reformat, fill, transform, and visually verify PDF documents (.pdf). Use when tasks involve generating polished reports, proposals, resumes, or academic PDFs from scratch; restyling or reformatting Markdown/text/PDF inputs; extracting text, tables, metadata, or embedded images (including OCR on scanned PDFs); merging, splitting, rotating, cropping, watermarking, repairing, or encrypting/decrypting PDFs; or filling both fillable AcroForm and flat/non-fillable PDF forms. Always verify visual output by rendering pages to PNG with Poppler (`pdftoppm`) and inspecting every page."
---

# PDF Processing, Creation & Form-Filling

## Overview & Mode Selection

Choose the workflow that matches the task before writing code or running scripts:

| Goal | Mode | Primary Tooling |
|------|------|-----------------|
| **Create polished, client-ready PDF** (report, proposal, resume, academic paper, portfolio) | **Create (Design Pipeline)** | [scripts/make.sh](scripts/make.sh) (`palette.py` → `cover.py` → `render_cover.js` → `render_body.py` → `merge.py`) |
| **Create bespoke programmatic layout** (invoices, certificates, custom canvas drawing) | **Create (Custom ReportLab / pdf-lib)** | `reportlab` (Python) or `pdf-lib` (Node) — see [references/reference.md](references/reference.md) |
| **Restyle / reformat** an existing `.md`, `.txt`, `.pdf`, or `.json` | **Reformat** | [scripts/make.sh](scripts/make.sh) `reformat` ([scripts/reformat_parse.py](scripts/reformat_parse.py) → Create pipeline) |
| **Fill form fields** (fillable AcroForm or flat/scanned form) | **Fill Forms** | [scripts/check_fillable_fields.py](scripts/check_fillable_fields.py) → [references/forms.md](references/forms.md) |
| **Merge, split, rotate, crop, watermark, encrypt, repair** | **Transform** | `pypdf` or `qpdf` |
| **Extract text, tables, images, or OCR scans** | **Extract / Analyze** | `pdfplumber`, `pdftotext`, `pdfimages`, `pytesseract` |

> **Rule of thumb:** If the user already has a source document to restyle, use **Reformat**; if generating new content where visual quality matters, read [references/design.md](references/design.md) first and use **Create (Design Pipeline)**; if layout fidelity is critical on any output, finish with the **Visual Page-Rendering QA Loop**.

---

## Environment & Tooling

### Dependency Check & Auto-Install

```bash
bash scripts/make.sh check   # Verify python3, reportlab, pypdf, node, playwright, matplotlib
bash scripts/make.sh fix     # Auto-install missing Python/Playwright deps
```

### Core Libraries & System Tools

- **Python (`uv pip install` or `python3 -m pip install`)**:
  - `reportlab` — body PDF generation, tables, Platypus flowables, custom canvas drawing
  - `pypdf` — reading, merging, splitting, rotating, cropping, watermarking, encrypting, AcroForm inspection/writing
  - `pdfplumber` — layout-aware text extraction, structured table extraction, form coordinate discovery
  - `pypdfium2` — fast PDFium-based page rendering and text extraction (see [references/reference.md](references/reference.md))
  - `matplotlib` — native Python rendering of `math` (LaTeX mathtext), `chart`, and `flowchart` blocks
  - `pdf2image` + `pytesseract` + `Pillow` — page-to-image conversion and OCR on scanned PDFs
- **Node.js (18+)**:
  - `playwright` + Chromium — headless HTML-to-PDF rendering for editorial covers ([scripts/render_cover.js](scripts/render_cover.js))
  - `pdf-lib` / `pdfjs-dist` — JavaScript PDF manipulation and coordinate text/annotation inspection (see [references/reference.md](references/reference.md))
- **CLI Tools**:
  - Poppler (`brew install poppler` / `apt-get install -y poppler-utils`): `pdftoppm`, `pdftotext`, `pdfimages`
  - `qpdf`: fast CLI merge/split/linearize/repair/256-bit encryption
  - `pdftk` (optional): legacy burst/rotate/merge

---

## Step-by-Step Workflows

### Mode A: Create from Scratch (Token-Driven Design Pipeline)

**Read [references/design.md](references/design.md) before starting.** Design tokens (`tokens.json`) generated from document metadata flow across cover and body so typography, margins, and accent color stay unified.

1. **Write `content.json`** using structured blocks:
   - Headings & prose: `h1`, `h2`, `h3`, `body` (supports `<b>`, `<i>`, `<font>`), `bullet`, `numbered` (auto-resets between non-numbered blocks), `callout`, `caption`, `divider`, `pagebreak`, `spacer` (`pt`).
   - Structured data & visuals:
     - `table`: `{"type": "table", "headers": [...], "rows": [[...]], "col_widths": [0.3, 0.5, 0.2], "caption": "..."}`
     - `image` / `figure`: `{"type": "figure", "path": "chart.png", "caption": "..."}` (`figure` auto-numbers `"Figure N:"` across `figure`, `chart`, `flowchart`)
     - `code`: `{"type": "code", "language": "python", "text": "..."}`
     - `math`: `{"type": "math", "text": "\\int_0^\\infty e^{-x^2} dx", "label": "(1)"}` (rendered via matplotlib mathtext)
     - `chart`: `{"type": "chart", "chart_type": "bar|line|pie", "labels": [...], "datasets": [{"label": "...", "values": [...]}]}`
     - `flowchart`: `{"type": "flowchart", "nodes": [{"id": "s", "label": "Start", "shape": "oval|rect|diamond|parallelogram"}], "edges": [{"from": "s", "to": "p", "label": "..."}]}`
     - `bibliography`: `{"type": "bibliography", "items": [{"id": "1", "text": "..."}], "title": "References"}`

2. **Choose `--type` and a context-matched `--accent` hex:**
   - Document types (15 total, mapped to 13 cover patterns in [references/design.md](references/design.md)):
     `report` (`fullbleed`), `proposal` (`split`), `resume` (`typographic`), `portfolio` (`atmospheric`), `academic` (`typographic`), `general` (`fullbleed`), `minimal` (`minimal`), `stripe` (`stripe`), `diagonal` (`diagonal`), `frame` (`frame`), `editorial` (`editorial`), `magazine` (`magazine`), `darkroom` (`darkroom`), `terminal` (`terminal`), `poster` (`poster`).
   - Pick a muted, domain-appropriate accent rather than generic blue:
     - Legal / finance / compliance: `#1C3A5E`, `#2E3440`, `#3D4C5E`
     - Healthcare / medical: `#2A6B5A`, `#3A7D6A`
     - Engineering / tech: `#2D5F8A`, `#3D4F8A`
     - Sustainability: `#2E5E3A`, `#4A5E2A`
     - Creative / arts: `#6B2A35`, `#5A2A6B`, `#8A3A2A`
     - Academic: `#2A5A6B`, `#2A4A6B`

3. **Run the pipeline:**

```bash
bash scripts/make.sh run \
  --title "Q3 Strategy Review" \
  --type proposal \
  --author "Strategy Team" \
  --date "October 2025" \
  --accent "#2D5F8A" \
  --content content.json \
  --out report.pdf
```

Optional cover flags: `--subtitle "..."`, `--abstract "..."` (`magazine`/`darkroom`), `--cover-image "path_or_url"` (`magazine`/`darkroom`/`poster`), `--cover-bg "#HEX"`.

4. **Custom ReportLab Creation (when building custom layouts directly):**
   Use `SimpleDocTemplate` + `Paragraph` / `Table` / `TableStyle` / `KeepTogether` (or `canvas.Canvas` for fixed coordinates). Always set explicit margins (never rely on ReportLab's tight defaults) and follow the XML markup rules below for subscripts/superscripts.

---

### Mode B: Reformat / Restyle an Existing Document

Convert `.md`, `.txt`, `.pdf`, or `.json` into `content.json` and feed it directly into the Create pipeline:

```bash
bash scripts/make.sh reformat \
  --input source.md \
  --title "Annual Report" \
  --type report \
  --author "Research Team" \
  --out output.pdf
```

Inspect the intermediate parsed structure if needed via [scripts/reformat_parse.py](scripts/reformat_parse.py), adjust block types (e.g., upgrading plain paragraphs to `callout` or `table`), and re-run `make.sh run`.

---

### Mode C: Fill PDF Forms

**Follow this exact order; do not guess field names or coordinates.** Full details and JSON schemas are in [references/forms.md](references/forms.md).

1. **Check whether the PDF has fillable AcroForm fields:**

```bash
python3 scripts/check_fillable_fields.py input.pdf
```

2. **Path 1 — Fillable AcroForm PDFs** (choose either workflow):
   - **Quick inspect + write (MiniMax helpers):**
     ```bash
     python3 scripts/fill_inspect.py --input form.pdf
     python3 scripts/fill_write.py --input form.pdf --out filled.pdf \
       --values '{"FirstName": "Jane", "Agree": "true", "Country": "US"}'
     ```
     (`checkbox` uses `"true"`/`"false"`; `dropdown` and `radio` must match the exact allowed values printed by `fill_inspect.py`.)
   - **Structured batch validation (Anthropic helpers):**
     ```bash
     python3 scripts/extract_form_field_info.py form.pdf field_info.json
     python3 scripts/convert_pdf_to_images.py form.pdf form_pages/
     # Build field_values.json matching field_info.json IDs, pages, and checked/radio values
     python3 scripts/fill_fillable_fields.py form.pdf field_values.json filled.pdf
     ```

3. **Path 2 — Non-Fillable (Flat or Scanned) PDFs:**
   - First extract structure coordinates:
     ```bash
     python3 scripts/extract_form_structure.py form.pdf form_structure.json
     ```
   - If `form_structure.json` yields clear text labels (`Approach A`), compute `entry_bounding_box` from PDF coordinates (`pdf_width`/`pdf_height`).
   - If scanned/image-based with no usable text labels (`Approach B`), convert to PNGs via [scripts/convert_pdf_to_images.py](scripts/convert_pdf_to_images.py), refine pixel boxes using ImageMagick crops (`magick page_1.png -crop WxH+X+Y +repage crop.png`), and record `image_width`/`image_height` in `fields.json`.
   - Validate boxes for collisions and font-size fit, draw visual check boxes if needed, and annotate:
     ```bash
     python3 scripts/check_bounding_boxes.py fields.json
     python3 scripts/create_validation_image.py 1 fields.json form_pages/page_1.png check_p1.png
     python3 scripts/fill_pdf_form_with_annotations.py form.pdf fields.json filled.pdf
     ```
   - Always render `filled.pdf` to PNGs and visually inspect placement.

---

### Mode D: Transform & Manipulate Existing PDFs

Use `pypdf` for Python scripts and `qpdf` for fast CLI operations:

- **Merge:** `qpdf --empty --pages doc1.pdf doc2.pdf -- merged.pdf` (or `PdfWriter` + `add_page`).
- **Split / extract ranges:** `qpdf input.pdf --pages input.pdf 1,3-5,10-end -- out.pdf` or `qpdf --split-pages=3 input.pdf group_%02d.pdf`.
- **Rotate:** `qpdf input.pdf output.pdf --rotate=+90:1` (or `page.rotate(90)` in `pypdf`).
- **Crop:** adjust `page.mediabox.{left,bottom,right,top}` in points with `pypdf`.
- **Watermark:** `page.merge_page(watermark_page)` in `pypdf`.
- **Encrypt / decrypt:** `qpdf --encrypt user owner 256 --print=none --modify=none -- in.pdf enc.pdf` / `qpdf --password=SECRET --decrypt enc.pdf dec.pdf`.
- **Repair / optimize for web:** `qpdf --check bad.pdf`, `qpdf --fix-qdf bad.pdf repaired.pdf`, `qpdf --linearize in.pdf opt.pdf`.

---

### Mode E: Extract Text, Tables, Images & OCR

- **Plain text (fastest):** `pdftotext -layout input.pdf output.txt` (or `-bbox-layout` for XML bounding boxes).
- **Structured tables & coordinate text:** `pdfplumber` (`page.extract_text()`, `page.extract_tables(table_settings)`, `page.within_bbox(...)`, `page.to_image(resolution=150)` for visual debugging).
- **Embedded images (original quality):** `pdfimages -all input.pdf images/img` (or `pdfimages -list input.pdf` to inspect first).
- **Scanned PDFs (OCR):** render pages via `pdf2image.convert_from_path()` (or `pypdfium2`) and run `pytesseract.image_to_string(image)`.

---

## Design & Formatting Rules

1. **One semantic accent color:** Use a single accent color derived from the document's domain and audience, with >= 4.5:1 contrast against the cover background. Restrict accent usage on inner pages to section rules, callout left borders, table header backgrounds, and page header rules (< 8 accent touches per page). Never color body text with the accent.
2. **Avoid AI-template clichés:** Never use purple gradients on white, navy+gold clichés, drop shadows on text, card chrome around body sections, rounded corners outside subtle callouts (4px max), or emoji/icon fonts that fail silently in headless Chromium.
3. **Typography & margins:**
   - Keep to two typefaces maximum (cover HTML supports Google Fonts via `@import`; body pages via ReportLab use system-safe `Times-Bold` / `Helvetica` or embedded TTFs).
   - Set generous page margins explicitly (e.g., `2.8cm` outer/top, `2.5cm` bottom in `tokens.json`; never ReportLab's tight defaults).
   - **Never use Unicode subscript/superscript characters** (`₀₁₂₃`, `⁰¹²³`) in ReportLab — built-in fonts lack those glyphs and render solid black squares. Always use ReportLab XML tags in `Paragraph`: `H<sub>2</sub>O`, `x<super>2</super>`.
   - **Use ASCII hyphens only (`-`).** Avoid U+2011 (non-breaking hyphen) and exotic Unicode dashes that cause missing-glyph boxes or wrapping defects.
   - Keep citations and references human-readable; never leave tool tokens or placeholder strings (`TODO`, `XXXX`, `[insert ...]`).
4. **Cover CSS requirements** (if customizing [scripts/cover.py](scripts/cover.py)):
   - Enforce `body { margin: 0; padding: 0; }` and `html, body { width: 794px; height: 1123px; overflow: hidden; }`.
   - Use inline SVG or `<canvas>` for textures rather than CSS `background-image`.

---

## Mandatory Visual Page-Rendering QA Loop

Do **not** rely on text extraction alone (`pdfplumber` / `pypdf`) to judge layout fidelity. After generating or meaningfully updating any PDF, render every page to PNG and inspect the images directly:

```bash
mkdir -p tmp/pdf_qa
pdftoppm -png -r 150 output.pdf tmp/pdf_qa/page
# Alternative Python helper (scales to <=1000px for quick inspection):
# python3 scripts/convert_pdf_to_images.py output.pdf tmp/pdf_qa/
ls -1 tmp/pdf_qa/page*.png
```

Inspect every rendered page for:
- Clipped, overlapping, or overflowing text and elements
- Broken tables, awkward page splits, or orphaned headings (wrap heading + rule in `KeepTogether`)
- Solid black squares (missing glyphs from Unicode subscripts/superscripts or missing fonts)
- Misaligned form-fill annotations or clipped checkboxes
- Missing headers/footers, wrong page numbers, or illegible low-contrast text

Fix every defect at the source (`content.json`, generator script, or `fields.json`), **re-render all affected pages**, and verify zero visual defects before delivering. Clean up temporary QA files (`tmp/pdf_qa/`) when finished.

---

## Bundled Scripts & References

### References
- [references/design.md](references/design.md) — Token-driven palette logic, 13 cover patterns, typography scale, spacing tokens, block type reference (`math`, `chart`, `flowchart`, `bibliography`)
- [references/forms.md](references/forms.md) — Step-by-step fillable AcroForm and non-fillable structure/zoom-refinement form-filling guide
- [references/reference.md](references/reference.md) — `pypdfium2`, JavaScript (`pdf-lib`, `pdfjs-dist`), advanced `qpdf`/`poppler-utils`/`pdfplumber`/`reportlab` recipes, memory & repair tips

### Scripts (Design & Reformat Pipeline)
- [scripts/make.sh](scripts/make.sh) — Unified CLI (`check`, `fix`, `run`, `reformat`, `fill`, `demo`)
- [scripts/palette.py](scripts/palette.py) — Metadata -> `tokens.json` generator
- [scripts/cover.py](scripts/cover.py) — `tokens.json` -> HTML cover generator (13 cover patterns)
- [scripts/render_cover.js](scripts/render_cover.js) — Playwright/Chromium cover HTML -> `cover.pdf`
- [scripts/render_body.py](scripts/render_body.py) — ReportLab + matplotlib body PDF renderer
- [scripts/merge.py](scripts/merge.py) — Cover + body merger with basic QA report
- [scripts/reformat_parse.py](scripts/reformat_parse.py) — `.md`/`.txt`/`.pdf`/`.json` -> `content.json` parser

### Scripts (Form Filling & Visual QA)
- [scripts/check_fillable_fields.py](scripts/check_fillable_fields.py) — Detect fillable AcroForm fields
- [scripts/fill_inspect.py](scripts/fill_inspect.py) — JSON summary of fillable fields and allowed options
- [scripts/fill_write.py](scripts/fill_write.py) — Write field values into fillable PDFs
- [scripts/extract_form_field_info.py](scripts/extract_form_field_info.py) — Detailed AcroForm bounding-box and option extractor
- [scripts/fill_fillable_fields.py](scripts/fill_fillable_fields.py) — Validated batch AcroForm filler
- [scripts/extract_form_structure.py](scripts/extract_form_structure.py) — Extract labels, lines, rows, and checkboxes from flat PDFs
- [scripts/check_bounding_boxes.py](scripts/check_bounding_boxes.py) — Validate non-overlapping form bounding boxes & font fit
- [scripts/create_validation_image.py](scripts/create_validation_image.py) — Overlay red/blue field bounding boxes onto PNG for visual verification
- [scripts/fill_pdf_form_with_annotations.py](scripts/fill_pdf_form_with_annotations.py) — Write `FreeText` annotations onto non-fillable PDFs
- [scripts/convert_pdf_to_images.py](scripts/convert_pdf_to_images.py) — Render PDF pages to PNGs via `pdf2image`

### Assets & Licenses
- [assets/pdf.png](assets/pdf.png) — Skill icon asset
- [LICENSE.anthropic.txt](LICENSE.anthropic.txt), [LICENSE.openai.txt](LICENSE.openai.txt), [LICENSE.minimax.txt](LICENSE.minimax.txt)

---

## Verification Checklist

- [ ] Correct mode chosen (**Create**, **Reformat**, **Fill**, **Transform**, or **Extract**).
- [ ] For **Create**/**Reformat**: [references/design.md](references/design.md) consulted, semantic accent selected, single-accent restraint maintained.
- [ ] For **Fill**: `check_fillable_fields.py` run first; field IDs/options or bounding boxes validated before writing.
- [ ] No Unicode subscripts/superscripts in ReportLab (`<sub>`/`<super>` used instead); ASCII hyphens only; no placeholder tokens left in text.
- [ ] All pages rendered via `pdftoppm -png` (or `convert_pdf_to_images.py`) and visually inspected with zero clipping, overlap, black boxes, or alignment defects.
- [ ] Temporary QA files cleaned up and final PDF saved at the user's target path.

---

## Upstream Attribution

Synthesized from:
- `anthropics/skills` (`skills/pdf`) — Apache 2.0 ([LICENSE.anthropic.txt](LICENSE.anthropic.txt))
- `openai/skills` (`skills/.curated/pdf`) — Apache 2.0 ([LICENSE.openai.txt](LICENSE.openai.txt))
- `MiniMax-AI/skills` (`skills/minimax-pdf`) — MIT ([LICENSE.minimax.txt](LICENSE.minimax.txt))
