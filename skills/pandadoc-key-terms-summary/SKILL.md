---
name: pandadoc-key-terms-summary
description: Add a "Key terms at a glance" box to the top of a PandaDoc contract, agreement, SOW or order form, or update one, as a native editable table in the document's own colours and table style. Reads the whole agreement, pulls the terms a reader looks for (start, term, renewal, notice to stop renewal, ending early, fees, payment, price increases, liability cap, governing law and the like), cites the section each comes from, and works out the dates and totals the text only implies (when the term ends, the last day to give notice, the value of the initial term). Uses the PandaDoc MCP content tools (content_get, content_update, documents_page_preview). Use when someone asks to summarise a contract's key terms in the document, add a term sheet, cover summary, "at a glance" or deal summary box, highlight the renewal or notice date, or refresh such a box after the terms changed.
compatibility: Needs the PandaDoc MCP server (official connector, https://github.com/PandaDoc/mcp-server-guide). Python 3 is optional (scripts/build_key_terms.py works out dates and builds the payload).
metadata:
  visibility: public
  status: experimental
  version: "0.1.1"
---

# Key terms box in a PandaDoc contract

The box is one native table near the top of the agreement, so it stays editable and moves with the text:

- a title row in the document's header colour, merged across the table;
- optional group rows (Term and renewal, Money, Service and risk) in a light tint of that colour;
- one row per term: the term in bold, what the agreement says in plain words, an optional muted
  second line with a worked-out date or total, and the section it comes from on the right;
- the one date a reader must not miss (usually the last day to stop auto-renewal) in the document's
  accent colour;
- a muted closing line: the summary is for convenience and the agreement governs.

The value is in the reading, not the drawing: every fact comes from the agreement, with its section,
and nothing the agreement does not say is filled in.

## Prerequisites

- PandaDoc MCP connector, signed in. The document must be a draft (or a template).
- Before the first edit in a conversation, load the server's `content_pandadoc_content_editing` skill
  with `skills_get` (`skill_id`), as the `content_update` tool asks.

## Recipe

1. **Find the document.** Resolve the name with `documents_list` (it matches names best) or
   `documents_search`. If two names are close, pick the exact match.
2. **Read it all.** `content_get(get_document)`. If the body is an uploaded PDF page (no text blocks),
   read it with `content_get(get_document_text)` instead and say the box can go on a new page above it.
   Note the page column uuid (`root_node.uuid`) and where the box goes (step 5).
   If the document already has a key terms box (a table whose first row reads "Key terms…" or the
   name the user used), this is an update: go to "Updating the box".
3. **Pull the terms.** Read every section, schedules included. For each term below that the
   agreement states, write one short line in plain words with the numbers exactly as written, and
   where it comes from. Leave out any term the agreement does not state. Never fill one in from what
   is usual.
   - **Where it comes from**: numbered sections → `§3.2`, `Schedule A`, `Preamble`; headed but
     unnumbered sections → the heading's words ("Fees", "Ending the agreement") and set
     `layout.ref_pct` so the longest fits (at most 24); no numbers and no headings (a letter) → no
     reference column (`"show_refs": false`). Never invent "Para 4".

   | Group | Terms (in this order, when stated) |
   | --- | --- |
   | Term and renewal | Parties (only if the title and opening do not name them), Start (effective date), Initial term, Term ends, Renewal, **Notice to stop renewal**, Ending early (cure period, termination for convenience and its cost) |
   | Scope | What is included (one line), what is excluded, the other side's duties (access, materials, approval times) |
   | Money | Fees (recurring first, bold the main one), Value of the initial term (worked out), Payment (deposit, schedule, due days, late interest), Price increases, Extra or out-of-scope work |
   | Service and risk | Service levels or response times, Ownership of the work, Liability cap and what it excludes, Confidentiality period, Non-solicitation or exclusivity, Insurance, Governing law and courts |

   - Keep 5 to 14 rows. Under 8 rows, drop the group rows: one group without a name,
     `"groups": [{"rows": [...]}]`. Over 14, keep the ones a signer would ask about first: dates and
     money, then scope, then risk. Scope rows get their own group only when there are 3 of them;
     otherwise they go under Term and renewal.
   - Use the agreement's own defined names ("Client", "Provider"); do not swap in company names.
   - A term that sits in two places (fees table + a clause) cites both (`§4, §4.1`).
   - If two places disagree, put both values in the row, say so in your reply, and do not pick one.
4. **Work out what the text implies.** Only from stated facts:
   - initial term ends = start + term − 1 day (Mar 1, 2027 + 24 months → Feb 28, 2029);
   - last day to stop renewal = term end − notice period (60 days → Dec 30, 2028); with no start
     date, write the rule instead ("60 days before the term ends");
   - value of the initial term = recurring fee × months + one-time fees, with what it leaves out
     (usage, hourly work) in the note line.
   `python3 scripts/build_key_terms.py calc calc.json` does these sums (run it with no arguments for
   the fields). Put each
   result in the `note` line of its row, or as the value when the row is the date itself. Mark the
   notice deadline `highlight`. With no renewal, add a "Term ends" row with the end date as its value
   and highlight that. With no term at all, highlight nothing and work out nothing.
5. **Choose where it goes.** Right after the opening paragraph that names the parties and the date,
   before the first numbered section: `target_index` = that paragraph's index + 1. If the user names
   another place, use it. On a document with a cover page, the first content page.
6. **Take the style from the document, never invent it.**

   | Spec field | Where it comes from |
   | --- | --- |
   | `header_bg` | `shown_background_color` of an existing table's header cells; else the heading colour |
   | `header_text` | the colour on that header's text segments; if it carries none, or there is no table, `#FFFFFF` on a dark fill and the body text colour on a light one |
   | `accent` | a second colour used on text (a tagline, a highlight); else `header_bg` |
   | `divider_color` | `border_bottom_color` of an existing table's body cells; `null` when there is none |
   | `text_color`, `muted_color` | the body paragraph colour (both, unless the document has a lighter secondary colour) |
   | `font_size` | body paragraph size |
   | `font_family` | only if the document's segments carry one; otherwise leave it out |

7. **Measure the page.** Call `documents_page_preview`. Its picture is drawn larger than `page_width`
   (usually 1.5×: 1224 px for 816): find the left and right edges of a full-width table or paragraph,
   divide each by the picture's width and multiply by `page_width`; `content_width` = right − left.
   With nothing full-width, assume the right margin equals the left. It sets the column widths.
8. **Build the table.** Write the spec (`assets/example-spec.json`; run the script with no arguments
   for every field). Set `doc_noun` to what the document calls itself ("letter", "SOW") for the closing
   line. Run
   `python3 scripts/build_key_terms.py build spec.json > ops.json`. Without Python, build the same
   table by hand (see Table shape).
9. **Insert it**: `content_update` with that array as `operations`, unchanged.
10. **Verify** with `documents_page_preview` (see Verify). Fix and re-check before you report.
11. **Report**: where the box went, the terms it lists, the dates and totals you worked out and how,
    anything the agreement does not state that a reader might expect (no liability cap, no governing
    law), and any place where the agreement contradicts itself. Never send the document, and never
    change the agreement's own text.

## Updating the box

When the terms changed ("the fee is now $5,200", "make it 36 months") or the user asks to refresh the
box: read the document again, re-pull every term from the current text, work out the dates again,
`delete_content` the old table **first**, then `create_content` the new one with `target_index` = the
old table's index. If the user asked to change a term only in the box, say that the agreement still
says otherwise and offer to change the clause too; do not edit the clause unasked.

## Table shape (to build by hand)

Three columns: term (about 22 %), what it says (the rest), section (about 9 %, right-aligned). Without
section references, two columns.

- **Every row has exactly one cell per column**: a merged row is an anchor with `col_span: 3` followed
  by two `{"content": {"paragraphs": []}, "col_span": 0}` cells.
- Title row (`kind: header`): merged, `background_color` = `header_bg`, bold text in `header_text`,
  `font_size` + 2.
- Group rows: merged, `background_color` = `header_bg` mixed with 90 % white, bold upper-case text in
  `header_bg`, `font_size` − 1.
- Term rows: bold label; value paragraph (bold parts allowed); optional second paragraph, `font_size` − 1,
  `muted_color`; section reference `font_size` − 1, right-aligned.
- Every cell sets `border_left_style`, `border_top_style`, `border_right_style` to `none`. Term rows
  have a bottom divider (`solid`, width 1, `divider_color`) except the last row of each group; with no
  `divider_color`, no dividers.
- Closing row: merged, italic, `font_size` − 1, `muted_color`.

## Gotchas

- `create_content` refuses a table whose rows have different cell counts, even when spans add up.
- New tables draw a full grid unless every cell sets its side borders to `none`.
- `font_family` on new text must be a family the document already uses, or the call is refused.
- Dates: months are added on the calendar (Jan 31 + 1 month → Feb 28), and a term ends the day before
  its anniversary unless the agreement says it ends on a stated date.
- "More than twice" means three or more; "within 15 days" from the invoice date is not "net 30".
  Copy numbers and periods exactly; paraphrase only the words around them.

## Verify

Look at the preview of the page:

- the box sits where intended, and the text around it is unchanged;
- the title row matches the document's table header (or heading colour), with no extra grid lines;
- labels do not wrap (if they do, rebuild with a larger `layout.label_pct`), and references sit on the
  right on one line (if not, a larger `layout.ref_pct`);
- the highlighted date is in the accent colour;
- every row's value can be found in the section it cites, with the same numbers.
