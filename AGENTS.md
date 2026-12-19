# Agent notes: pandadoc-agent-skills

Public repo (github.com/remeniuk/pandadoc-agent-skills). Everything here is published.

- Never commit real PandaDoc document/template ids, block uuids, app links, e-mails or customer content.
  Real ids live only in the private lab ~/work/content/pandadoc-html-library. Run
  `python3 scripts/check_public.py` before every commit.
- Skill layout must stay compatible with pandadoc-space/agentic-external-assets (official catalog):
  `skills/<name>/SKILL.md` (+ scripts/ references/ assets/ examples/), frontmatter `name`, `description`,
  `compatibility`, `metadata.visibility: public`. No `evals/` inside a skill folder; evals go to `evals/`.
- Names: `<object>-<technique>`, lowercase-hyphen, = folder name.
- Per skill: lab -> page preview -> SKILL.md without ids -> eval in clean session -> media
  (brand rules + brand-review) -> gallery/skills.yaml + build_gallery.py -> CHANGELOG -> tag -> post.
- No pushes without Vasil's ask. Push uses his personal GitHub account `remeniuk`, not the `_pdgh` one.
