# Results: pandadoc-key-terms-summary

## 2026-12-19, skill v0.1.0 (K1, K2, K3, K4) and v0.1.1 (K3 rerun)

| Case | Model | Scripted checks | Visual rubric | Calls | Notes |
| --- | --- | --- | --- | --- | --- |
| K1 full contract | Opus (author, lab) | 18/18 (on the built table) | 5/5 | 1 create | 15 terms in 3 groups; Dec 30, 2028 in the red accent; $125,300 term value |
| K2 retainer, no renewal | Opus (clean subagent) | by reading: all pass | 4/4 | 1 create | Jul 31, 2027 end date highlighted in amber accent; heading names as references (ref column widened by hand); no liability row |
| K3 sparse letter | Sonnet (clean subagent) | 2 fail | 2/3 | 1 create | Invented "Para 4" references; closing line said "agreement" for a letter. Fixed in v0.1.1 |
| K3 rerun on the K3 result | Sonnet (clean subagent) | by reading: all pass | 3/3 | delete + create | Treated the old box as an update; 2 columns, no references; Included / Not included / Your duties rows; closing line says "letter" |
| K4 terms change | Opus (author, lab) | by reading: all pass | 3/3 | replace_text + delete + create | 36 months and $5,200 in the clauses and the box; Feb 28, 2030 / Dec 30, 2029 / $193,700; one box |

Live runs were checked by reading `content_get` and the preview; `check_key_terms.py` was validated on a
document built from the K1 spec (a subagent cannot save MCP output to a file without retyping it).
`test_build.py`: 21/21 offline.

Feedback folded into v0.1.1: references follow the document (§ numbers, heading names, or none);
`layout.ref_pct`; Scope rows (included, excluded, the other side's duties) and Ownership; "Term ends" row
when nothing renews; flat list format; `doc_noun` for the closing line; preview scale 1.5×; header text
fallback with no table; `--help` works after a subcommand.

Open: the payload (~18 KB for 15 rows) is pasted into the tool call by hand, as with the Gantt skill.
