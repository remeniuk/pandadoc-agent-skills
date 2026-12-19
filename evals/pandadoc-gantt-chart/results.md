# Results: pandadoc-gantt-chart

## 2026-12-19, skill v0.1.0 (E1–E4) and v0.2.0 (E3 rerun)

| Case | Model | Scripted checks | Visual rubric | Calls | Notes |
| --- | --- | --- | --- | --- | --- |
| E1 insert from prompt | Opus | 14/14 | 5/5 | 1 create | Smaller date text sat above the name baseline (fixed in v0.2) |
| E2 week numbers, sans | Opus | 16/16 | 5/5 | 1 create | Took dark header text from the table; one-week bar is short (expected) |
| E3 from document list | Opus | 18/18 | 5/5 | 1 create | No table in the document: header from heading colour, no dividers |
| E4 edit existing chart | Opus | 15/15 | 5/5 | delete + create + move | Wrong insert index after delete (fixed in v0.2 wording); timeline grew to 13 weeks |
| E3 rerun on fixture C2 | Sonnet | not run (doc.json not saved) | 5/5 | 1 create | v0.2: names, dates and bars on one baseline; widths fitted automatically |

Feedback folded into v0.2: index = block it follows + 1; delete before rebuild and reuse the old index;
header text colour rule; `muted_color` documented; automatic label widths; one font size per row;
measuring with no full-width element; "Updating a chart" section; mismatched text is reported, not edited.

Open: the operations array is 15–25 KB and is pasted into the tool call by hand; a subagent cannot
save MCP output to a file without retyping it.
