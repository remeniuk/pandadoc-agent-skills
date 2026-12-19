# PandaDoc agent skills: Gantt charts, spreadsheet tables, process steps and more with AI

Experimental **agent skills for the PandaDoc MCP server**. Ask Claude, ChatGPT, Cursor or Codex for a
Gantt chart, an Excel table with live totals, or a process diagram, and get **native,
editable PandaDoc content**, not a pasted screenshot or a flat PDF. Each skill is a tested recipe: which PandaDoc MCP tools to call, in what order, how to edit
the result in chat, and the gotchas we hit on the way.

> **Unofficial.** Experiments by a PandaDoc product manager. The official PandaDoc plugin and MCP
> connector live in [PandaDoc/mcp-server-guide](https://github.com/PandaDoc/mcp-server-guide). Skills
> that prove themselves here are proposed for the official set.

## Skills

<!-- skills:start -->
| Skill | Try asking | Status |
| --- | --- | --- |
| [**Gantt chart in a PandaDoc document**](skills/pandadoc-gantt-chart/)<br>Adds a project timeline with filled bars to an existing proposal or SOW, in the document's own colours and table style. Native table, editable in PandaDoc.<br><br><table><tr><td><a href="gallery/media/pandadoc-gantt-chart/before-list.webp"><img src="gallery/media/pandadoc-gantt-chart/before-list.webp" width="360" alt="Onboarding plan whose phase list becomes a Gantt chart in the document's colours (before)"></a></td><td>→</td><td><a href="gallery/media/pandadoc-gantt-chart/after-list.webp"><img src="gallery/media/pandadoc-gantt-chart/after-list.webp" width="360" alt="Onboarding plan whose phase list becomes a Gantt chart in the document's colours (after)"></a></td></tr></table> | “Turn the implementation timeline into a Gantt chart right below the list.” | 🧪 experimental |
| [**Spreadsheet → native PandaDoc table, formulas kept**](skills/pandadoc-spreadsheet-table/)<br>Turns an Excel or Google Sheets range, a CSV or a table screenshot into an editable table with the sheet's merges, fills and number formats. Formulas are kept in the document, so changing an input recomputes every total.<br><br><table><tr><td><a href="gallery/media/pandadoc-spreadsheet-table/before-sheet.webp"><img src="gallery/media/pandadoc-spreadsheet-table/before-sheet.webp" width="360" alt="Budget workbook with merged headers and formulas rebuilt as a native PandaDoc table with live totals (before)"></a></td><td>→</td><td><a href="gallery/media/pandadoc-spreadsheet-table/after-table.webp"><img src="gallery/media/pandadoc-spreadsheet-table/after-table.webp" width="360" alt="Budget workbook with merged headers and formulas rebuilt as a native PandaDoc table with live totals (after)"></a></td></tr></table> | “Put the budget from budget.xlsx into the proposal under Budget, and keep the totals live.” | 🧪 experimental |
| [**Process steps without a pasted diagram**](skills/pandadoc-process-steps/)<br>Turns a list of steps, phases or next steps into a native step strip, step cards or vertical timeline in the document's own colours, instead of a process picture nobody can edit.<br><br><table><tr><td><a href="gallery/media/pandadoc-process-steps/before-list.webp"><img src="gallery/media/pandadoc-process-steps/before-list.webp" width="360" alt="Proposal whose numbered next steps become coloured step tiles in the proposal's teal (before)"></a></td><td>→</td><td><a href="gallery/media/pandadoc-process-steps/after-strip.webp"><img src="gallery/media/pandadoc-process-steps/after-strip.webp" width="360" alt="Proposal whose numbered next steps become coloured step tiles in the proposal's teal (after)"></a></td></tr></table> | “Turn the Next steps list into a visual step graphic and remove the plain list.” | 🧪 experimental |
<!-- skills:end -->

## Install

1. Connect the official PandaDoc MCP server to your assistant:
   [setup guide](https://github.com/PandaDoc/mcp-server-guide#installation--setup).
2. Add these skills.

**Claude Code**

```text
/plugin marketplace add remeniuk/pandadoc-agent-skills
/plugin install pandadoc-agent-skills@pandadoc-agent-skills
```

**Claude Desktop / claude.ai**: download a skill folder from [`skills/`](skills/) as a zip and upload
it in Settings → Capabilities → Skills.

**Other assistants** (Codex, Cursor, Copilot): copy a skill folder into your assistant's skills
directory. The format follows the open Agent Skills layout (`SKILL.md` plus optional `scripts/`,
`references/`, `assets/`, `examples/`).

## How a skill is made

Built in a private lab against a real PandaDoc account → checked with page previews → written up
without any account data → tested in a clean session ([evals](evals/)) → published here with a
before/after and a short GIF.

## Contributing

Ideas and recipes are welcome: open an issue with what you tried to build in PandaDoc and where it
broke. Start new skills from [`templates/SKILL.template.md`](templates/SKILL.template.md); name them
`<object>-<technique>` (for example `gantt-shaded-cells`). Before a PR run:

```bash
python3 scripts/check_public.py && python3 scripts/build_gallery.py --check
```

## License

[MIT](LICENSE)
