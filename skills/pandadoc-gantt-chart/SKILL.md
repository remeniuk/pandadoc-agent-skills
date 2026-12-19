---
name: pandadoc-gantt-chart
description: Add a Gantt chart (project timeline with a filled bar per phase or task) into an existing PandaDoc document or template, or update or repair one, as a native editable table that takes the document's own fonts, colours and table style. Handles plans in days, weeks or months, relative ("Week 1–2", "Days 1–30", "Day 0") or dated, chains of durations with ranges ("2–4 weeks"), and milestones. Uses the PandaDoc MCP content tools (content_get, content_update, documents_page_preview). Use when someone asks to add, insert or draw a Gantt chart, project timeline, roadmap, schedule or phase plan in a PandaDoc proposal, SOW or plan, to turn a list of phases into a timeline, to move, add or recolour phases in such a chart, or to fix a chart whose bars broke.
compatibility: Needs the PandaDoc MCP server (official connector, https://github.com/PandaDoc/mcp-server-guide). Python 3 is optional (scripts/build_gantt.py builds the payload).
metadata:
  visibility: public
  status: experimental
  version: "0.3.0"
---

# Gantt chart in a PandaDoc document

The chart is one native table in the document's flow, so it moves with the text around it and stays
editable in the PandaDoc editor:

- a header row in the document's header colour, with the scale's groups merged over their columns
  (months on a dated axis, "Weeks" / "Days" / "Months" on a relative one);
- a row of ticks (dates, or 1, 2, 3 …);
- one row per task: name, dates, and a filled bar over the time it runs; a milestone is a ◆.

A bar is a run of non-breaking spaces with a background colour inside a merged cell that spans the
task's columns. Leading non-breaking spaces without a colour place it inside the cell, so a task can start or end mid-column.
It is square-ended, as tall as the row's text, and the same on every row. No images.

## Prerequisites

- PandaDoc MCP connector, signed in. The document must be a draft (or a template).
- Before the first edit in a conversation, load the server's `content_pandadoc_content_editing` skill
  with `skills_get` (`skill_id`), as the `content_update` tool asks.

## Recipe

1. **Find the document.** Resolve the name with `documents_list` (it matches names best) or
   `documents_search`. If two names are close, pick the exact match.
2. **Read it.** `content_get(get_document)`. Note:
   - the page column uuid (`root_node.uuid`) and the **index of the block the chart follows**: the
     paragraph or list under the heading the user named, else the end of the section about the
     schedule. `target_index` is that block's index **+ 1**;
   - the style (step 3) and any plan the document already has (a list, a table, sentences).
   If the document already has a Gantt chart (a table whose cells hold runs of spaces with a background
   colour), this is an update or a repair: go to "Updating or repairing a chart".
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

4. **Write the plan as tasks, the way the source says it.** Do not convert to dates the source does
   not have: most proposals say "Week 1–2", "Month 3" or "Day 0", because the start date is not known
   yet, and the chart should say the same.

   | The source says | Task |
   | --- | --- |
   | "Mar 1–19, 2027" | `{"name": …, "start": "2027-03-01", "end": "2027-03-19"}` |
   | "Weeks 3–6", "Month 2", "Days 31–60", "Day 0" | `{"name": …, "from": 3, "to": 6, "in": "week"}` (`in`: day, week, month) |
   | "2–4 weeks", then the next step | `{"name": …, "duration": [2, 4], "in": "week"}`: starts when the task before it ends (`"after": "<name>"` for another one, `"lag": n` for a gap) |
   | "5–7 business days" | `{"duration": [5, 7], "in": "day", "business": true}` |
   | one date or point: go-live, sign-off, "Renderings submitted July 17" | `{"name": …, "at": "2027-07-17"}` or `{"at": 7, "in": "week"}`: a ◆ milestone |
   | "end of week 12" | `{"at": 12, "in": "week", "edge": "end"}` |
   | "on completion", "after installation" | `{"at": "end"}` (end of the task before it; `"after": "<name>"` for another) |

   Any task may carry `"dates_text"` to keep the source's words in the Dates column ("After approval").

   - A plan with dates gets a calendar axis; a relative plan gets a relative one. Set `scale.start`
     only if the user gives a start date for a relative plan.
   - Ranges ("2–4 weeks"): by default the bar runs to the upper bound and the dates column shows the
     range. With `"range_style": "tail"` the bar is solid to the lower bound and lighter to the upper
     one. Use tail when the range matters to the reader (quotes, construction).
   - The unit is the source's own when every task uses one and it fits ("Days 1–30 / 31–60 / 61–90"
     becomes Months 1–3); otherwise days up to 3 weeks, weeks up to 26 weeks, months up to 24 months.
     `scale.unit` forces one. Longer plans: ask whether to split the chart.
   - No durations or dates at all: ask one question that names the phases and asks for their
     length (weeks or months) or dates, and stop. Do not offer a made-up default plan.
5. **Measure the page.** Call `documents_page_preview`. Its picture is drawn at a larger scale than
   `page_width`, so work in fractions: find the left and right edges of a full-width table or a
   paragraph that runs to both margins, divide each by the picture's width and multiply by
   `page_width`. `content_width` = right − left, rounded down. With nothing full-width on the page,
   assume the right margin equals the left one. If the body font is a serif (Times, Georgia) set
   `space_em` 0.25; for Arial, Helvetica or anything else 0.28.
6. **Build the table.** With Python: write the spec (see `assets/example-spec.json` and the script's
   `--help`) and run `python3 scripts/build_gantt.py spec.json > ops.json`. stderr shows the scale it
   chose and each bar's columns. Column widths for names and dates fit the longest texts; override with
   `layout.label_pct` only if the preview shows wrapping. Without Python, build the same table by hand
   (see Table shape).
7. **Insert it**: `content_update` with that array as `operations`, unchanged. It is 15–35 KB because
   every cell carries its border style; pass it whole. The file is ASCII: every non-breaking space is
   written `\u00a0`. Copy it with the escapes as they are; a real space in their place collapses
   the bars.
8. **Verify** with `documents_page_preview` (see Verify). Fix and re-check before you report.
9. **Report** in the user's words: where the chart went, the scale, the tasks, the colours taken from
   the document, and any assumption (a range drawn to its upper bound, a start date you used). If text
   in the document now disagrees with the chart, say so and offer to update it; do not change it
   unasked. Never send the document.

## Updating or repairing a chart

1. Read the chart: task names (first cell), dates (second cell), bar colours (`background_color` of
   the bar segments) and the scale (header + tick row). Rebuild the spec from them with the same
   scale, start and style, then apply the user's changes. Extend the timeline if a task now runs past
   the end.
2. Only a recolour or a renamed task is an in-place edit: `content_update(update_content)` with a
   `table_cell` update of that cell (same spaces, new `background_color`; or the new name).
3. Anything that moves or resizes a bar, adds or removes a task, or **repairs** the chart:
   `delete_content` the chart's table block **first**, then `create_content` the new table with
   `target_index` = the **old table's index** (after the delete, that is the spot it occupied).
4. **Repair** ("the bars broke", "a bar wrapped", "fix the Gantt", after someone changed margins,
   column widths or the theme font): measure `content_width` again from the preview, rebuild from the
   chart's own text as in step 1, and set `layout.fit` to 0.85 if the user resizes columns by hand.

## Table shape (to build by hand)

Columns: `Phase` | `Dates` (optional) | one column per unit. Widths in percent: name and dates take
about 30 together (more if names are long), the rest split evenly over the units.

- **Every row has exactly one cell per column**, also where cells are merged: the merge anchor carries
  `col_span: n` and the `n-1` cells it covers follow it as `{"content": {"paragraphs": []}, "col_span": 0}`.
  A row with fewer cells is refused ("cell count does not match header").
- Header row: name and dates cells, then the groups (months, years, or one "Weeks" cell), each with
  `col_span` = its number of columns. Anchor cells have `style`: `{"background_color": header_bg,
  "border_left_style": "none", "border_top_style": "none", "border_right_style": "none",
  "border_bottom_style": "none"}`.
- Tick row: empty name and dates cells, then each column's label, centred, size `font_size - 2`.
- Task row: name, dates (both at `font_size`), empty cells before the bar, the bar cell with
  `col_span` = columns the task touches, covered cells, empty cells after.
- Every visible body cell has `style` with the three side borders `none` and either
  `"border_bottom_style": "solid", "border_bottom_width": 1, "border_bottom_color": divider_color` or
  `"border_bottom_style": "none"`.
- Bar cell: one left-aligned paragraph: an optional segment of uncoloured `\u00a0` (the offset), then
  `{"kind": "text", "text": "\u00a0" * N, "background_color": colour, "font_size": font_size}`.
- Sizes, with `col_px = content_width * column_pct / 100`, `sp = space_em * font_size`, and `x(p)` =
  `(p - first_column) * col_px - 8`, kept within the cell's text area
  (`inner = columns * col_px - 16`):
  `N = floor((x(end) - x(start)) * 0.90 / sp)`, offset `= round(x(start) / sp)` (0 for a task that starts on a column).
  Offset + N must stay below `inner / sp`, or the bar wraps onto a second line.

## Gotchas

- `create_content` refuses a table whose rows have different cell counts, even when spans add up.
- New tables draw a full grid unless every visible cell sets its side borders to `none`.
- Bars, offsets and the diamond's lead are non-breaking spaces (`\u00a0`), never ordinary spaces:
  PandaDoc collapses runs of ordinary spaces and the bar disappears.
- Keep the task name, dates and bar at one font size; mixed sizes put them on different baselines.
- A bar's length is fixed in spaces. If columns get narrower than when it was built (wider margins,
  a hand-resized column, another theme font), a bar can wrap and leave a stub on a second line. The
  default `fit` 0.90 survives about 8 % narrower columns (tested: 8 % held, 12 % wrapped one bar);
  repair the chart for more.
- Bars stop a few pixels inside their span (cell padding and `fit`). That is expected.
- The tools cannot read the theme font name; judge serif or sans from the preview.
- `font_family` on new text must be a family the document already uses, or the call is refused.
- The editor may show a faint seam between merged header cells; it does not change the bars.

## Verify

Look at the preview of the page:

- every bar sits on one line, inside its row, under the columns of its task; milestones show a ◆;
- the header matches the document's other table header (or heading colour), with no extra grid lines;
- task names and dates do not wrap (if they do, rebuild with a larger `layout.label_pct`);
- the chart sits where the user asked, and the content around it is unchanged.
