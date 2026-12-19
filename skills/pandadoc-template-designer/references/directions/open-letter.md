# 06 Open Letter - recipe as built (exemplar: ../example-open-letter.html, 0 warnings)
For HR, staffing, boutiques, nonprofits, renewals. The proposal IS a signed letter from one named partner to one named client.

## Colour (brand #B0413E -> warm)
- Every page PAPER #F4F1EA, INK #1E1E1A, hairline #CFC9BC, muted #5E5A52, footer #8C877C. No dark ground, no band, no fills.
- AD (brand, or c x0.6 if R+G+B>380) ONLY on: monogram ring + initials, the one letterhead rule, numerals (P.S., margin "6", section 2-5, table row numbers), the 48x2 quote rule, [Fee.Total], the rule above signatures. AL/TINT/DEEP unused.
## Grid (all pages)
64 px side margins. Margin-note column 150 px (x 64-214), gutter 36, letter column 480 px (x 250-730). Notes always LEFT.
## Cover (facsimile 794x1123, paper) - positions in px
- Monogram: SVG 56x56 at (64,44), two rings r27/r23, 1 px AD; initials "M&P" Georgia italic 18 AD centred at top 60. Firm name Georgia 20 at (136,52); Arial 9 bold muted descriptor at (136,80). Address/web Arial 9 muted, right-aligned box 470-730, top 54.
- The one accent rule: 1 px AD, x 64-730, top 122. Fold marks: 18 px hairlines at left 0, top 374 and 748.
- Margin notes: Arial 10 bold labels TO/DATE/RE/ENCLOSED at tops 196/300/372/464; values Georgia 13/19 below each (+16). TO = [Client.FirstName] [Client.LastName]<br>[Client.Company] (wraps to 3 lines, leave 88 px).
- Hero: "Dear<br>[Client.FirstName]," Georgia italic 44/52 at (250,176). ALWAYS break after "Dear" - token on one line with Dear overflows 480.
- Opening 20/30 Georgia, ~210 chars (5 lines) at top 300; two 15/24 paragraphs at 478 and 590; "With best regards," 676; sender [Sender.FirstName] [Sender.LastName] Georgia italic 26/32 at 710 (30 px wraps); Arial 10 bold muted role line at 750.
- P.S.: hairline 250-730 at top 850; "P.S." Georgia italic 28 AD in margin at 868; one-sentence italic 15/24 guarantee/promise at 870. Footer hairline 1060, Arial 9 text 1072, "1 / 6" right.
## Page 2 Who we are (facsimile, paper)
Running head: "M&P" Georgia italic 14 AD + firm name 13, right label Arial 9 bold, hairline at 72. Title Georgia 36/44 at (250,118), 2nd line italic INK (not accent). Hero: one count as a 240 px Georgia AD numeral in the margin at (56,150), caption note at 384 (max 2 lines). Statement 20/30 at 250. Three promises with hairlines at 400/524/648: AD numeral 20 px right-aligned at x 180-214, italic 20/26 heading, 15/24 body. Quote slot: 48x2 AD rule at 832, Georgia italic 24 quote at 852, Arial 9 bold attribution at 900. Bottom third empty.
## Flow pages 3-6 (padding 48 64 56 64)
- Header/footer = 2-cell tables (Georgia 13 firm name | Arial 9 bold "LETTER TO [Client.Company]"; footer Arial 9 + data-ir="page-number" "3 / 6"). Set font-family on footer td explicitly or it inherits Georgia.
- Each page opens with a flex row: 150 col holds 96 px Georgia AD section numeral (the page hero) | 36 | 480 col with Arial 10 bold label + h2 Georgia 36/44, second line <i>.
- Body rows: flex 150|36|480; margin note = Georgia italic 12/18 muted; main = h3 Georgia italic 20 + p Georgia 15/24. Steps as <p> with AD numeral span.
- Tables inside the 480 column: th Arial 9 bold muted; td Georgia 14; AD 20 px row numbers; bottom borders only; total row 2 px ink rule.
- Investment: [Fee.Total] Georgia 60/68 AD in main column, "TOTAL FEE" label in margin. Payment terms/valid until = label in margin, token in main.
- Acceptance: 1 px AD rule full width, then flex 300|66|300 Client | Sender blocks, signature div 270x56 with bottom rule, then name/title/date spans; close with one Georgia italic 20 line.
## Critique checks specific to this direction
- Reads as a real letter: salutation, first-person sender, sign-off, P.S. If it reads like a brochure, rewrite the copy, not the layout.
- Accent count: AD appears only on rules, monogram, numerals and the fee. Never on headings or italics.
- Never bold Georgia; no boxes, fills, icons or bands anywhere.
- Token overflow: check "Dear" + token, sender name, and TO block in render; tokens are longer than real names.
- Swap test: the letter quotes the client's situation and the firm's own promise (P.S.) - both must be firm-specific.
## PandaDoc gotchas hit
- 0 warnings first round. Thin rule divs on flow pages become small pictures (fine). Footer td inherits td font unless set.
