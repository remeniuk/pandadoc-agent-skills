# 01 Cover Story - recipe as built (exemplar: ../example-editorial.html, 0 warnings)
For consulting, accounting, finance. The proposal is a financial-magazine cover story: slogan split, giant italic accent word, one annotated figure.

## Artefact and slogan
- Name the physical thing the firm's work produces (signed ledger, survey map, route chart, tide table, case file); borrow its figure labels, hairlines, annotations.
- Split the firm's own slogan: plain line(s) Georgia 60/64 + the 1-3 word strongest phrase in Georgia ITALIC 128/132 accent ("Numbers you can stand behind." / "Decide."). Italic may drop to 96, never below.
- Repeat on every page title: line 2 italic in the accent, firm-specific words. Georgia never bold.
## Colour (exemplar brand -> AL #B9B34E, AD #7A7A3A, warm)
- AL on dark = c+(255-c)x0.45 if R+G+B<380 else brand; AD on paper = c x0.6 if R+G+B>380 else brand.
- Warm: ground #1E1E1A, paper #F4F1EA, hairline #CFC9BC, muted #5E5A52, on-dark hairline #3A3A33 / muted #A8A397, footer #8C877C. Cool: #12181F, #F2F3EF, #C9CCC6, #555B60, #2B333C / #9AA1A6, #7F868B.
- Deep brand (R+G+B<250) replaces the cover ground. Solid accent block exactly once: the cover foot band. No gradients, no other hex.
## Signature graphic (pick by the firm's verb)
Converge (9 hairlines merge into 1 accent), Break away (10 level lines, accent climbs clear), Contours (7 nested polylines, inner accent), Route (14x6 dot grid, accent path through 5 dots), Timeline (ticked rule, accent segment + milestone), Strata (14 bars, one accent). viewBox 0 0 794 400, whole numbers, line/polyline/polygon/circle/rect only; 1 px on-dark hairlines; ONE 3 px accent stroke; 10% accent fill under it; ringed point (r6 fill + r14 outline); paper double rule at y 380/384; "FIG. 01 / NAME" mono 9 + one true sentence as HTML. Never reuse the exemplar's step chart.
## Cover (facsimile 794x1123, ground) - positions in px
- Firm name Arial bold 13 paper (56,48); services 10 muted right 470-738 at 50; hairline 78.
- "A PROPOSAL FOR" Arial 11 bold AL (56,122); [Client.Company] Georgia 26 paper (56,142).
- Slogan Georgia 60/64 at (56,222) w 620, max 2 lines; italic accent word 128/132 AL at (50,352) w 680.
- SVG 794x400 at top 540; annotation right-aligned 400-640 at 546/560; mono 9 axis ticks at 932.
- Accent band AL 0-794, top 968, h 155: ATTENTION / DATE / PREPARED BY labels Arial 9 bold ground at top 996, x 56/300/500; values 13 px at 1012 ([Client.FirstName] [Client.LastName], [Proposal.Date], [Sender.FirstName] [Sender.LastName]); web + "PROPOSAL / CONFIDENTIAL" mono at 1078.
## Page 2 Who we are (facsimile, paper)
Header 10 bold + right AD label, ink rule 70. 150 px "01" AD at (50,92) beside a 32/40 two-line statement (line 2 italic AD) at x 270. Hairline 290. Hero numeral 124 px at (50,312), 11 px caption 448, FIG. 02 note in right third (540). Hairline 500. Split row: two 96 px numerals with captions, vertical hairline at x 400, each with a diagram that draws it (count = ticks, % = filled rule, rank = marks, years = timeline). Full-bleed ground block 760-1123: 140 px AL quote mark, 30/40 italic paper quote at (160,866), AL source at 970.
## Flow pages 3-6 (padding 56 72 64 72, paper)
- Header/footer = 2-cell tables (firm bold 10 | "PROPOSAL FOR [Client.Company]", ink bottom rule; footer 9 muted + data-ir="page-number" "3 / 6").
- Eyebrow Arial 11 bold AD "02 / YOUR PRIORITIES"; h2 Georgia 40/46, line 2 <i> AD.
- P3: hairline-separated flex rows, 180 col with 64 px Georgia AD roman numeral (i. ii. iii.) | 470 col h3 Georgia 20 + body 12.5/19.
- P4: scope token + table (NO. in Georgia 18 AD, bottom borders only), assumptions/exclusions h3s.
- P5: ink rule, flex [Fee.Total] Georgia 64/72 AD | WHAT IT COVERS; fee table with Georgia 20 total row on a 2 px rule; payment terms | valid until.
- P6: [Agreement.Terms], ink rule, Client | Sender blocks 300|50|300, signature 260x56 bottom rule, name/title/date spans.
## Critique checks specific to this direction
- Swap test: competitor name on the cover makes slogan, figure or annotation look wrong.
- Copy test (for a real firm): none of B9B34E, 7A7A3A, Halden, "Decide.", "stand behind", "THE CLOSE", no step chart.
- Scale test: pages 1-2 largest type >= 8x body; pages 3-6 >= 3x. One hero per page, a third empty.
- Italic test: cover + every page title carry an italic accent line; no bold Georgia.
- Figure test: one 3 px stroke, one ringed point, annotation; each number diagram matches its number.
- Fit: chars x size x 0.6 (Georgia) < box width; the italic word is the usual overflow.
- Cliche test: no bento, three equal cards, rounded corners, shadows, gradients, icons, centred body.
## PandaDoc gotchas hit
- 0 errors, 0 warnings as is. Thin rule divs on flow pages become small pictures (fine). fill-opacity 0.10 on the SVG is fine on facsimile.
