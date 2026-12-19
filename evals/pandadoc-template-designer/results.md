# Results: pandadoc-template-designer

## 2026-12-19, skill v0.1.0 (offline suite & public-release audit)

| Suite | Scope | Result | Notes |
| --- | --- | --- | --- |
| `test_build.py` (structure) | `SKILL.md`, 10 recipes, 10 examples | Pass | Frontmatter (`compatibility`, `metadata.visibility: public`) and all 10 direction slugs verified |
| `check_template.py` (examples) | All 10 `references/example-*.html` | 10/10 pass (0 failures) | All 86 legacy `<th>` tags converted to `<td class="hd">`; 0 `<br>` in `<h2>`; all 8 Client/Sender acceptance fields and `'Date signed'` verified |
| `check_template.py` (fixtures) | 1 positive + 5 negative + 4 dynamic leak tests | 10/10 pass | Confirmed detection of `<th>`, `<br>` in `<h2>`, <4.5:1 small-text contrast, missing roles / bare `Date`, clichés/emoji, and private ID/UUID/email/path leaks |
| `scripts/check_public.py` | Full repository | Clean | 0 private IDs, UUIDs, app links, real emails, or home paths |

### Live validation note

- Prior development reruns validated the direction recipes and examples against `html_design_validate` and caught the five cross-direction issues now fixed in v0.1.0 (removing `<th>`, dark-brand `AD` contrast fallback, excluding full-page covers from the empty-space check, defining `INK`, and removing internal test names).
- Live `html_design_validate` / `templates_design_check` via the local `pandadoc-template-design` MCP server requires the staging NATS tunnel on port 14222 (not running during this offline packaging pass). Clean-session live runs for E1–E5 will be recorded here once run against a live PandaDoc MCP connector.
