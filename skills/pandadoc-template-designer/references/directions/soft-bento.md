# 05 Soft Bento (as built: references/example-soft-bento.html, 0 warnings)

Best for SaaS, HR tech, quotes, QBRs, onboarding. A keynote-summary grid of tiles; the product's own numbers do the selling.

**Colour** (c = brand RGB): TINT = c+(255-c)x0.88 = page ground on every page (facsimile and flow). BRAND (= AL when sum>380) = one brand tile per page + large accent type on white. AD = c x0.6 if sum>380 = labels, eyebrows and stat numerals on white (contrast). DEEP = c x0.25 = ink and ONE deep tile per page. Tiles are #FFFFFF. Neutrals: hairline/muted/footer from SKILL.md cool or warm set. Georgia italic only in the quote tile.

## Grid
Margin 32, gutter 16, content 730 px, 12 columns of ~46 px. Spans used: 12 = 730, 8 = 481, 5 = 295, 4 = 233, 3 = 170. Never three equal tiles in a facsimile row: use 5/4/3.
Facsimile tiles = empty absolute `div` (`background:#FFF; border-radius:20px; box-shadow:0 1px 3px rgba(DEEP,0.08)`), text placed as separate absolute divs on top (24 px inset). Brand tile radius 28.

## Cover (facsimile, TINT)
- Logo mark: 24x24 SVG of 3 rounded squares (2 brand, 1 DEEP) at 32,32; wordmark Arial bold 20 DEEP at 64,33; "Onboarding proposal" 12 muted right-aligned to 762.
- Brand tile 32,76 730x612. Inside: "A PROPOSAL FOR" bold 12 TINT at 72,116; `[Client.Company]` 30/36 white at 72,138 (w 400); title Arial bold 84/84 white at 72,400 two lines ("Day one, / done right."); 16/24 TINT subline at top 592 (w 470).
- SIGNATURE, the tile path: SVG 218x180 at 504,116 = 6x5 grid of 28 px rounded squares (rx 7, pitch 38) in white at fill-opacity .16; a staircase of 9 solid white tiles from bottom-left climbing to the top-right tile in DEEP (the goal). Label mono 10 TINT right-aligned under it ("FIG. 01 / DAY 0 TO DAY 90"). Redraw the path for the product's own stages.
- Row at top 704, h 196: 5-col white stat tile (label 11 bold AD, numeral 52 bold AD, 12/18 muted caption) | 4-col DEEP tile (numeral 52 white, 8 px progress bar SVG: track white .16, fill brand at the %) | 3-col white "PREPARED BY" sender tokens 14/20 + website.
- Row at top 916, h 175: 8-col white tile ATTENTION (left 56) and DATE (left 300) with 16 px values + one-line company description; 4-col white VALID UNTIL `[Proposal.ValidUntil]` + "Confidential".

## Inner pages
- P2 Who we are (facsimile): title tile 12-col h 224 (eyebrow, 40/44 bold title, line 2 BRAND; 13.5/21 muted statement at left 500); hero tile 8-col h 360 with 128 px bold AD numeral + caption + hairline + note; DEEP 4-col tile with 72 px % and progress bar (0/100 mono labels); row of 5-col (52 px numeral + one tick per item, `dasharray "2 6"`), 3-col BRAND tile ("Day 0" 40 bold white), 4-col white stat; quote tile 12-col h 231: Georgia 120 px brand quote mark, Georgia italic 26/36 DEEP quote, AD label "REPLACE WITH AN APPROVED CLIENT QUOTE".
- Flow pages (padding 48): header/footer = 2-cell tables with white cell fills (band on TINT). Eyebrow bold 11 AD; h2 bold 40/44 DEEP, line 2 BRAND. Tiles = `div` boxes with flat white fill, padding 24, NO radius/shadow, laid out in `display:flex;gap:16px` rows with uneven flex (3:2, 3:2) - flex rows convert to columns.
- P3: Today/By day 90 tiles (3:2), full-width DEEP approach tile with 20/28 white sentence, then a 3-tile row (Before day one / Week one / Day 90).
- P4: table with DEEP header cells, white body cells separated by `border-bottom:6px solid TINT` (reads as stacked strips), row numbers bold 20 BRAND; Assumptions / Not included tiles.
- P5 Good/Better/Best: three flex:1 white tiles; Better has `border:2px solid BRAND` + eyebrow "BETTER / RECOMMENDED" in BRAND; plan name h3 16, price token `[Fee.Good]/[Fee.Better]/[Fee.Best]` bold 32 AD, "per year" 11 muted, 3-4 item `ul`. Below: DEEP tile flex 3 with `[Fee.Total]` 48 bold white + `[Fee.Includes]`, white tile flex 2 with payment terms + valid until.
- P6: `[Agreement.Terms]`, two flex:1 white tiles holding the 8 fields.

## Critique checks specific to this direction
- One brand tile and one DEEP tile per page; everything else white on TINT. Brand area beyond the cover tile stays <=10%.
- Every stat tile carries a real product number with a caption; draw it only if honest (ticks for counts, bar for %). No icons inside tiles.
- Tile text has 24 px inset and no tile is crowded: cut copy before shrinking type below 12 px.
- Swap test: stats, plan names and the tile-path stages must be the product's own.

## PandaDoc gotchas hit
- Zero warnings first pass. Rounded corners + shadow are safe ONLY because tiles are empty divs on facsimile pages; on flow pages keep boxes square. Border on a box (the recommended tier) is kept. Do not nest a box in a box or put a table in a box.
