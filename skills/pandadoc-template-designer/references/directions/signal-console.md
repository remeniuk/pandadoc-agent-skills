# 10 Signal Console - recipe as built (exemplar: ../example-signal-console.html, 0 warnings)
For MDR/security, data, devtools, AI vendors. The proposal reads like an operations console: status block, timestamps, IDs, a log tail. Helvetica bold + monospace; no serif, no italics.

## Colour (brand #22C58B -> R+G+B 370, cool)
- Facsimile pages: GROUND #12181F, text PAPER #F2F3EF, on-dark hairline #2B333C, on-dark muted #9AA1A6, AL #85DFBF (c+(255-c)x0.45). Cover status bar DEEP #083123 (c x0.25).
- Flow pages: WHITE #FFFFFF, ink #12181F, hairline #C9CCC6, muted #555B60, footer #7F868B. Header band TINT #E4F8F1 (c+(255-c)x0.88).
- AD = brand #22C58B, low contrast on white: use only for h2 second lines (40 px), 9-11 px status squares (&#9632;), and the recommended-tier 2 px outline. Small labels/IDs stay ink or muted.
- Dark only on facsimile pages; no gradients, glows, shadows or rounded corners.
## Cover (facsimile 794x1123, ground) - positions in px
- Masthead: 10x10 AL square (56,51); firm name Helvetica bold 13 paper (76,47); mono 10 muted service line right-aligned 438-738 at 49; hairline 78.
- Status block, mono, line-height 20, top 104: labels 10 muted at x 56 (DOCUMENT/PREPARED FOR/DATE/STATUS) + values 11 paper at x 176 (doc ID, [Client.Company], [Proposal.Date], AL "&#9632; Open for review"); second pair at x 500 labels / x 618-738 right-aligned values (coverage, regions, median, classification). Hairline 204.
- Title: three one-word lines, Helvetica bold 72/80 at x 176, tops 262/342/422 ("Seen. / Triaged. / Contained."); last line AL. Mono 11 timestamps T+00:00 / T+00:04 / T+00:14 at x 56, top = line top + 28; last one AL. 13/20 muted deck line at (176,524), w 420.
- Signature graphic: SVG 794x330 at top 600. 14x6 dot grid, x 56+52i, y 30+52j, r 1.5, muted. One 3 px AL polyline through 5 dots (108,238 264,238 368,134 524,134 628,82), visited dots r4 AL, end ringed (r6 fill + r14 1 px). Hairline at y 326.
- Node labels mono 9 muted as HTML, below each point, offset right of the line where it rises. Annotation "FIG. 01 / CONTAINED" mono 9 AL + 10/14 sentence at (656,666), w 90: DELETE the grid dots under it (680/732 on rows 82,134).
- Log tail: mono 9/16 muted at (56,950), 3 lines (time, source, event, key=value); last line AL and may carry [Client.Company].
- Status bar: DEEP rect 0-794, top 1079, h 44; mono 9 AL "&#9632; PREPARED BY [Sender.FirstName] [Sender.LastName]" at 56; web/doc ID right.
## Page 2 Who we are (facsimile, ground)
Same masthead, right label mono 10 bold AL "01 / WHO WE ARE". Title Helvetica bold 40/46 at (56,112), 2nd line AL. Hero: 200 px bold AL numeral at (50,236) + 36 px "min" and 11/16 caption at x 300. Spec block x 470-738: 3 rows (mono 9 label, mono 13 bold value right) each with a 10 px SVG mark that draws the fact (24 dashes = 24 h, 3 segments = 3 regions, bar filled to 94%), hairlines between. FIG. 02 architecture at 560-850: rect-and-line SVG, 4 boxes (estate 150x200 with 4 sources, platform, SOC, response 150x100), 1 px muted strokes, AL 3 px connectors + AL outline only on the last box; labels as HTML (mono 9 label + Helvetica bold 13). Bottom third empty; placeholder-facts note mono 9 at 1068.
## Flow pages 3-6 (padding 48 72 56 72, white)
- Header = 3-cell table on TINT, mono 9: "&#9632; FIRM" bold | doc ID / [Client.Company] | "STATUS: OPEN" right. Footer = 2-cell mono 9 table, data-ir="page-number" "3 / 6".
- Eyebrow mono 11 bold ink with AD square: "02 / PRIORITIES AND APPROACH". h2 Helvetica bold 40/44, 2nd line AD span.
- Spec tables everywhere: th mono 10 bold muted over a 2 px ink rule; ID column mono 11 bold (01, PH-01, FE-01, P1); key/value tables with mono key column 150 px; bottom borders only.
- P3: key/value table (Context, Outcomes) + 4-step handling table with mono TARGET column. P4: phase table + severity SLA table (tokens [SLA.*]), Assumptions | Not included flex row.
- P5: [Fee.Total] Helvetica bold 64/72 ink, "WHAT IT COVERS" beside; Good/Better/Best = 3 flex:1 boxes, 1 px hairline border, recommended 2 px AD; fee table with 16 px bold total row.
- P6: 2 px ink rule, Client | Sender blocks (300|50|300), signature div 260x56 bottom rule, name/title/date spans; a NEXT key/value row closes.
## Critique checks specific to this direction
- Console test: cover has status block, timestamps, IDs and a log tail; if it reads like a SaaS landing page, cut decoration and add data.
- One accent route, one ringed point, nothing glowing; dots never collide with labels (render and look).
- Monospace overflow: chars x 0.6 x size < box width (log lines, status values with tokens).
- Swap test: the three title verbs, log events, node labels and SLA rows come from the firm's real service; generic "Innovate. Secure. Scale." fails.
- AD contrast: no AD text under 24 px on white.
## PandaDoc gotchas hit
- 0 errors, 0 warnings first round. Thin rule divs on flow pages become small pictures (fine). Text over SVG on facsimile stays editable. Facts in the exemplar are placeholders.
