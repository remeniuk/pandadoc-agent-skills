# 08 Studio Monograph (built: references/example-studio-monograph.html)

Best for agencies, creative, events, real estate. Feels like a design studio's case-study book: one brand field, giant cropped Arial bold, "Plate NN" compositions, wide margins. Validated with 0 warnings.

## Colour (example: #FF5A36, warm)
- BRAND fills the cover, the left half of page 2, 6 px rules under every flow-page title, the total-row rule, one shape per plate. Inner pages are pure white #FFFFFF.
- Text on the brand field: DEEP (c x 0.25) if the brand is mid/light; white only if R+G+B < 250. Accent text on white: AD (c x 0.6 when R+G+B > 380). Ink, hairline, muted, footer from SKILL.md neutrals by temperature. One white shape per plate is the only other "colour".
- Very light brands (R+G+B > 600): skip this direction (auto-pick rule).

## Cover (facsimile, background BRAND)
- Masthead: firm name Arial bold 12 at (48,40); right "MONOGRAPH 01 / PROPOSAL" monospace 10, right edge 746; 1 px DEEP rule at top 64, 48 to 746.
- "A proposal for [Client.Company]" Georgia italic 18/26 at (48,86).
- Giant headline: `div data-ir="art"` at (0,150) 794 x 290, overflow hidden; inner div left 40, nowrap, Arial bold 150/136, DEEP, two lines. Line 2 must be wider than 754 px so the right edge crops it (chars x 0.6 x 150 > 754: 9+ chars). Build it from the firm's slogan; the crop should still read ("an occasio|").
- Plate 01: SVG 794 x 490 at top 470, cropped by the right edge. Ours: 7 concentric 1 px DEEP rings + one 3 px ring around a white disc r 30 at (600,250), and a 1 px line from x 48 to the disc. Pick a composition from the firm's work (room plan, site plot, shelf, frame), only circle/rect/line.
- Caption: "PLATE 01 / NAME" monospace 10 at (48,668); Georgia italic 18/26, width 270, at (48,736).
- Colophon: DEEP rule at 984; labels Arial bold 9 at top 998, values 13/17 at top 1013, columns left 48 / 268 / 488 / 618 (widths 200 / 200 / 120 / 128): FOR, ATTENTION, DATE, PREPARED BY. Web address and "BRAND / SPACES / EVENTS" (service lines) at top 1080, 9 px.

## Page 2 Who we are (facsimile, white): the one full-colour plate spread
- Left half (0-397, full height) BRAND. "PLATE 02" monospace top 41. Plate 02 draws the hero fact: we used 42 squares (6 x 7, 40 px, gap 12, at 48,300) in DEEP, one white = "your lead". Caption monospace at 996 + Georgia italic 18 at 1016.
- Right column x 437, width 309: header + 1 px ink rule at 62; hero numeral Arial bold 150 at (430,92); Georgia italic 18 AD caption at 250; statement Arial bold 24/29 at 340; body 12.5 muted at 420; hairline 496; two facts Arial bold 64 at top 514 (x 434 and 605) with 11 px captions and tiny diagrams (ticks per year, dots per city) at 624; hairline 700; "WHAT WE MAKE" list; 6 px BRAND rule at 838; quote Georgia italic 21/29 at 864; attribution 9 bold AD.

## Flow pages 3-6 (white, padding 56/72)
- Header/footer tables as editorial. Eyebrow monospace 10 AD ("02 / YOUR PRIORITIES"). h2 Arial bold 44/48, two lines, no colour. Deck line Georgia italic 18 AD. Then a 6 px BRAND rule (div border-top).
- Rows: flex 190 px label column (monospace "02.1" + Georgia italic 18 caption) + 460 px text column (Arial bold 16 h3 + 12.5/19 body).
- Page 3 ends with Plate 03 (SVG 650 x 170: small ink square, bigger ink square, BRAND circle r 75 on a baseline) + caption row. Page 4 has a run-of-show bar (three 14 px rects, last in BRAND, ringed end dot) with monospace ACT labels in a flex row at 210/260/180 widths, then the act table (Arial bold 22 AD numbers). Page 5: [Fee.Total] Arial bold 64 AD; total row 20 px bold over a 6 px BRAND bottom border.

## Critique checks specific to this direction
- Cover crop is visible but the line still reads; giant type is DEEP, never pure black.
- Exactly one full-colour plate inside (page 2); flow pages keep brand to rules and one plate shape.
- Plates are geometry about the firm's work, never fake photos, people, icons or mock screenshots. Each plate has "PLATE NN / NAME" + an italic caption.
- Georgia only italic, only captions/decks/quote; all display type Arial bold.

## PandaDoc gotchas hit
- Text past the page edge must be `data-ir="art"` (becomes part of the cover picture, not editable). Keep tokens outside it.
- 6 px brand rules and flow-page SVGs convert to pictures (fine, no warning). 0 warnings with this markup.
