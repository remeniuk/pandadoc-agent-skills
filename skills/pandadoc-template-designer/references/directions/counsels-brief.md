# 07 Counsel's Brief - recipe as built (exemplar: ../example-counsels-brief.html, 0 warnings)
For legal, compliance, insurance, public sector, MSAs, engagement letters. Reads like a law-report title page + numbered clauses.

## Colour (brand #6B1E2E -> warm)
- Every page PAPER #F4F1EA; INK #1E1E1A; hairline #CFC9BC; muted #5E5A52; footer #8C877C. No ground, no fills, no band (one exception: a white-only logo sits on a small INK plate just larger than the logo).
- AD (brand; c x0.6 if R+G+B>380) ONLY on: clause numbers, section numerals, double rules, the seal, stage numerals in tables, the total's double rule. Keep under 3% of any page. AL/TINT/DEEP unused.
## Type
Times New Roman everywhere for text (13.5/21 body, ~62-char measure = 420 px); bold run-in clause heads ("Background."); italic defined terms (the <i>Services</i>). Arial 9 bold caps for running heads, labels, table heads; Arial 9/13 muted for sidenotes. Never Georgia, never monospace.
## Cover (facsimile 794x1123, paper) - positions in px, everything centred on x 72-722
- Inset frame: 1 px hairline box at (32,32) 730x1059. Running head Arial 9 bold at top 62 (firm left, "PRIVILEGED AND CONFIDENTIAL" right), hairline at 84.
- "LETTER OF ENGAGEMENT" Arial 10 bold at 176. Double rule ABOVE title: 2 px AD at 206 + 1 px AD at 211, width 420 (x 187-607). Title Times 40/48 at 236. Italic subtitle Times 20/26 at 290. Mirrored double rule BELOW: 1 px at 340 + 2 px at 344.
- Parties: "BETWEEN" Arial 9 bold muted at 408; [Client.Company] Times 28/34 at 436 (box 570 wide); (the "Client") Times italic 14 at 474; "- and -" italic 16 muted at 516; firm name Times 28 at 552; (the "Firm") at 590.
- Seal (the signature element): SVG 120x120 at (337,668): 72-point crimped polygon (alternate radius 56/51 around 60,60, 1 px AD, no fill) + circles r44 and r40 + 48 px rule at y76; HTML text initials Times italic 32 AD at top 704, "EST. YYYY" Arial 8 bold AD at 747. Generate the polygon points with a script, never by hand.
- Matter particulars: 1 px INK rule at 872; three columns at x 72/297/522 (200 wide): Arial 9 bold labels MATTER REFERENCE / DATE / RESPONSIBLE PARTNER at 892, Times 14 values [Matter.Reference] / [Proposal.Date] / [Sender.FirstName] [Sender.LastName] at 908 (partner wraps to 2 lines - allowed). Hairline at 964. Regulatory line Arial 8 footer-colour centred at 1036.
## Page 2 Who we are = "1. Recitals" (facsimile)
Running head at 48 + hairline 68. Section numeral "1" Times 72 AD at (72,104); title Times 34/40 at (128,112), second line italic INK. Full-width AD double rule at 216/221. Hero: "Held," headnote - Times 24/34, "Held," bold upright then italic sentence (the firm's credo) at (128,250), 520 wide. Hairline at 378. Recitals (A)-(D): bold AD letters at x 72, text 420 px at x 128, Arial 9 sidenote at x 578 (144 wide); tops 400/474/548/606 (21 px lines; 74 px for 3-line, 58 for 2-line). "PARTICULARS OF THE FIRM" ruled list at 730-918 (INK rule on top, hairlines between, label col x 128, value col x 300); include regulator and client-quote placeholders.
## Flow pages 3-6 (padding 56 72 60 72; content 650)
- Header/footer: 2-cell tables; header Arial 9 bold "FIRM · TERMS OF ENGAGEMENT" | [Client.Company], hairline bottom; footer Arial 9 + data-ir="page-number" "3 / 6".
- Section opener: flex 56 | 594: numeral Times 72 AD (page hero) + h2 Times 34/40, second line <i>. Then double rule as an EMPTY div: border-top 2px AD, border-bottom 1px AD, height 3px, margin 24 0 22 (becomes a picture; fine).
- Clause row: flex 56 (".cn" Times 13.5 bold AD "2.1") | 420 text (<b>Head.</b> run-in + token) | 30 | 144 sidenote. Sub-clauses: flex 56 empty | 44 ("2.3.1" AD regular) | 376 text, lower-case, ending ";" / "; and" / ".".
- Tables span 594 (after the number column): th Arial 9 bold muted; stage numerals I/II/III bold AD; bottom borders only. Fee total row: bold, border-bottom 3px double AD.
- Fees: 4.1 sentence ending "of", then [Fee.Total] Times 56/64 INK on its own line, then Arial 9 muted caps note. Payment/validity as clauses 4.3/4.4.
- Execution: Arial 9 bold "EXECUTED BY THE PARTIES ON THE DATES BELOW"; flex 300 | 50 | 300; each: italic "Signed for and on behalf of", party name Times 17, signature div 280x56 bottom rule, then NAME/TITLE/DATE Arial 9 labels + fields inline.
## Critique checks specific to this direction
- Not Word-default: frame, centred title between AD double rules, seal, sidenotes and hanging numbers must all be present; measure 420 px, never full width body.
- Every number hangs in its own column; numbering is consistent (1 Recitals on p2, 2-5 on flow pages, x.y clauses, x.y.z sub-clauses).
- Defined terms italic at first use and capitalised after (Client, Firm, Matter, Services, Fee).
- AD only on numbers, rules and seal; headings stay INK. No Georgia, no bands, no icons.
- Swap test: defined terms, matter naming and clause order must be the firm's own practice language.
## PandaDoc gotchas hit
- Facsimile pages: PandaDoc draws the background art about 11 px LEFT of the text layer (also visible in live sample 07). Check the seal and rules in `documents_page_preview`; if they sit off-centre, shift the art, not the text, +11 px.
- Flow openers: line 1 and line 2 go in one `<p>` styled like h2 with a `<br>`; a `<br>` inside `<h2>` becomes a space.
- 0 warnings first round. Flow-page empty double-rule divs become 4 repeated pictures (listed as images in templates_details_get) - expected.
- Long multi-line HTML comments: strip them cleanly if you minify before validate (a naive line filter left comment tails in <head>).
