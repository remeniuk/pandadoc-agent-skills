# 04 Blueprint Sheet (as built: references/example-blueprint-sheet.html, 0 warnings)

Best for construction, engineering, architecture, manufacturing. The whole proposal is a drawing set: every page is a sheet.

**Colour** (c = brand RGB): DEEP = c x0.25 (cover ground); AL = c+(255-c)x0.45 if R+G+B<380 else brand (all cover lines); AD = brand if sum<380 else c x0.6 (lines/accent text on paper); TINT = c+(255-c)x0.88 (Gantt fills only); brand hex itself = 24 px grid on the dark cover. Cool/warm neutrals from SKILL.md (paper, ink, hairline, muted, on-dark muted for cover body). No serif anywhere.
**Redline rule:** exactly one 3 px stroke per page. Cover: in PAPER (white reads as the markup on dark; AL is too close to the grid). Paper pages: in AD, while all other lines are 1 px.

## Cover (facsimile, DEEP), one full-page `<svg>` 794x1123 at 0,0 under all text
- Frame `rect 24,24 746x1075` 1 px AL. Zone ticks = 4 lines with `stroke-width 8` + `stroke-dasharray "1 92"` (top/bottom at y 20/1103) and `"1 178"` (sides at x 20/774). Zone labels as HTML mono 9 px: 1-8 at top 6, lefts 60+93n; A-F at left 4, tops 107+179n.
- Header rule y 76 (24-770); masthead firm name Arial bold 13 paper at 48,44; services mono 10 right-aligned to 746.
- Text block: "A PROPOSAL FOR" mono 10 AL at top 112; `[Client.Company]` Arial 28 paper at top 130; title Arial bold CAPS 48/52 at top 200, line 1 paper, line 2 AL ("BUILT TO CARRY / WHAT COMES NEXT."); one 13/19 on-dark-muted sentence at top 322 (w 420); "DWG NO. ... / ISSUE A" mono 9 right at top 340.
- Drawing field y 392-884, bounded by AL lines; grid = TWO zigzag polylines (verticals every 24 px between y 392/884, horizontals every 24 px between x 24/770) in brand hex. One drawing of the firm's real output (built: Warren-truss footbridge elevation, 7 bays of 86 px, deck rect, abutments, river bank polyline, dashed water, dash-dot centreline `14 4 2 4`), span dimension line with 45-degree tick slashes and extension lines, a height dimension, labels as HTML mono 10 AL ("SPAN 48 000").
- Redline: the checked deflected shape (15-point parabola under the deck), ringed point at midspan (r6 fill + r14 outline), annotation "FIG. 01 / ..." mono 9 paper + one 10 px muted sentence beside it. Drawing title "ELEVATION / ..." Arial bold 11 + "SCALE 1:200" mono 9 at bottom-left of the field (top 846).
- Title block bottom-right `rect 410,900 360x199`: rows at y 948/996/1046; verticals x 610 (rows 3-4) and 690 (row 4). Cells: PROJECT, CLIENT `[Client.Company]`, ATTENTION client name | DATE, PREPARED BY sender name | SHEET 01/06 | REV A. Labels mono 9 AL, values Arial 11-13 paper (a name token such as `[Client.FirstName] [Client.LastName]` stays on one line in PandaDoc and can reach the x 610 divider; keep the cell wide enough for one line and do not rely on a wrap).
- Left of title block: "GENERAL NOTES" + 4 numbered mono-9 notes about the firm (note 4 "Issued for review. Not for construction."), website mono 9 at top 1072.
- ~45 SVG shapes total; keep it under ~50.

## Inner pages
- P2 Who we are (facsimile, PAPER): same frame/ticks/zones in AD; small title block `rect 470,1010 300x89` (SHEET 02/06, REV A). Title Arial bold caps 40/44 (line 2 AD), 14/21 muted statement, hero numeral 180 px bold AD with a dimension line under it (the page redline, 3 px, extension lines + slashes) and a mono caption; FIG. 02 note right (left 430). Row split by hairline x 397: two 96 px numerals with honest diagrams (years = one tick per year via `dasharray "1 7"`; count = that many squares). "CLIENT NOTE" quote Arial 24 (no Georgia) with a 1 px AD bar; "REPLACE WITH AN APPROVED CLIENT QUOTE" line.
- Flow pages 3-6 (padding 56/72): header = 3-cell table (firm bold 10 | PROPOSAL FOR token | mono "SHEET 0n/06 REV A") with 2 px ink bottom rule; eyebrow mono 11 AD "SHEET 0n / ..."; h2 Arial bold CAPS 36/40, line 2 AD; section numbers 3.1/3.2 as bold 28 AD in a 120 px column; tables: mono 10 AD headers over 1 px ink (header cells are `<td class="hd">`, never `<th>`: PandaDoc paints `<th>` bold black on grey), row numbers mono AD (4.1...), total row bold 18 between 2 px rules.
- P3 redline: 650x28 method strip SVG (5 ticks, stage 2 segment 3 px) over a 4-cell borderless table of stage labels. P4: schedule table + Gantt SVG 650x112 (week ticks `dasharray "1 53"`, TINT bars, critical-path bar outlined 3 px). P5: 3 px AD rule above `[Fee.Total]` 56 px bold AD. P6: revision table (A / Issued for signature / `[Proposal.Date]`), 3 px rule, then the 8 fields.
- Footer text "Issued for review. Not for construction." + `data-ir="page-number"`.

## Critique checks specific to this direction
- Drawing shows what the firm actually builds (bridge, frame, plant, section) - not a generic building. Swap test: another firm's name makes the drawing wrong.
- Exactly one 3 px stroke per page; everything else 1 px. Count them.
- Every number on a drawing is a label in HTML text, never SVG `<text>`; dimension values are plausible for the drawn object, and, because they are illustrative and not facts about a real project, the drawing says "NOT TO SCALE" in place of "SCALE 1:200" unless the dimensions come from a source.
- Title block cells hold tokens with >=40% spare width; caps titles typed, never `text-transform`.

## PandaDoc gotchas hit
- Gantt week labels: a flex row with `space-between` wraps "WK 12" in PandaDoc. Use a borderless 4-cell table (216/217/157/60 px; 40 px was too narrow for "WK 12") with `&#160;` inside each label, as in the example.
- Two-line flow titles: one `<p>` styled like h2 with a `<br>`; a `<br>` inside `<h2>` becomes a space and broke every two-line title in the first test run.
- Header cells: `<th>` rows get a grey fill and lose the mono AD style; use `<td class="hd">` (the example does).
- Cover vs the empty-third rule: the full-page drawing cover is exempt from SKILL.md's empty-third test; check the cover against this recipe's checks instead.
- Validated with zero warnings first time. 1 px `border-top` divs on flow pages convert to pictures (fine). A deep fill polygon under the redline rendered as a flat grey band - dropped it.
