---
name: xlsx
description: "Create, read, analyze, edit, fix, format, recalculate, and validate Excel spreadsheets and tabular data files (.xlsx, .xlsm, .xltx, .csv, .tsv). Use when building financial models or multi-sheet workbooks with dynamic formulas and charts, cleaning/restructuring messy tabular data, reading formulas and cached values, editing existing workbooks without losing pivots/macros/formatting via XML unpack/edit/pack, repairing broken formula cells, or running LibreOffice formula recalculation and visual QA."
---

# XLSX Creation, Editing, Formula Verification & Analysis

Choose the right approach so formulas calculate cleanly, formatting and workbook features survive intact, and zero formula errors ship.

## Overview & Mode Selection

| Task | Recommended Path | Guide |
|------|------------------|-------|
| **Read / Analyze** existing data or formulas | [scripts/xlsx_reader.py](scripts/xlsx_reader.py) + `pandas` / dual `openpyxl` load (`markitdown` for quick peek) | [references/read-analyze.md](references/read-analyze.md) |
| **Create from scratch** (charts, tables, financial models) | `openpyxl` (rapid rich charts/models) **or** XML template ([templates/minimal_xlsx/](templates/minimal_xlsx/xl/workbook.xml)) + [scripts/xlsx_pack.py](scripts/xlsx_pack.py) | [references/create.md](references/create.md) & [references/format.md](references/format.md) |
| **Edit existing `.xlsx`/`.xlsm`** (preserve pivots, VBA, slicers, styles) | **XML unpack → edit/scripts → pack** (never `openpyxl` round-trip on complex uploads) | [references/edit.md](references/edit.md) |
| **Fix broken formulas** (`#REF!`, `#NAME?`, `#VALUE!`, `#DIV/0!`) | XML unpack → fix `<f>` nodes (delete stale `<v>`) → pack → recalculate | [references/fix.md](references/fix.md) |
| **Bulk tabular cleanup / CSV / TSV conversion** | `pandas` (`read_csv`, `read_excel`, `to_excel`) | — |
| **Validate & Recalculate** | [scripts/formula_check.py](scripts/formula_check.py) (static) + [scripts/recalc.py](scripts/recalc.py) (LibreOffice dynamic) | [references/validate.md](references/validate.md) |

---

## Environment & Tooling

- **Python packages** (`openpyxl`, `pandas`, `markitdown`, `defusedxml`, `lxml` — import directly; `pip install` only if missing).
- **LibreOffice (`soffice`) + Poppler (`pdftoppm`)**: sandbox-safe LibreOffice wrapper in [scripts/office/soffice.py](scripts/office/soffice.py), used by [scripts/recalc.py](scripts/recalc.py) and [scripts/libreoffice_recalc.py](scripts/libreoffice_recalc.py) to compute cached formula values and render visual page previews.

---

## Step-by-Step Workflows

### Mode A: Read & Analyze

Read [references/read-analyze.md](references/read-analyze.md) for deep inspection patterns.

1. **Discover structure first** without altering the source file:
   ```bash
   python3 scripts/xlsx_reader.py input.xlsx
   # Quick text overview (no cell coordinates; don't plan edits from it):
   markitdown input.xlsx
   ```
2. **Read both formulas and cached values with `openpyxl` (requires two loads):**
   - `load_workbook(path, data_only=False)` (default) returns formula strings without values.
   - `load_workbook(path, data_only=True)` returns cached values without formulas. **Never save a workbook opened with `data_only=True`** — it permanently overwrites every formula with a literal.
3. **Numerical precision & aggregation rules:**
   - Compute sums, means, and counts directly from `pandas` DataFrame columns (`df['Revenue'].sum()`), never re-deriving values beforehand.
   - When the user specifies decimal precision (e.g., 2 decimal places), format every reported numeric value consistently (`f"{v:.2f}"`).

---

### Mode B: Create from Scratch

Read [references/create.md](references/create.md) and [references/format.md](references/format.md) before writing complex models.

#### Option B1: `openpyxl` (Best for Rich Charts & Rapid Modeling)
Guard against these `openpyxl` pitfalls:
- **Merged cells:** write `.value` only to the top-left anchor cell; other cells are read-only `MergedCell`s.
- **Cross-sheet quotes:** quote any sheet name containing spaces (`='Assumptions Inputs'!$B$5`), otherwise Excel/LibreOffice evaluates `#VALUE!`.
- **Number formats:** every formula cell needs an explicit `number_format` (currency, `%`, date) — nothing is inferred (`45337` instead of a date, `0.3` instead of `30.0%`).
- **Chart formatting rules:** on every new chart set:
  - `chart.roundedCorners = False`
  - `.overlay = False` on `chart.legend`, `chart.title`, `chart.x_axis.title`, `chart.y_axis.title`
  - For charts with axes (not pie/doughnut): `chart.x_axis.delete = False` and `chart.y_axis.delete = False`
  - With a `DateAxis`: `chart.y_axis.crossAx = 500` (prevents Excel file-repair prompts)
- **Avoid malformed outputs:** never write unclosed quotes in a number format (`'0.00 "USD'`), defined names starting with `=`, or duplicate/empty Excel table headers.

#### Option B2: Direct XML Template Build (Zero-Bloat OOXML)
Copy [templates/minimal_xlsx/](templates/minimal_xlsx/xl/workbook.xml) into a working directory, build `xl/sharedStrings.xml` via [scripts/shared_strings_builder.py](scripts/shared_strings_builder.py), author worksheet `<c>` elements (`<f>SUM(B2:B9)</f>`) and `xl/styles.xml` per [references/ooxml-cheatsheet.md](references/ooxml-cheatsheet.md), pack with [scripts/xlsx_pack.py](scripts/xlsx_pack.py), and recalculate.

---

### Mode C: Edit & Fix Existing Workbooks

Read [references/edit.md](references/edit.md) (and [references/fix.md](references/fix.md) for formula repair).

**CRITICAL EDIT INTEGRITY RULES:**
1. **Never create a new `Workbook()` for edit tasks**, and **do not `openpyxl` round-trip existing complex files** (it silently strips text boxes, shapes `<xdr:sp >` in `xl/drawings/`, slicers in `xl/slicers/`, pivot tables, sparklines, and macros unless `keep_vba=True` — and even then drawings/slicers are lost).
2. Always preserve all existing sheets, names, and untouched cells.
3. If using `openpyxl` on a plain sheet with `rich_text=True` partial bold/italic runs, handle `CellRichText` objects rather than expecting plain `str`.
4. **Match existing workbook conventions first** — existing colors, fills, and input styling override default guidelines. Find designated input cells and edit only those; leave existing formulas untouched.

#### XML Unpack → Edit / Script → Pack Workflow
```bash
# 1. Unpack
python3 scripts/xlsx_unpack.py input.xlsx /tmp/xlsx_work/

# 2a. Add a calculated column (copies styles/numfmt; --border-row styles ALL cells in total row)
python3 scripts/xlsx_add_column.py /tmp/xlsx_work/ --col G \
  --sheet "Sheet1" --header "% of Total" \
  --formula '=F{row}/$F$10' --formula-rows 2:9 \
  --total-row 10 --total-formula '=SUM(G2:G9)' --numfmt '0.0%' \
  --border-row 10 --border-style medium

# 2b. Insert a row (always locate target row by searching label text in XML first!)
python3 scripts/xlsx_insert_row.py /tmp/xlsx_work/ --at 5 \
  --sheet "Budget FY2025" --text A=Utilities \
  --values B=3000 C=3000 D=3500 E=3500 \
  --formula 'F=SUM(B{row}:E{row})' --copy-style-from 4
# (xlsx_insert_row.py calls xlsx_shift_rows.py internally; never call shift separately on top)

# 2c. Manual XML edits: edit xl/worksheets/sheetN.xml directly; delete stale <v> inside changed <f> cells!

# 3. Repack & verify original sheets/data survive
python3 scripts/xlsx_pack.py /tmp/xlsx_work/ output.xlsx
python3 scripts/xlsx_reader.py output.xlsx
```

- **Row lookup rule:** Always search the unpacked worksheet XML / `sharedStrings.xml` for the label text to get the exact row index before running `xlsx_insert_row.py`.
- **Row-wide borders:** When adding a total-row border manually, append a `<border>` and cloned `<xf>` entries in `xl/styles.xml` (never modify existing `cellXfs` in place — see [scripts/style_audit.py](scripts/style_audit.py)) and apply the new style index `s` to **every cell across the entire row**, not just new columns.

---

### Mode D: Formula Survival, Recalculation & Validation

Read [references/validate.md](references/validate.md). `openpyxl` and direct XML edits write formulas **without cached `<v>` values** — anything opening with `data_only=True` or `pandas` reads `None` until recalculated.

#### 1. Write Formulas That Survive Verification
- **Prefer Excel-2007-era functions** (`SUMIFS`, `INDEX`, `MATCH`, `IFERROR`, `SUMPRODUCT`, `VLOOKUP`) — no prefix needed.
- **Post-2007 functions supported only with `_xlfn.` prefix:** `_xlfn.TEXTJOIN`, `_xlfn.CONCAT`, `_xlfn.IFS`, `_xlfn.SWITCH`, `_xlfn.MAXIFS`, `_xlfn.MINIFS`. Writing them bare triggers `#NAME?`.
- **Avoid dynamic array / spill functions:** never use `XLOOKUP`, `XMATCH`, `SORT`, `FILTER`, `UNIQUE`, or `SEQUENCE` (LibreOffice fails or fills only the top-left cell because no spill metadata exists). Use `INDEX`/`MATCH` for lookups and sort/filter/deduplicate in Python before writing cells.
- **Check argument counts:** LibreOffice flags unbalanced brackets, whereas missing required arguments (e.g., `=ROUND(A1)`) may slip past and trigger Excel repair prompts.
- **Test 2–3 formulas first** on real rows before scaling across a grid: green recalc proves syntax evaluates, not that row/column ranges are right.

#### 2. Run Static & Dynamic Validation
```bash
# Tier 1: Static formula, cross-sheet, and named-range audit (exit 0 = clean)
python3 scripts/formula_check.py output.xlsx --report
python3 scripts/formula_check.py output.xlsx --json

# Tier 2: LibreOffice dynamic recalculation (computes cached values on a copy and writes them back)
python3 scripts/recalc.py output.xlsx 30
# Alternative recalc wrapper:
# python3 scripts/libreoffice_recalc.py output.xlsx
```
Inspect the JSON returned by `recalc.py`:
- **Never trust exit code 0 alone:** `errors_found` exits `0` (`error` key instead of `status` exits non-zero when LibreOffice fails to run). Check `status == "success"` and `total_errors == 0` (trust `total_errors`, since `error_summary` caps at 100 locations per error type).
- **`not_computed` entries:** functions LibreOffice lacks (`_xlfn.XLOOKUP`, `_xlfn.LET`) or external workbook links (`='[1]Book'!$B$2`) stay listed in `not_computed`; after saving with `openpyxl`, they hold no value until opened in Excel. Any downstream formula referencing them also shows `#NAME?` — report those explicitly to the user. If an error predates your edits, prove it by inspecting the original file with `data_only=True`.

---

## Financial Modeling & Formatting Standards

Apply these standards whenever creating a model (unless an existing file's conventions override them):

- **Formula-first:** Every total, subtotal, ratio, growth rate, or cross-tab summary MUST be an Excel formula (`=SUM(B2:B9)`), never a Python-computed constant.
- **Font & Color Coding:**
  - Consistent professional font throughout (Arial or Times New Roman).
  - **Blue (`0000FF`)** text: hardcoded inputs, scenario levers, assumptions
  - **Black (`000000`)** text: same-sheet formulas & computed results
  - **Green (`008000` / `00B050`)** text: links to another sheet in the same workbook
  - **Red (`FF0000`)** text: links to external workbooks
  - **Yellow (`FFFF00`)** fill: key assumptions or cells intended for user input
- **Number Formats:**
  - Currency: `$#,##0;($#,##0);-` (specify units such as `($mm)` in headers; negatives in parentheses; zeros as `-`)
  - Percentages: `0.0%` — **store values as fractions** (`0.15` -> `15.0%`, never `15`)
  - Multiples: `0.0x`; Years: text strings (`"2024"`, never `2,024`)
- **Structure & Documentation:**
  - Put every assumption in its own labeled cell and reference it (`=B5*(1+$B$6)`, never `=B5*1.05`); guard denominators against `#DIV/0!`.
  - Keep formulas uniform across every projection column.
  - Document assumptions and cite real sources (`Source: ...`) in adjacent note cells or cell comments.
  - For user-fillable templates you create, include a brief input legend and one realistic example row (never add example rows when editing an existing user file).

---

## Visual Layout Check (When Print/Charts/Formatting Matter)

For deliverables with charts, print areas, or executive tables, render the workbook to PDF and PNGs to catch truncated `###` columns, overlapping chart titles/legends, or awkward page splits:

```bash
mkdir -p tmp/xlsx_qa
python3 scripts/office/soffice.py --headless --convert-to pdf output.xlsx --outdir tmp/xlsx_qa
pdftoppm -png -r 150 tmp/xlsx_qa/output.pdf tmp/xlsx_qa/page
ls -1 tmp/xlsx_qa/page*.png
```

Widen clipped columns (`###`), fix overlapping chart elements, re-recalculate, and re-render before delivering. Clean up `tmp/xlsx_qa/`.

---

## Bundled Scripts, References & Templates

### References
- [references/read-analyze.md](references/read-analyze.md) — Safe discovery, `pandas` analysis, precision rules
- [references/create.md](references/create.md) — Step-by-step XML workbook creation, shared formulas, scenario walkthroughs
- [references/edit.md](references/edit.md) — Minimal-invasive XML editing, cascade checks, template input zones
- [references/fix.md](references/fix.md) — Error-to-fix mapping for broken formula repair
- [references/format.md](references/format.md) — Financial color standards, number format matrix, surgical `styles.xml` edits
- [references/ooxml-cheatsheet.md](references/ooxml-cheatsheet.md) — Worksheet, sharedStrings, and styles XML reference
- [references/validate.md](references/validate.md) — Tier 1 static & Tier 2 dynamic validation guide

### Scripts & Templates
- Discovery & Read: [scripts/xlsx_reader.py](scripts/xlsx_reader.py)
- XML Unpack / Pack / Transform: [scripts/xlsx_unpack.py](scripts/xlsx_unpack.py), [scripts/xlsx_pack.py](scripts/xlsx_pack.py), [scripts/xlsx_add_column.py](scripts/xlsx_add_column.py), [scripts/xlsx_insert_row.py](scripts/xlsx_insert_row.py), [scripts/xlsx_shift_rows.py](scripts/xlsx_shift_rows.py), [scripts/shared_strings_builder.py](scripts/shared_strings_builder.py), [scripts/style_audit.py](scripts/style_audit.py)
- Formula Check & LibreOffice Recalc: [scripts/formula_check.py](scripts/formula_check.py), [scripts/recalc.py](scripts/recalc.py), [scripts/libreoffice_recalc.py](scripts/libreoffice_recalc.py), [scripts/office/soffice.py](scripts/office/soffice.py), [scripts/office/validate.py](scripts/office/validate.py)
- Minimal XML Starter: [templates/minimal_xlsx/workbook.xml](templates/minimal_xlsx/xl/workbook.xml) (root folder: `templates/minimal_xlsx/`)
- Licenses: [LICENSE.anthropic.txt](LICENSE.anthropic.txt), [LICENSE.minimax.txt](LICENSE.minimax.txt)

---

## Verification Checklist

- [ ] All calculated cells use dynamic Excel formulas (zero hardcoded totals/derivations) and Excel-2007 / `_xlfn.`-safe functions.
- [ ] On edit tasks: original sheets, untouched cells, macros (`keep_vba=True` or XML edit), pivots, and drawings are preserved and verified via `xlsx_reader.py`.
- [ ] Tier 1 static check ([scripts/formula_check.py](scripts/formula_check.py)) exits `0`.
- [ ] Tier 2 dynamic recalc ([scripts/recalc.py](scripts/recalc.py)) reports `status: "success"` and `total_errors: 0` (any `not_computed` items explicitly noted).
- [ ] Financial color-coding, number formats, decimal precision, and assumption citations match spec.
- [ ] Visual page renders checked when charts or formatted reports are included (no `###` truncation or chart overlap).

---

## Upstream Attribution

Synthesized from:
- `anthropics/skills` (`skills/xlsx`) — Apache 2.0 ([LICENSE.anthropic.txt](LICENSE.anthropic.txt))
- `MiniMax-AI/skills` (`skills/minimax-xlsx`) — MIT ([LICENSE.minimax.txt](LICENSE.minimax.txt))
