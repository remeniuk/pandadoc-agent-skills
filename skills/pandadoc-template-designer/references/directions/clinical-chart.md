# 09 Clinical Chart (built: references/example-clinical-chart.html)

Best for healthcare services, pharma, medtech, education. Feels like a well-designed patient chart / public-health leaflet: white sheet, regular-weight Arial, readings, tick boxes, a pathway. Calm, plain language, no drama. Validated with 0 warnings.

## Colour (example: #0E8A7E, cool, R+G+B 278)
- BRAND = AD: numerals, headline second lines, pathway, gauges, tick boxes, 6 px marker bars. Check contrast: #0E8A7E is 4.2:1 on white, so use BRAND only for text 18 px+ (or bold 19 px+). Small labels and eyebrows go in DEEP (c x 0.25, #042320).
- TINT (c + (255-c) x 0.88, #E2F1F0): the "In short" panel, identity label, gauge track. White ground everywhere; cool neutrals (ink #12181F, hairline #C9CCC6, muted #555B60, footer #7F868B). AL unused (no dark pages).
- No bold headings; no italics; no Georgia.

## Cover (facsimile, white)
- Marker: 12 x 12 BRAND square at (56,50), firm name Arial bold 15 DEEP at (76,47); right descriptor 11 muted; hairline at 80.
- Reference line monospace 10 muted at top 94: "REF [Proposal.Number]" left, "SHEET 1 / 6" right.
- Eyebrow "Proposal for [Client.Company]" 12 bold DEEP at 156. Headline Arial REGULAR 48/56, sentence case, 3 lines at (54,184), last line in BRAND. Fit: chars x 24 < 684.
- Sub 14/22 muted, width 500, at 374.
- Vitals strip (signature): monospace label "VITALS / ..." at 476 + right "Placeholder figures..." note; 2 px ink rule at 494; four 170 px cells (x 56 / 227 / 398 / 569, 1 px vertical hairlines 506-634); per cell label 10 bold DEEP caps at 512, value Arial regular 56/60 BRAND at 536, unit 12 muted at 602; 1 px ink rule at 642. Values must be short (<= 4 chars).
- Pathway: monospace label at 700; SVG 682 x 40 at (56,722): hairline full width, 3 px BRAND from first to last station, stations r 7 white with 2 px BRAND stroke at x 75/208/341/474, last ringed (r 6 filled + r 14 ring) at 607. Labels as HTML, centred, 130 wide at left 66/199/332/465/598: "STEP n" 10 bold DEEP at 772, step name 13/18 at 788.
- Identity label (like a chart label): TINT block 682 x 136 at (56,900) with 6 px BRAND left bar; 2 x 2 grid of label (10 bold DEEP) / value (14) at x 84 and 410, tops 922/938 and 978/994: PREPARED FOR, ATTENTION, DATE, PREPARED BY. Footer at 1078.

## Page 2 Who we are (facsimile, white)
- Header with marker; title 40/48 regular, second line BRAND. "IN SHORT" TINT panel (236-368) with a 3-sentence plain-language summary, including what the firm does NOT do.
- "READINGS / EACH NUMBER DRAWN TO SCALE": three rows (2 px rule at 420, hairlines at 536 and 652, ink rule at 768). Each: 56 px BRAND numeral at x 54 + 12 px caption; diagram at x 300, width 438: percentage = TINT track filled to the %; count = one 2 px tick per item (9 px pitch); duration = 0-7 day scale with ticks, BRAND segment and ringed marker at the value.
- Checklist "What every member gets": two columns of SVG tick boxes (16 px, rect + polyline, 2 px BRAND) with text at line-height 44 offset -14 px so text centres on boxes. Quote Arial 18/26 with a 3 px BRAND bar, attribution 10 bold DEEP.

## Flow pages 3-6 (white)
- Header table (name bold DEEP / "Proposal for [Client.Company]" muted, hairline). Eyebrow "02  Your priorities" sentence case 12 bold DEEP. h2 Arial regular 36/44, second line `<span>` in BRAND. Body 14/22.
- Page 3: TINT "IN SHORT" box (border-left 6 px BRAND) first, then context, pathway SVG 650 x 40 + flex of five 130 px centred labels, then a tick-box list (flex: 30 px svg column + 620 px text).
- Page 4: stage table (BRAND 20 px step numbers, 2 px ink header rule); two columns "INCLUDED" (ticked box) / "NOT INCLUDED" (empty grey box).
- Page 5: [Fee.Total] 56 px regular BRAND; Good/Better/Best: three 200 px bordered boxes (1 px hairline; recommended 2 px BRAND, padding 15 to keep width), text only inside boxes; fee table; terms.
- Page 6: "Before week one" empty tick boxes, 2 px ink rule, 8 fields as SKILL.md.

## Critique checks specific to this direction
- No clinical claims (diagnosis, outcomes, cures); readings are service metrics, labelled placeholder until sourced.
- Every reading is drawn honestly to scale; summaries come before detail on pages 2 and 3.
- Small text in BRAND fails 4.5:1 for mid-tone brands: check and move it to DEEP.
- No clip art, crosses, hearts, stethoscopes, people or icons beyond tick boxes.

## PandaDoc gotchas hit
- Tick boxes must sit outside bordered boxes (an icon inside a box warns); the G/B/B boxes hold text only. 0 warnings with this markup.
