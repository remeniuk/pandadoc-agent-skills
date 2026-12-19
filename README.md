# PandaDoc agent skills: Gantt charts, branded layouts and more with AI

Experimental **agent skills for the PandaDoc MCP server**. Ask Claude, ChatGPT, Cursor or Codex for a
Gantt chart, a timeline or a branded layout, and get a **native, editable PandaDoc document**, not a
flat PDF. Each skill is a tested recipe: which PandaDoc MCP tools to call, in what order, how to edit
the result in chat, and the gotchas we hit on the way.

> **Unofficial.** Experiments by a PandaDoc product manager. The official PandaDoc plugin and MCP
> connector live in [PandaDoc/mcp-server-guide](https://github.com/PandaDoc/mcp-server-guide). Skills
> that prove themselves here are proposed for the official set.

## Skills

<!-- skills:start -->
_First skills are on the way. Watch or star the repo to get them._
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
