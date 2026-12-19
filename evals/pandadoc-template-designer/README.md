# Evals: pandadoc-template-designer

Five end-to-end eval cases across five distinct design directions (`cases.json`), plus an offline
HTML rule checker (`check_template.py`) and automated regression suite (`test_build.py`).

| Case | Direction | Industry | What it tests |
| --- | --- | --- | --- |
| E1 | 04 Blueprint Sheet | Structural engineering | Auto-selection, full-bleed dark drawing cover, no serif, zero `<th>`, 8 role fields |
| E2 | 07 Counsel's Brief | Corporate law | Auto-selection, paper-only palette, numbered clauses, WCAG 4.5:1 small accent text |
| E3 | 02 Boardroom Exhibit | Enterprise SaaS | Named direction, styled `<p>` action titles (no `<br>` in `<h2>`), sourced numbers only |
| E4 | 10 Signal Console | Cyber security / MDR | Auto-selection, dark facsimile + light flow contrast darkening, monospace + Helvetica |
| E5 | 05 Soft Bento | HR tech SaaS | Auto-selection, TINT ground, tile grid, WCAG 4.5:1 contrast on white tiles |

## Offline tests

Run without any PandaDoc connection:

```bash
python3 evals/pandadoc-template-designer/test_build.py
```

`test_build.py` validates:
- `SKILL.md` frontmatter and all 10 direction recipes + 10 bundled example HTMLs;
- Every bundled `references/example-*.html` passes `check_template.py` with 0 failures;
- Positive and negative fixtures in `fixtures/` (`<th>` header cells, `<br>` in `<h2>`, low WCAG contrast on small text, missing acceptance fields / bare `"Date"` placeholder, banned clichés & emoji, and dynamic private-leak checks).

## Live run (clean session)

1. Open a fresh agent session with only the PandaDoc MCP connector (with HTML design tools enabled) and this skill loaded.
2. Run each prompt from `cases.json`.
3. Save the validated HTML and run:
   ```bash
   python3 evals/pandadoc-template-designer/check_template.py out.html --direction <slug>
   ```
4. Confirm `html_design_validate` returned 0 errors / 0 warnings and score each line of `visual_rubric` in `cases.json` against the PandaDoc template preview. Record results in `results.md`.
