# Results: pandadoc-process-steps 0.1.0 (2026-12-19)

Clean subagent sessions on Sonnet, each with only this skill and the PandaDoc connector.

| Case | Layout | Checker | Visual rubric | Notes |
| --- | --- | --- | --- | --- |
| P1 strip, next steps | strip, 4 teal tiles | 11/11 | 4/4 | Inserted above the heading first; fixed with move_content. SKILL now gives the index rule. |
| P2 cards, method | cards 3 x 2 | 8/10 → fixed | 3/4 → fixed | Checker wanted the accent as a fill (cards use it on numbers) and a font the body does not carry; checker and font rules fixed. Script now puts the document's font_size on every segment. |
| P3 timeline from prose | timeline, 9 rows | 10/10 | 3/3 | Agent wrote filler detail lines; SKILL now says title alone is fine. |
| P4 cycle | strip + note | 5/5 | 2/2 | Reply says a circle is not possible. Tiles now show the number alone (no "›"); `cycle: true` marks the last one with ↻. |

The checker ran on documents rebuilt by the agents from their own reads, not raw exports; each run was
also confirmed in the page preview. `test_build.py`: 35/35.
