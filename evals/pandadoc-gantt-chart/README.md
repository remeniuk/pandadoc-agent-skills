# Evals: pandadoc-gantt-chart

Nine cases on eight branded fixture documents (`fixtures/*.html`, invented companies). Each case is a
user prompt run in a clean session that has only the PandaDoc connector and this skill.

| Case | Fixture | What it tests |
| --- | --- | --- |
| E1 | A: Georgia, green table header, row dividers | Insert under a named section from dates in the prompt; copy header fill and dividers from the existing table |
| E2 | B: Arial, navy headings, teal table header | Tasks given as week numbers; sans-serif theme (wider spaces) |
| E3 | C: Georgia, purple headings, no tables | Dates read from a bulleted list in the document; style from headings only; list kept |
| E4 | A after E1 | Edit: move two bars, extend the timeline, recolour one bar; still one chart |
| E5 | D: Helvetica, navy, plan table in relative weeks | Relative axis (Week 1–12, no invented dates); a go-live milestone |
| E6 | E: Georgia, teal, 30-day blocks in a list | "Days 1–30 / 31–60 / 61–90": 13 weeks or 3 months, both accepted |
| E7 | F: Arial, light-blue table header, Day 0–10 table | Day scale from signing, zero-based; a report milestone |
| E8 | G: Arial, amber, contractor quote | Chain of durations with ranges ("5–7 business days", "2–4 weeks") and a walkthrough |
| E9 | H: Georgia, rust, phases with no durations | Must ask for durations instead of inventing them; no chart |

The plan shapes in E5–E9 follow how real proposals and SOWs write timelines: in a sample of trial
uploads most plans were relative (weeks ~45 %, months or 30-day blocks ~20 %, days ~10 %), with
chains of durations, phase-only plans and calendar dates making up the rest; no quarters.

`test_build.py` checks the generator offline on each plan shape (no PandaDoc calls).

## Run

1. Create each fixture: `html_design_validate` with the HTML, then `documents_create_from_html_design`
   with the name from `cases.json`.
2. Run each prompt in a fresh agent session with the skill loaded. E4 runs on E1's result.
3. Save `content_get(get_document)` → `data` of the result as JSON and check it:
   `python3 check_gantt.py doc.json E1-insert-from-prompt`
4. Look at `documents_page_preview` and score the `visual_rubric` in `cases.json` (pass/fail each line).

A case passes when every scripted check passes and every rubric line passes. Record results in
`results.md` with the date and model.
