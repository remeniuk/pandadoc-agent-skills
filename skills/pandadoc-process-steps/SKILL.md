---
name: pandadoc-process-steps
description: Add or rebuild a process, method, "how we work", "next steps", onboarding, implementation plan or project phases section in a PandaDoc document as a native, editable layout instead of a pasted picture — a coloured step strip, a grid of step cards, or a vertical timeline — in the document's own colours. Takes the steps from the user, from the document's own text (a numbered list, headings, a paragraph that walks through stages) or from a process diagram picture the user describes, and turns a plain numbered list into a visual one. Uses the PandaDoc MCP content tools (content_get, content_update, documents_page_preview). Use when someone asks for a process diagram, steps graphic, phases, roadmap, timeline of stages, "our approach" or "next steps" section, or to make a list of steps look like a diagram.
compatibility: Needs the PandaDoc MCP server (official connector, https://github.com/PandaDoc/mcp-server-guide). Python 3 is optional (scripts/build_process_steps.py builds the table payload).
metadata:
  visibility: public
  status: experimental
  version: "0.1.0"
---

# Process steps in a PandaDoc document

People paste process diagrams into proposals and agreements as pictures because the editor has no
diagram block, and a picture cannot be edited, translated or kept in the brand. This skill builds the
same idea from one native table, so every word stays editable and the colours come from the document.

Three layouts, all one table with white gaps between coloured cells:

| Layout | Looks like | Best for |
| --- | --- | --- |
| `strip` | 2–5 coloured tiles side by side (number, title, when), details under each tile | "Next steps" and short plans in a proposal, 3–5 stages with a date or duration |
| `cards` | a grid of light tiles (2 or 3 per row) with a big number, a bold title and bullets | a method or approach with 4–9 steps that each have 2–4 points |
| `timeline` | one row per step: coloured number badge, title and a line of detail, when on the right | many steps (6+), long step descriptions, or a plan where the dates matter most |

What a table cannot draw: arrows between tiles (the fills going from dark to light show the order), circles and
cycles, hub-and-spoke diagrams, connecting lines and icons. For a cycle, use a strip with
`"cycle": true` (the last tile gets ↻) and say in the reply that a circle is not possible and how the
repeat is shown. For a hub-and-spoke picture, use cards.
Say plainly when the picture had a shape the layout does not keep.

## Prerequisites

- PandaDoc MCP connector, signed in. The document must be a draft (or a template).
- Before the first edit in a conversation, load the server's `content_pandadoc_content_editing` skill
  with `skills_get`, as the `content_update` tool asks.

## Recipe

1. **Find the document.** Resolve the name with `documents_list` or `documents_search`; pick the exact
   name when two are close.
2. **Read it.** `content_get(get_document)`. Note the page column uuid (`root_node.uuid`) and the
   index where the steps go. If the body is an uploaded PDF page, read it with
   `content_get(get_document_text)`; the layout can then go on a new page (`insert.page_section`).
3. **Get the steps.** In this order of preference:
   - the steps the user gave;
   - the document's own steps: a numbered or bulleted list under a heading such as "Process",
     "Approach", "Next steps", "Timeline", "Implementation", or a paragraph that walks through stages
     ("first…, then…, finally…");
   - a process picture: the content tools cannot read images, so ask the user to paste the steps or
     describe the picture, and never guess its text.
   For each step keep: `title` (2–4 words, the document's own words), `when` (a date, week or
   duration, only if stated), `points` (2–4 short bullets) or `text` (one sentence). Only `title` is
   required: when the source says nothing more about a step, leave the rest out rather than write
   filler. Do not add steps, dates or durations the source does not state, and keep the source's order.
4. **Pick the layout.** Use the one the user named. Otherwise `"layout": "auto"`; run
   `python3 scripts/build_process_steps.py choose spec.json` to see the pick and why. The rules:
   up to 5 short steps → strip; 3–9 steps with bullet points → cards; more than 9 steps or long
   text → timeline. A strip never takes more than 5 steps.
5. **Take the style from the document, never invent it.**

   | Spec field | Where it comes from |
   | --- | --- |
   | `accent` | `shown_background_color` of an existing table's header; else the heading text colour; else a brand colour used in the text. Never a colour the document does not use. |
   | `text_color`, `muted_color` | the body paragraph colour; a lighter secondary colour if the document has one, else the same |
   | `font_size` | the `font_size` on the body text segments; leave it out when they carry none (the theme size then applies) |
   | `font_family` | the `font_family` on the body text segments; leave it out when they carry none, so the new text uses the document's theme font like the rest |

   Step fills run from the accent to a lighter tint of it (dark to light reads as progress); text on
   a dark fill is white, on a light fill the body colour. Card tiles use a 94 % tint of the accent.
6. **Build.** Write the spec (`assets/example-spec.json`; run the script with no arguments for every
   field). `name` must be unique among the document's tables ("Next steps", "Our approach").
   `insert`: `{"container": <column uuid>, "index": n}` (n = position in that column's `items`; right
   under a heading = the heading's index + 1, after the paragraph that holds the steps = its index + 1), or `{"page_section": <section uuid>,
   "page_title": "..."}` for a new page. Run
   `python3 scripts/build_process_steps.py build spec.json > ops.json`. Without Python, build the
   same table by hand (see Table shape).
7. **Insert it**: `content_update` with that array as `operations`, unchanged.
   For a new section the user asks for, insert a heading first (`create_content` text block, the same
   heading kind and colour as the document's other section headings), then the table under it.
8. **Replace the source, only when asked.** If the user asked to turn an existing list into the
   layout ("make this list a diagram"), `delete_content` the old list block after the table is in.
   If the list shares its text block with other paragraphs, split it first (`split_text_block`) or
   remove only the list's nodes with an `update_content` patch. When the steps were several blocks
   (a heading and a list per step), delete every one of them, and nothing before the first step's
   heading or after the last step's list. Otherwise leave the source text alone.
   A pasted picture of the process: say it can be removed, and remove it only if the user asks.
9. **Verify** with `documents_page_preview` (see Verify). Fix and re-check before you report.
10. **Report**: the layout and why, where it went, the steps it shows, anything from the source the
    layout does not keep (arrows, a cycle, icons), and what you removed. Never send the document.

## Changing it later

To add, remove or reorder a step, or switch layout, rebuild: `delete_content` the table, then
`create_content` the new one at the same index (same `name`). To fix a word, `update_content` the cell.

## Table shape (to build by hand)

- `show_header: false` with a first row of kind `header` whose cells are empty: the layout has no
  header, and this keeps PandaDoc from shading the first step as a header.
- **Every row has exactly one cell per column.**
- Every cell sets all four borders: `solid`, width 6 (cards 8, timeline 4), colour `#FFFFFF`. The
  white borders are the gaps between tiles; without them PandaDoc draws a grey grid.
- Strip: row 1 = tiles (`background_color` = step fill; paragraphs: "01" bold at `font_size` − 2,
  title bold at `font_size` + 4, when at `font_size` − 2); row 2 = details on a 94 % tint, as a
  `bulleted-list`. Equal widths.
- Cards: rows of 2 or 3 tiles on the tint; paragraphs: plain number (1, 2, 3 — no leading zero) bold in the accent at 2 × `font_size` + 2,
  title bold, bullets. Pad the last row with blank white cells.
- Timeline: columns badge (~9 %), step (rest), when (14–30 %, right-aligned, bold in the accent);
  badge = step fill with the number centred; detail line in `muted_color`.

## Gotchas

- `create_content` refuses a table whose rows have different cell counts, and a `name` already used
  by another table in the document.
- `font_family` on new text must be a family the document already uses, or the call is refused.
- A strip of 5 tiles leaves about 140 units per tile: titles longer than ~14 characters at
  `font_size` + 4 wrap; use cards or a timeline instead of shortening the source's words.
- Content tools cannot insert images or icons; do not promise them.

## Verify

Look at the preview of the page:

- the layout sits where intended and the text around it is unchanged;
- no grey grid lines; white gaps between tiles;
- fills come from the document's colour, getting lighter step by step; text is readable on every fill;
- titles do not break mid-word (if they do: cards or timeline, or wider columns);
- every step, date and point matches the source, in the same order.
