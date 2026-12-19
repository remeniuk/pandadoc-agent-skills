# Evals: pandadoc-process-steps

Four cases on three fixture documents (`fixtures/*.html`, invented companies). Each case is a user prompt
run in a clean session that has only the PandaDoc connector and this skill.

| Case | Fixture | What it tests |
| --- | --- | --- |
| P1 | A: Arial, teal, "Next steps" numbered list with weeks | Strip; teal from the document; weeks kept; the old list removed as asked |
| P2 | B: Georgia, burgundy, six headed steps with bullets | Cards 3 x 2; Georgia carried; every bullet kept; nothing invented |
| P3 | C: nine phases written as one paragraph with months | Timeline; phases pulled from prose in order; dates on the right; paragraph kept |
| P4 | A, steps given in the prompt, asked for a cycle | Strip or timeline; the reply says a circle is not possible and how the repeat is shown |

Why: in a sample of ~220 production documents, process diagrams were the second most common thing
pasted as a picture (after spreadsheet screenshots): numbered method cards, step strips, cycles and
hub-and-spoke diagrams. Only linear steps can be rebuilt natively; the skill says so for the rest.

`test_build.py` checks the builder offline (no PandaDoc calls).

## Run

1. Create each fixture: `html_design_validate` with the HTML, then `documents_create_from_html_design`
   with the name from `cases.json`.
2. Run each prompt in a fresh agent session with the skill loaded.
3. Save `content_get(get_document)` → `data` as JSON and check it:
   `python3 check_process_steps.py doc.json P1-strip-next-steps`
4. Look at `documents_page_preview` and score the `visual_rubric` (pass/fail each line).
