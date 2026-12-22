---
name: pandadoc-spreadsheet-table
description: Turn an Excel or Google Sheets range, a CSV, or a screenshot of a spreadsheet into a native, editable PandaDoc table that keeps the sheet's look (merged headers, fills, bold totals, number formats, borders, column widths) and its calculations. Formulas are stored in the document's metadata, so the agent can later change an input ("CRM hours are now 56") and recompute every dependent cell, updating only the cells that changed. Uses the PandaDoc MCP content tools (content_get, content_update, documents_update, documents_page_preview). Use when someone asks to put a spreadsheet, budget, rate card, price list, quote breakdown or any pasted table picture into a PandaDoc document as a real table, replace a table screenshot with an editable table, or update numbers in such a table and keep the totals right.
compatibility: Needs the PandaDoc MCP server (official connector, https://github.com/PandaDoc/mcp-server-guide) and Python 3 with openpyxl (pip install openpyxl).
metadata:
  visibility: public
  status: experimental
  version: "0.1.1"
---

# Spreadsheet → native PandaDoc table, formulas kept

People paste spreadsheets into proposals as screenshots because rebuilding a styled table by hand is
slow. A picture cannot be edited, and its totals go stale the moment a number changes. This skill
rebuilds the sheet as one native table and keeps the maths:

- values come from the workbook's own formulas (own evaluator: `+ - * / ^ %`, SUM, MIN, MAX, AVERAGE,
  ROUND, ROUNDUP, ROUNDDOWN, IF, ABS, COUNT);
- number formats (`$#,##0`, `0.0%`, accounting `(480)`), bold, italic, text colour, fills, alignment,
  row rules and full grids, column widths;
- merged header groups (`col_span`), full-width merged rows as section rows, vertical merges drawn as
  one box (PandaDoc does not render `row_span`);
- PandaDoc tables have no formulas, so the formulas go into the document's **metadata**
  (`sheet.<table>` and `sheet.<table>.fxN` = `E4:E6=C4*D4`, one key per fill-down run). Any later agent
  can read them and recompute.

## Prerequisites

- PandaDoc MCP connector, signed in; the document is a draft (or a template).
- Before the first edit in a conversation, load the server's `content_pandadoc_content_editing` skill
  with `skills_get`.
- Python 3 with `openpyxl`.

## Recipe: put a sheet into a document

1. **Get the sheet.**
   - `.xlsx`: use it as is (`--sheet`, `--range A1:G22` to pick a part).
   - Google Sheets: download as `.xlsx` (File → Download, or the Drive export), then as above.
   - CSV, a table in the chat, or a **screenshot**: write a spec (`scripts/spec2xlsx.py` docstring):
     every cell's text exactly as shown, merges with `span`/`rspan`, fills and bold from the picture, and
     `f` formulas wherever a number is computed (line totals, subtotals, tax, totals). Keep `v` = the
     value shown. Then `python3 scripts/spec2xlsx.py spec.json sheet.xlsx`: it checks each formula
     against the shown value; a `MISMATCH` means the source's own arithmetic disagrees or you misread —
     look again, and if the source really is wrong, keep its value and say so in the reply.
2. **Find the place.** `content_get(get_document_structure)`: the page column uuid (`root_node.uuid`)
   and the index (the heading's index + 1, or where the screenshot sits). Table names must be unique
   in the document.
3. **Build.** `python3 scripts/sheet_table.py build sheet.xlsx --name "Implementation budget"
   --container <column uuid> --index <n> --out ops.json --meta meta.json`. It prints the size, the
   formula count and any width or font decision (wide tables get a smaller font so the longest word in
   each column fits; 11+ columns stay tight on a portrait page — say so).
4. **Insert**: `content_update` with the array in `ops.json` as `operations`, unchanged.
5. **Store the formulas**: `documents_update` with `metadata` = the object in `meta.json` (merge with
   the document's existing metadata; keys and values are at most 100 characters, which the script keeps).
6. **Replace the picture, only if asked**: when the table replaces a pasted screenshot, delete the
   image block after the table is in, only when the user asked to replace it.
7. **Verify** with `documents_page_preview`: every value as in the source, totals right, no word
   broken mid-word, header shading as in the source. Fix and re-check before you report.
8. **Report**: where the table went, rows × columns, how many formulas were kept, any source
   arithmetic that did not add up, and what the table cannot show (images or icons in cells).

## Recipe: change a number and recompute

1. `content_get(get_blocks)` for the table block; save the result as `table.json`.
2. `documents_details_get`; save the `sheet.*` keys of its `metadata` as `meta.json`. Do not use
   `content_get(get_document_metadata)`: it returns block counts and variables, not these keys.
3. `python3 scripts/sheet_table.py recalc --table table.json --meta meta.json --set C10=56 --set F6=15%
   --out update.json`. Cells are named as in the sheet (the metadata's `origin` maps table rows to
   sheet rows). It refuses to overwrite a formula cell, recomputes everything that depends on the
   inputs, and writes each new value in the cell's existing format.
4. `content_update` with `update.json`: only the changed cells, their marks kept.
5. Preview and report the inputs you changed and the totals before → after.

Adding or removing a row is not supported yet: rebuild the table from the updated sheet.

## Gotchas

- Text that only looks like a number stays text: codes ("ABC123"), dates, "Under 50", "0,70",
  zero-padded ids ("0172"). Only a whole-cell number ("$1,200.50", "(480)", "8.5%") is a number.
- `create_content` refuses rows with different cell counts and a table `name` the document already has.
- Without border keys PandaDoc draws its own grey grid; the script leaves borders out only when the
  source is a full grid, and otherwise sets every side.
- PandaDoc shades the header row unless told otherwise: the script sets white where the source has no fill.
- Images, icons, checkboxes drawn as pictures, bullet lists inside cells, fonts and rounded corners are
  not carried.

## Tested on

59 table screenshots found in ~9,000 production documents (rate cards, product lists, budgets, tax
tables, schedules), each rebuilt from the picture: values exact in all 59 after fixes, 252 formulas
reproduced with no mismatches. Tables of 11+ columns are readable at 8–9 px but long codes can still
wrap; 30+ columns need a landscape page or a split.
