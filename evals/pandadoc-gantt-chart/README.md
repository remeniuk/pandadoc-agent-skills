# Evals: pandadoc-gantt-chart

Four cases on three branded fixture documents (`fixtures/*.html`, invented companies). Each case is a
user prompt run in a clean session that has only the PandaDoc connector and this skill.

| Case | Fixture | What it tests |
| --- | --- | --- |
| E1 | A: Georgia, green table header, row dividers | Insert under a named section from dates in the prompt; copy header fill and dividers from the existing table |
| E2 | B: Arial, navy headings, teal table header | Tasks given as week numbers; sans-serif theme (wider spaces) |
| E3 | C: Georgia, purple headings, no tables | Dates read from a bulleted list in the document; style from headings only; list kept |
| E4 | A after E1 | Edit: move two bars, extend the timeline, recolour one bar; still one chart |

## Run

1. Create each fixture: `html_design_validate` with the HTML, then `documents_create_from_html_design`
   with the name from `cases.json`.
2. Run each prompt in a fresh agent session with the skill loaded. E4 runs on E1's result.
3. Save `content_get(get_document)` → `data` of the result as JSON and check it:
   `python3 check_gantt.py doc.json E1-insert-from-prompt`
4. Look at `documents_page_preview` and score the `visual_rubric` in `cases.json` (pass/fail each line).

A case passes when every scripted check passes and every rubric line passes. Record results in
`results.md` with the date and model.
