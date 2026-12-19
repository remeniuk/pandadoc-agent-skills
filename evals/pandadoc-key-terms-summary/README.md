# Evals: pandadoc-key-terms-summary

Four cases on three branded fixture documents (`fixtures/*.html`, invented companies). Each case is a
user prompt run in a clean session that has only the PandaDoc connector and this skill.

| Case | Fixture | What it tests |
| --- | --- | --- |
| K1 | A: Arial, navy fees table, red accent, numbered sections | Full box with groups; notice deadline worked out (Dec 30, 2028) and in the accent; term value; § references |
| K2 | B: Georgia, plum headings, no tables, unnumbered sections | No auto-renewal: the end date is the highlight; references are heading names; nothing invented (no liability cap) |
| K3 | C: Helvetica letter with few terms | Short flat list, no reference column, closing line says "letter"; does not invent a term, law or cap; reply names what is missing |
| K4 | A after K1 | Terms change (36 months, $5,200): agreement and box updated, dates and total worked out again, still one box |

The terms follow what agreements in a sample of real documents state most often: payment terms and
deposits (~30 %), scope and exclusions (~20–28 %), renewal and notice periods (~15–18 %).

`test_build.py` checks the date sums and the table builder offline (no PandaDoc calls).

## Run

1. Create each fixture: `html_design_validate` with the HTML, then `documents_create_from_html_design`
   with the name from `cases.json`.
2. Run each prompt in a fresh agent session with the skill loaded. K4 runs on K1's result.
3. Save `content_get(get_document)` → `data` of the result as JSON and check it:
   `python3 check_key_terms.py doc.json K1-msp-full`
4. Look at `documents_page_preview` and score the `visual_rubric` in `cases.json` (pass/fail each line).
