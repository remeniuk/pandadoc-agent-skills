# Results: pandadoc-template-designer

## 2026-12-19, skill v0.1.0 (offline suite + local PandaDoc `mspy_smart_create` compiler validation)

### Offline eval suite

| Suite | Scope | Result | Notes |
| --- | --- | --- | --- |
| `test_build.py` (structure) | `SKILL.md`, 10 recipes, 10 examples | Pass | Frontmatter (`compatibility`, `metadata.visibility: public`) and all 10 direction slugs verified |
| `check_template.py` (examples) | All 10 `references/example-*.html` | 10/10 pass (0 failures) | All 86 legacy `<th>` tags converted to `<td class="hd">`; 0 `<br>` in `<h2>`; all 8 Client/Sender acceptance fields and `'Date signed'` verified |
| `check_template.py` (fixtures) | 1 positive + 5 negative + 4 dynamic leak tests | 10/10 pass | Confirmed detection of `<th>`, `<br>` in `<h2>`, <4.5:1 small-text contrast, missing roles / bare `Date`, clichés/emoji, and private ID/UUID/email/path leaks |
| `scripts/check_public.py` | Full repository | Clean | 0 private IDs, UUIDs, app links, real emails, or home paths |

### Local PandaDoc HTML-to-IR compiler check (`convert_html` + `parse_bundle` + `compile_parsed`, `host=False`)

Ran all 10 updated `references/example-*.html` files (after `<th>` -> `<td class="hd">` conversion) plus `fixtures/valid-minimal.html` directly through PandaDoc's `mspy_smart_create` HTML compiler (WeasyPrint layout engine, `host=False`, no templates created):

| File | Direction / Role | Errors | Warnings | Warning detail |
| --- | --- | --- | --- | --- |
| `example-editorial.html` | 01 Cover Story | 0 | 1 | Flow page 6 natural height (794x631 vs A4) |
| `example-boardroom-exhibit.html` | 02 Boardroom Exhibit | 0 | 1 | Flow page 6 natural height (794x709 vs A4) |
| `example-swiss-timetable.html` | 03 Swiss Timetable | 0 | 1 | Flow page 6 natural height (794x676 vs A4) |
| `example-blueprint-sheet.html` | 04 Blueprint Sheet | 0 | 3 | Flow pages 3–4 (650x1123) & page 6 (794x691) vs A4 |
| `example-soft-bento.html` | 05 Soft Bento | 0 | 1 | Flow page 6 natural height (794x653 vs A4) |
| `example-open-letter.html` | 06 Open Letter | 0 | 1 | Flow page 6 natural height (794x765 vs A4) |
| `example-counsels-brief.html` | 07 Counsel's Brief | 0 | 1 | Flow page 6 natural height (794x751 vs A4) |
| `example-studio-monograph.html` | 08 Studio Monograph | 0 | 3 | Flow pages 3–4 (650x1123) & page 6 (794x651) vs A4 |
| `example-clinical-chart.html` | 09 Clinical Chart | 0 | 2 | Flow page 3 (650x1123) & page 6 (794x807) vs A4 |
| `example-signal-console.html` | 10 Signal Console | 0 | 1 | Flow page 6 natural height (794x699 vs A4) |
| `fixtures/valid-minimal.html` | Positive eval fixture | 0 | 0 | Clean (0 errors, 0 warnings after adding `.page.flow` wrapper) |

All 11/11 files compiled with **0 errors** and **0 table, CSS, font, token, or field warnings**. The only warnings on the 10 examples are WeasyPrint's natural flow-page dimensions on non-facsimile pages.

### Live MCP / staging note

- After refreshing AWS SSO, `kubectl` connected to the staging namespace, where the NATS pod (`nats-0`) and 497/498 pods were `SchedulingGated` (hibernated during off-hours), so `kubectl port-forward svc/nats 14222:4222` could not attach to a running pod. Clean-session live runs for E1–E5 will be recorded here once run against an awake staging environment or live PandaDoc MCP connector.
