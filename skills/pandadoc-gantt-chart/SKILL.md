---
name: pandadoc-gantt-chart
description: Add a Gantt chart (project timeline with a filled bar per phase or task) into an existing PandaDoc document or template, or update one, as a native editable table that takes the document's own fonts, colours and table style. Uses the PandaDoc MCP content tools (content_get, content_update create_content, documents_page_preview). Use when someone asks to add, insert or draw a Gantt chart, project timeline, roadmap, schedule or phase plan in a PandaDoc proposal, SOW or plan, to turn a list of phases with dates into a timeline, or to move, add or recolour phases in such a chart.
compatibility: Needs the PandaDoc MCP server (official connector, https://github.com/PandaDoc/mcp-server-guide). Python 3 is optional (scripts/build_gantt.py builds the payload).
metadata:
  visibility: public
  status: experimental
  version: "0.2.0"
---

# Gantt chart in a PandaDoc document

The chart is one native table in the document's flow, so it moves with the text around it and stays
editable in the PandaDoc editor:

- a header row in the document's header colour, with month names merged over their weeks;
- a row of week start days;
- one row per task: name, dates, and a filled bar over the weeks it runs.

A bar is a run of non-breaking spaces with a background colour, inside a merged cell that spans the
task's weeks. It is square-ended, as tall as the row's text, and the same on every row. No images.

## Prerequisites

- PandaDoc MCP connector, signed in. The document must be a draft (or a template).
- Before the first edit in a conversation, load the server's `content_pandadoc_content_editing` skill
  with `skills_get`, as the `content_update` tool asks.

## Recipe

1. **Find the document.** Resolve the name with `documents_list` (query) or `documents_search`.
2. **Read it.** `content_get(get_document)`. Note:
   - the page column uuid (`root_node.uuid`) and the **index of the block the chart follows**: the
     paragraph or list under the heading the user named ("under Timeline"), else the end of the section
     about the schedule. `target_index` is that block's index **+ 1**;
   - the style (step 3) and any tasks or dates the document already has (a scope table, a list).
   If the document already has a Gantt chart (a table whose cells hold runs of spaces with a background
   colour), this is an update: go to "Updating a chart".
3. **Take the style from the document, never invent it.**

   | Spec field | Where it comes from |
   | --- | --- |
   | `header_bg` | `shown_background_color` of an existing table's header cells; else the heading colour |
   | `header_text` | the colour on that header's text segments; if they carry none, `#FFFFFF` on a dark fill, the body text colour on a light one |
   | `divider_color` | `border_bottom_color` of an existing table's body cells; `null` when its rows have no dividers or there is no table |
   | `bar_colors` | the heading colour first, then other accent colours used on text, in order of appearance |
   | `text_color`, `muted_color` | the body paragraph colour (both, unless the document has a lighter secondary text colour) |
   | `font_size` | body cell size of an existing table; else the body paragraph size |
   | `font_family` | only if the document's segments carry one; otherwise leave it out (the theme font applies) |

   Set no borders except the bottom divider: a new table otherwise draws a full grid.
4. **Get the tasks.** Each task needs a name and a start and end: dates (`start`, `end`, ISO) or week
   numbers (`start_week`, `end_week`, 1-based). Use what the user gave, else what the document says.
   Ask one question only when neither has dates. The timeline `start` is the Monday on or before the
   earliest task; `weeks` reaches the week of the last end date (max 26; for longer plans ask whether
   to group by fortnight or month, which this recipe does not do yet).
5. **Measure the page.** Call `documents_page_preview`. Its picture is drawn at a larger scale than
   `page_width`, so work in fractions: find the left and right edges of a full-width table or a
   paragraph that runs to both margins, divide each by the picture's width and multiply by
   `page_width`. `content_width` = right − left, rounded down. With nothing full-width on the page,
   assume the right margin equals the left one. If the body font is a serif (Times, Georgia) set
   `space_em` 0.25; for Arial, Helvetica or anything else 0.28.
6. **Build the table.** With Python: write the spec (see `assets/example-spec.json`) and run
   `python3 scripts/build_gantt.py spec.json > ops.json`. It writes the `operations` array for
   `content_update`, and prints the column widths and each bar's weeks and space count to stderr.
   Column widths for names and dates are worked out from the longest texts; override with
   `layout.label_pct` only if the preview shows wrapping. Without Python, build the same table by hand
   (see Table shape).
7. **Insert it**: `content_update` with that array as `operations`, unchanged. It is 15–25 KB because
   every cell carries its border style; pass it whole.
8. **Verify** with `documents_page_preview` (see Verify). Fix and re-check before you report.
9. **Report** in the user's words: where the chart went, the tasks and weeks, and the colours taken
   from the document. If text in the document now disagrees with the chart (a sentence giving another
   start date or length), say so and offer to update it; do not change it unasked. Never send the
   document.

## Updating a chart

1. Read the chart: task names (first cell), dates (second cell), bar colours (`background_color` of
   the bar segments), and the first week's date (month header + day row). Rebuild the spec from them
   with the same `start` and style, then apply the user's changes. Extend `weeks` if a task now runs
   past the last week.
2. Only a recolour or a renamed task is an in-place edit: `content_update(update_content)` with a
   `table_cell` update of that cell (same spaces, new `background_color`; or the new name).
3. Anything that moves or resizes a bar, or adds or removes a task: `delete_content` the chart's table
   block **first**, then `create_content` the new table with `target_index` = the **old table's index**
   (after the delete, that is the spot it occupied). Merged cells make in-place moves error-prone.

## Table shape (to build by hand)

Columns: `Phase` | `Dates` (optional) | one column per week. Widths in percent: label and dates take
about 30 together (more if names are long), the rest split evenly over the weeks.

- **Every row has exactly one cell per column**, also where cells are merged: the merge anchor carries
  `col_span: n` and the `n-1` cells it covers follow it as `{"content": {"paragraphs": []}, "col_span": 0}`.
  A row with fewer cells is refused ("cell count does not match header").
- Header row: label and dates cells, then per month one cell with `col_span` = its number of weeks.
  Each anchor cell has `style`: `{"background_color": header_bg, "border_left_style": "none",
  "border_top_style": "none", "border_right_style": "none", "border_bottom_style": "none"}`.
- Week row: empty label cells, then the day of month each week starts, centred, size `font_size - 2`.
- Task row: name, dates (both at `font_size`), empty cells before the bar, the bar cell with
  `col_span` = weeks of the task, covered cells, empty cells after.
- Every visible body cell has `style` with the three side borders `none` and either
  `"border_bottom_style": "solid", "border_bottom_width": 1, "border_bottom_color": divider_color` or
  `"border_bottom_style": "none"`.
- Bar cell content: one centred paragraph with one segment:
  `{"kind": "text", "text": " " * N, "background_color": colour, "font_size": font_size}`.
- **N**, the number of non-breaking spaces:
  `week_px = content_width * week_pct / 100`, then
  `N = floor((weeks_of_task * week_px - 16) * 0.97 / (space_em * font_size))`.
  Fewer spaces only shorten the bar; too many wrap it onto a second line.

## Gotchas

- `create_content` refuses a table whose rows have different cell counts, even when spans add up.
- New tables draw a full grid unless every visible cell sets its side borders to `none`.
- Keep the task name, dates and bar at one font size; mixed sizes put them on different baselines.
- The bar's length depends on the theme font's space width and the page's content width; a bar that
  wraps shows as a bar plus a stub on a second line. Rebuild with a smaller `content_width`.
- Bars stop a few pixels inside their weeks (cell padding); a one-week bar is visibly short of the
  column. That is expected.
- Week resolution only: a task starting mid-week fills its whole first and last week.
- The tools cannot read the theme font name; judge serif or sans from the preview.
- `font_family` on new text must be a family the document already uses, or the call is refused.
- The editor may show a faint seam between merged header cells; it does not change the bars.

## Verify

Look at the preview of the page:

- every bar sits on one line, inside its row, under the week labels of its task;
- the header matches the document's other table header (or heading colour), with no extra grid lines;
- task names and dates do not wrap (if they do, rebuild with a larger `layout.label_pct`);
- the chart sits where the user asked, and the content around it is unchanged.
