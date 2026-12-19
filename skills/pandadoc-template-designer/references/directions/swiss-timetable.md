# 03 Swiss Timetable - recipe (as built: references/example-swiss-timetable.html, Kesselbahn IT, brand #D7261E)
Validated with 0 warnings. Use for IT services, logistics, SOWs, RFP answers, long-term-heavy documents.

**Colour.** White #FFFFFF every page, ink #111111, hairline/muted/footer from the brand temperature (warm: #CFC9BC / #5E5A52 / #8C877C). Brand = AD (use AD even if the brand is light) on at most 5% of a page, and only on: the 48 px cover square, the x.0 section numbers, the go-live cell, the recommended tier outline. No AL, TINT or DEEP. No dark pages, no fills except black schedule cells.
**Type.** `font-family: Helvetica, Arial` everywhere; no serif, no italics, no monospace. Sizes only 72 (cover title, hero figure), 64 (fee total), 40 (section titles and x.0 numbers), 18 (subheads, lead sentence, departure-board values at 20), 12.5 body, 10 labels. Sentence case (no caps labels: this is what separates it from 01/02). Rules: 2 px ink for structure, 1 px hairline between rows.
**Grid.** Margins 72; label column x72-192 (120), content column x192-722 (530). Every number, label and section number hangs in the label column; every word of content starts at x192.

**Cover (facsimile 794x1123).** Masthead at top 48, 14/18: firm bold in label col (72), service line regular at 192, "Proposal <year>" muted right-aligned (492 w230). 2 px rule at top 84 (72-722).
- Title: bold 72/76 at left 68 (optical correction), top 118, three short lines broken with `<br>` (longest line <= 11 chars). Firm's promise, not a topic.
- Accent: one 48x48 AD square at 674,130 (right edge on the margin, aligned to line 1 cap height). Nothing else red on the cover.
- "For" label at 72,384; [Client.Company] bold 18 at 192,380; one human sentence 18/26 at 192,410 w470.
- Signature scale (firm's key SLA as a clock face unrolled): label col "P1 response"; SVG at 192,500 531x24: 2 px baseline y23, 60 minute ticks step 9 (5-minute ticks taller), ticks inside the SLA in ink, rest hairline, a 4 px ink bar over the SLA span and a 3 px end tick. Labels 10 px at top 530 under ticks: 0, "<n> min" bold at the end tick, 30/45/60 muted.
- Departure board: 2 px rule at top 640; "Departure" 10 bold + "This proposal at a glance" muted at top 650; an absolutely placed 650 px `<table>` at top 676, label cell 120 px 12.5 muted, value cell bold 20/24, 1 px row rules: Client, Service [Project.Name], Start [Project.StartDate], Value [Fee.Total], Valid until [Proposal.ValidUntil].
- "Prepared by" row at top 950 (10 px); hairline at 1056; web address and "1 / 6" at top 1066.

**P2 Who we are (facsimile).** Header 10 px + 2 px rule at 68. "1.0" AD bold 40 at 72,100, title at 192,100; human sentence 18/26 at 192,158 w480. Hairline-separated blocks numbered 1.1-1.4 in the label col: 1.1 hero figure bold 72 at 186,270 + caption; 1.2 facts as a timetable table at 192,420 (bold 18 value cell w150, 12.5 description); 1.3 services as two text columns (bold names / muted descriptions, 22 px leading); 1.4 a fact drawn as a strip (24 black hour blocks 20x40 step 22 = 24/7 coverage, labels 00/06/12/18/24). Only draw what the fact literally says.

**Flow pages 3-6.** Padding 56/72/64/72; header table with 2 px ink bottom rule; footer: web address + page-number span. Each page opens with a flex row: `.lab` (120) holding "n.0" AD bold 40 + `.col` (530) holding h2 bold 40 and one human sentence 18/26 (keep it to 1 line or 2 full lines, no widows). Then hairline-separated flex rows n.1, n.2... with bold 12.5 number in the label col and h3 18 + body in the content col.
- P3: Context, Outcomes, "How we run it" table (Step / What happens / Rhythm).
- P4 week-tick schedule = native table: Phase | Deliverable | 12 week columns (20 px, header numbers centred) | Timing. Active weeks are `background:#111111` cells, go-live week AD. Survives conversion as editable table cell fills.
- P5: [Fee.Total] bold 64; three tiers as 166 px boxes (1 px hairline, recommended 2 px AD, padding 11 vs 12); fee table with bold 18 total row and 2 px rule.
- P6: terms, 2 px rule, Client / Sender blocks inside the content col (250 + 30 + 250), 8 fields exactly as SKILL.md.

**Critique checks.** Count red elements per page (cover 1, inner pages 1-2). Every left edge is 72 or 192. No caps labels, no serif, no italics, no letter-spacing. Each page has exactly one human sentence. Swap test: the cover scale must show this firm's own SLA or cadence, and the board rows its own delivery model.
**Gotchas.** Every 1 px/2 px rule div on a flow page becomes a small picture (fine, no warning). An absolutely positioned `<table>` on a facsimile page converts cleanly. Lead sentences at 18 px in 530 px wrap at ~55 chars: shorten rather than leave a one-word line.
