---
name: docx
description: "Create, read, edit, reformat, template-apply, redline, comment on, validate, and visually verify Word documents (.docx, .dotx, and legacy .doc). Use when producing or modifying reports, memos, contracts, academic papers, CJK official documents (公文/论文), or templates—whether creating from scratch via `docx` (Node) or OpenXML SDK (.NET/C#), editing existing XML with tracked changes (`<w:ins>`/`<w:del>`) and comments, applying style templates with XSD gate-checks, or extracting text with `pandoc`. Always validate schema/business rules and render pages to images for visual QA."
---

# DOCX Creation, Editing, Template Application & QA

A `.docx` (or `.dotx`) is a ZIP archive of OpenXML parts. Choose the cleanest engine for the task while enforcing strict OpenXML element ordering, XSD validation, and visual page-rendering QA.

## Overview & Mode Selection

| Task | Primary Path | Alternative / Notes |
|------|--------------|---------------------|
| **Create from scratch (standard report/memo/letter)** | **Node `docx` (`docx-js`)** | Fast JS generation; ideal when `.NET` isn't needed |
| **Create complex/academic/CJK/multi-section document** | **OpenXML SDK (`.NET` CLI or C#)** | 13 authoritative recipes (IEEE, ACM, APA, Nature, HBR, GB/T 9704) in [Samples/AestheticRecipeSamples.cs](scripts/dotnet/MiniMaxAIDocx.Core/Samples/AestheticRecipeSamples.cs) |
| **Edit, fill, redline, or comment on existing `.docx`** | **Unpack → XML Edit → Pack** | Never open existing `.docx` in `docx-js` (it only creates new files); run [scripts/merge_runs.py](scripts/merge_runs.py) first |
| **Apply template / reformat / thesis formatting** | **.NET `apply-template` or C# Base-Replace** | Enforces direct-format stripping + XSD gate-check ([references/scenario_c_apply_template.md](references/scenario_c_apply_template.md)) |
| **Read / extract content** | `pandoc -t markdown file.docx` | Or [scripts/docx_preview.sh](scripts/docx_preview.sh) / `$CLI analyze --input file.docx` |
| **Legacy `.doc` conversion** | LibreOffice headless | `python3 scripts/office/soffice.py --headless --convert-to docx file.doc` or [scripts/doc_to_docx.sh](scripts/doc_to_docx.sh) |

---

## Environment & Tooling

### Dual Runtime Setup
- **Node + Python + LibreOffice + Poppler (lightweight path):**
  - `docx` (npm — preinstalled; `npm install docx` only if `require('docx')` fails)
  - `pandoc`, `python3` (`defusedxml`, `lxml`), LibreOffice (`soffice` via [scripts/office/soffice.py](scripts/office/soffice.py)), `pdftoppm`
- **.NET 8+ OpenXML SDK path (CLI + C# scripting + XSD gate-check):**
  ```bash
  bash scripts/env_check.sh          # Check .NET 8+, pandoc, LibreOffice, Python deps
  bash scripts/setup.sh              # First-time setup (add --minimal to skip optional deps)
  ```
  CLI shorthand (`$CLI`):
  ```bash
  dotnet run --project scripts/dotnet/MiniMaxAIDocx.Cli --
  ```

---

## Step-by-Step Workflows

### Mode A: Create from Scratch

Read [references/typography_guide.md](references/typography_guide.md) and [references/design_principles.md](references/design_principles.md) before designing layout values. For CJK or Chinese official/thesis documents, read [references/cjk_typography.md](references/cjk_typography.md).

#### Path A1: Node `docx` (`docx-js`) — Fast Programmatic Creation

Write a Node script using `require('docx')`. Avoid these `docx-js` footguns:
- **Page size defaults to A4.** Set US Letter explicitly: `page: { size: { width: 12240, height: 15840 } }` (DXA; 1440 DXA = 1").
- **Landscape orientation:** pass portrait dimensions plus `orientation: PageOrientation.LANDSCAPE` (`docx-js` swaps width/height internally).
- **Tables need dual widths:** set `columnWidths` on the `Table` AND `width` on every `TableCell` in `WidthType.DXA` (`PERCENTAGE` breaks in Google Docs); column widths must sum to table width.
- **Table shading:** always use `ShadingType.CLEAR`, never `SOLID` (renders solid black).
- **Lists:** configure `numbering` with `LevelFormat.BULLET` — never insert literal `•` characters.
- **`ImageRun` requires `type:`** (`"png"`, `"jpg"`, etc.).
- **`PageBreak` must sit inside a `Paragraph`.**
- **Never use `\n` in text** — emit separate `Paragraph` elements.
- **Headings & TOC:** explicitly style every level (`title`, `heading1`, `heading2`…) in `styles.default` with its own `font`, `spacing: { before, after }`, and `keepNext: true`. TOC requires built-in `HeadingLevel.*` or explicit `outlineLevel`.
- **Horizontal rules & dot-leaders:** use a paragraph bottom border instead of a 1-row table; use `PositionalTab` (`alignment: PositionalTabAlignment.RIGHT`, `leader: PositionalTabLeader.DOT`) instead of manual spaces/dots.

#### Path A2: OpenXML SDK (`.NET` CLI or Direct C#)

Read [references/scenario_a_create.md](references/scenario_a_create.md) first:
- **Simple documents:**
  ```bash
  $CLI create --type report --output out.docx --config content.json
  ```
  Options: `--type` (`report|letter|memo|academic`), `--title`, `--author`, `--page-size` (`letter|a4|legal|a3`), `--margins` (`standard|narrow|wide`), `--header`, `--footer`, `--page-numbers`, `--toc`, `--content-json`.
- **Structural / custom documents:** write a C# script (`scripts/dotnet/task.csx`) referencing `DocumentFormat.OpenXml` (`3.2.0`) and consulting the compilable patterns in `scripts/dotnet/MiniMaxAIDocx.Core/Samples/` first (e.g., [AestheticRecipeSamples.cs](scripts/dotnet/MiniMaxAIDocx.Core/Samples/AestheticRecipeSamples.cs), [TableSamples.cs](scripts/dotnet/MiniMaxAIDocx.Core/Samples/TableSamples.cs), [HeaderFooterSamples.cs](scripts/dotnet/MiniMaxAIDocx.Core/Samples/HeaderFooterSamples.cs)).

---

### Mode B: Edit, Redline & Comment on Existing Documents

Read [references/scenario_b_edit_content.md](references/scenario_b_edit_content.md) for complex structural edits.

#### Path B1: Safe XML Unpack → Merge Runs → Edit → Pack → Validate
```bash
# 1. Extract safely with Python zipfile (avoid unzip symlink issues on untrusted docs)
python3 -c "import sys,zipfile; zipfile.ZipFile(sys.argv[1]).extractall('unpacked')" doc.docx
# 2. Coalesce fragmented <w:r> runs (spellcheck/rsid splits) so phrases are contiguous
python3 scripts/merge_runs.py unpacked/
# 3. Edit unpacked/word/document.xml in place (do NOT pretty-print or reformat XML)
# 4. Repack from inside unpacked/
(cd unpacked && rm -f ../out.docx && zip -XrDy ../out.docx .)
# 5. Strip directory entries (prevents cloud co-editing refusal) & validate against original
zip -d out.docx '*/' >/dev/null || true
python3 scripts/office/validate.py out.docx --original doc.docx
```

#### Path B2: .NET CLI Quick Edit & Diff
```bash
$CLI analyze --input in.docx
$CLI edit replace-text --input in.docx --output out.docx --find "OLD" --replace "NEW"
$CLI edit fill-placeholders --input in.docx --output out.docx --data '{"name":"Jane"}'
$CLI diff --before in.docx --after out.docx
```
Available edit subcommands: `replace-text`, `fill-placeholders`, `fill-table`, `insert-section`, `remove-section`, `update-header-footer`.

#### Tracked Changes (Redlining)
See [references/track_changes_guide.md](references/track_changes_guide.md) and [TrackChangesSamples.cs](scripts/dotnet/MiniMaxAIDocx.Core/Samples/TrackChangesSamples.cs):
- Wrap insertions in `<w:ins w:id="..." w:author="..." w:date="...">` using `<w:t>`.
- Wrap deletions in `<w:del ...>` using `<w:delText>` (never `<w:t>`).
- Deleting an entire paragraph requires `<w:del>` inside `<w:pPr><w:rPr><w:del .../></w:rPr></w:pPr>` (must precede other `<w:rPr>` children) **and** `<w:del>` around every run.
- Validate redlines so zero untracked edits slip through:
  ```bash
  python3 scripts/office/validate.py out.docx --original doc.docx --author "Reviewer"
  ```
- Accept all tracked changes into a clean copy:
  ```bash
  python3 scripts/accept_changes.py in.docx out.docx
  ```
  *(Note: neither LibreOffice `accept_changes.py` nor `pandoc --track-changes=accept` always merges a deleted paragraph followed by an empty spacer paragraph; verify deleted paragraphs directly in XML.)*

#### Comments (4-File / 6-Part Cross-Linked System)
See [references/comments_guide.md](references/comments_guide.md). Use [scripts/comment.py](scripts/comment.py) instead of authoring comment XML parts manually:
```bash
# Against unpacked/ (preferred when placing range markers in document.xml in the same pass)
python3 scripts/comment.py unpacked/ "Cap is too low"
python3 scripts/comment.py unpacked/ "Agreed" --parent 0

# Direct .docx mode
python3 scripts/comment.py contract.docx "Cap is too low" -o annotated.docx
```
Then place the printed `<w:commentRangeStart>`, `<w:commentRangeEnd>`, and `<w:commentReference>` markers in `word/document.xml` so the comment anchors visibly.

---

### Mode C: Apply Template / Reformat (Overlay & Base-Replace)

Read [references/scenario_c_apply_template.md](references/scenario_c_apply_template.md) first (and [references/cjk_university_template_guide.md](references/cjk_university_template_guide.md) for Chinese university theses).

1. Preview and analyze both source and template:
   ```bash
   bash scripts/docx_preview.sh source.docx
   $CLI analyze --input template.docx
   ```
2. Choose strategy:
   - **C-1 Overlay** (template has styles only): `$CLI apply-template --input source.docx --template template.docx --output out.docx`
   - **C-2 Base-Replace** (template has cover/TOC/multi-section headers & footers): copy the template as the output base and replace body content via C#, preserving template `header*.xml`/`footer*.xml` byte-for-byte and keeping `titlePg` per section.
3. **Mandatory hard gate-check before delivery:**
   ```bash
   $CLI merge-runs --input out.docx
   $CLI validate --input out.docx --xsd assets/xsd/wml-subset.xsd
   $CLI validate --input out.docx --gate-check assets/xsd/business-rules.xsd
   $CLI diff --before source.docx --after out.docx
   ```
   If XSD element ordering fails, run `$CLI fix-order --input out.docx` and re-validate.

---

## Design, OpenXML & Formatting Rules

1. **Strict OpenXML Element Ordering** ([references/openxml_element_order.md](references/openxml_element_order.md)):
   - `w:p`: `w:pPr` -> runs
   - `w:r`: `w:rPr` -> `w:t` / `w:br` / `w:tab`
   - `w:tbl`: `w:tblPr` -> `w:tblGrid` -> `w:tr`
   - `w:tr`: `w:trPr` -> `w:tc`
   - `w:tc`: `w:tcPr` -> `w:p` (at least one `<w:p/>`)
   - `w:body`: block elements -> `w:sectPr` (**MUST be last child**)
2. **Units** ([references/openxml_units.md](references/openxml_units.md)): `w:sz` is half-points (`12pt` -> `sz="24"`); margins/spacing are DXA (`1"` = `1440`, `1cm` ≈ `567`); images use EMU (`1"` = `914400`).
3. **Heading OutlineLevel:** Every heading style (`Heading1`, `ThesisH1`, numeric `1`/`2`/`3` template styles) MUST include `OutlineLevel` (`0`, `1`, `2`…) in `StyleParagraphProperties` so Word's TOC and navigation pane recognize it.
4. **Prevent Direct Format Contamination:** When transferring content into a template, strip inline `rPr` (font/color) and `pPr` (borders/shading/spacing) inside body and table cells so template styles control appearance.
5. **No Blank Spacer Paragraphs:** Never insert empty `<w:p/>` elements for vertical padding or section breaks; use `w:spacing` (`before`/`after`) and `w:sectPr` inside `w:pPr`.
6. **Multi-Template & Dual-Column Rules:** Place `oddPage` section breaks before every chapter heading; dual-column chapters require three breaks (`oddPage` before heading -> `continuous` + `cols=2` on heading -> `continuous` + `cols=1` on last body paragraph).
7. **Visual Restraint:** Consult [references/design_good_bad_examples.md](references/design_good_bad_examples.md) and [references/troubleshooting.md](references/troubleshooting.md) when layout looks cramped, misaligned, or inconsistent.

---

## Mandatory Validation & Visual Page-Rendering QA Loop

Never deliver a `.docx` without structural validation **and** visual image inspection:

```bash
# 1. Strip ZIP folder entries (prevents cloud Word co-editing refusal)
zip -d output.docx '*/' >/dev/null || true

# 2. Structural / XSD validation
python3 scripts/office/validate.py output.docx [--original src.docx] [--author "Name"]
# Or via .NET gate-check:
# $CLI validate --input output.docx --xsd assets/xsd/wml-subset.xsd
# $CLI validate --input output.docx --business

# 3. Render every page to JPEG/PNG and visually inspect
mkdir -p tmp/docx_qa
python3 scripts/office/soffice.py --headless --convert-to pdf output.docx --outdir tmp/docx_qa
pdftoppm -jpeg -r 120 tmp/docx_qa/output.pdf tmp/docx_qa/page
ls -1 tmp/docx_qa/page-*.jpg
```

Inspect every rendered page image for:
- Clipped tables, broken column widths, or overflowing headers/footers
- Orphaned headings at page bottoms (missing `keepNext`)
- Broken TOC / page numbers, stray empty bullets, or unstyled direct-format text
- Missing images or distorted aspect ratios

Fix defects in the generator/C#/XML, re-pack, re-validate, and re-render until every page is clean. Delete `tmp/docx_qa/` when done.

---

## Bundled Scripts, References & Assets

### References
- Scenarios: [references/scenario_a_create.md](references/scenario_a_create.md), [references/scenario_b_edit_content.md](references/scenario_b_edit_content.md), [references/scenario_c_apply_template.md](references/scenario_c_apply_template.md)
- Design & Typography: [references/design_principles.md](references/design_principles.md), [references/design_good_bad_examples.md](references/design_good_bad_examples.md), [references/typography_guide.md](references/typography_guide.md), [references/cjk_typography.md](references/cjk_typography.md), [references/cjk_university_template_guide.md](references/cjk_university_template_guide.md)
- OpenXML Specs & Encyclopedia: [references/openxml_element_order.md](references/openxml_element_order.md), [references/openxml_namespaces.md](references/openxml_namespaces.md), [references/openxml_units.md](references/openxml_units.md), [references/openxml_encyclopedia_part1.md](references/openxml_encyclopedia_part1.md), [references/openxml_encyclopedia_part2.md](references/openxml_encyclopedia_part2.md), [references/openxml_encyclopedia_part3.md](references/openxml_encyclopedia_part3.md)
- Specialized Guides: [references/comments_guide.md](references/comments_guide.md), [references/track_changes_guide.md](references/track_changes_guide.md), [references/xsd_validation_guide.md](references/xsd_validation_guide.md), [references/troubleshooting.md](references/troubleshooting.md)

### Scripts
- Python OOXML utilities: [scripts/merge_runs.py](scripts/merge_runs.py), [scripts/comment.py](scripts/comment.py), [scripts/accept_changes.py](scripts/accept_changes.py), [scripts/office/validate.py](scripts/office/validate.py), [scripts/office/soffice.py](scripts/office/soffice.py)
- Shell setup & preview: [scripts/env_check.sh](scripts/env_check.sh), [scripts/setup.sh](scripts/setup.sh), [scripts/setup.ps1](scripts/setup.ps1), [scripts/doc_to_docx.sh](scripts/doc_to_docx.sh), [scripts/docx_preview.sh](scripts/docx_preview.sh)
- .NET OpenXML SDK CLI & Samples: [scripts/dotnet/MiniMaxAIDocx.slnx](scripts/dotnet/MiniMaxAIDocx.slnx), [scripts/dotnet/MiniMaxAIDocx.Cli/Program.cs](scripts/dotnet/MiniMaxAIDocx.Cli/Program.cs), plus `scripts/dotnet/MiniMaxAIDocx.Core/Samples/*.cs` (13 topic files + AestheticRecipeSamples)

### Assets & Licenses
- Style presets: [assets/styles/default_styles.xml](assets/styles/default_styles.xml), [assets/styles/corporate_styles.xml](assets/styles/corporate_styles.xml), [assets/styles/academic_styles.xml](assets/styles/academic_styles.xml)
- XSD schemas: [assets/xsd/wml-subset.xsd](assets/xsd/wml-subset.xsd), [assets/xsd/business-rules.xsd](assets/xsd/business-rules.xsd), [assets/xsd/aesthetic-rules.xsd](assets/xsd/aesthetic-rules.xsd), [assets/xsd/common-types.xsd](assets/xsd/common-types.xsd)
- Licenses: [LICENSE.anthropic.txt](LICENSE.anthropic.txt), [LICENSE.minimax.txt](LICENSE.minimax.txt)

---

## Verification Checklist

- [ ] Correct pipeline used (**Node `docx-js`** or **`.NET`/C#** for Create; **XML unpack/edit/pack** or **`.NET` CLI** for Edit/Template; never `docx-js` on an existing `.docx`).
- [ ] ZIP directory entries stripped (`zip -d output.docx '*/'`).
- [ ] XSD validation passed (`scripts/office/validate.py` and/or `$CLI validate --gate-check assets/xsd/business-rules.xsd`).
- [ ] For redlining: `--author` validation run to ensure zero untracked text changes.
- [ ] All pages converted via LibreOffice -> PDF -> `pdftoppm` and visually inspected for overflow, broken tables, orphan headings, and formatting fidelity.

---

## Upstream Attribution

Synthesized from:
- `anthropics/skills` (`skills/docx`) — Apache 2.0 ([LICENSE.anthropic.txt](LICENSE.anthropic.txt))
- `MiniMax-AI/skills` (`skills/minimax-docx`) — MIT ([LICENSE.minimax.txt](LICENSE.minimax.txt))
