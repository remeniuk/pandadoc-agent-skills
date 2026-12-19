#!/usr/bin/env python3
"""Render the skills table in README.md from gallery/skills.yaml.

Usage: python3 scripts/build_gallery.py          # rewrite README
       python3 scripts/build_gallery.py --check  # exit 1 if README is stale
Needs PyYAML (pip install pyyaml).
"""
import pathlib
import sys

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
START, END = "<!-- skills:start -->", "<!-- skills:end -->"
BADGE = {"experimental": "🧪 experimental", "stable": "✅ stable", "upstreamed": "⬆️ in official plugin"}


def table(skills):
    if not skills:
        return "_First skills are on the way. Watch or star the repo to get them._"
    rows = ["| Skill | What it does | Try asking | Status |", "| --- | --- | --- | --- |"]
    for s in skills:
        name = s["name"]
        missing = [k for k in ("title", "summary", "prompt", "status") if k not in s]
        if missing:
            sys.exit(f"gallery/skills.yaml: {name} is missing {missing}")
        if not (ROOT / "skills" / name / "SKILL.md").exists() and s["status"] != "upstreamed":
            sys.exit(f"gallery/skills.yaml: skills/{name}/SKILL.md not found")
        rows.append(f"| [**{s['title']}**](skills/{name}/) | {s['summary']} | “{s['prompt']}” | {BADGE.get(s['status'], s['status'])} |")
    rows.append("")
    for s in skills:
        if s.get("media"):
            rows.append(media_block(s))
    return "\n".join(rows)


def media_block(s):
    """Screenshot grid for one skill: a before/after pair, then examples, 2 per row."""
    out = [f"### {s['title']}", ""]
    for m in s["media"]:
        for key in ("before", "after", "image"):
            if key in m and not (ROOT / m[key]).exists():
                sys.exit(f"gallery/skills.yaml: {s['name']}: {m[key]} not found")
    cells = []
    for m in s["media"]:
        if "before" in m:
            for key, label in (("before", "Before"), ("after", "After")):
                cells.append(f'<td width="50%"><img src="{m[key]}" alt="{m["alt"]} ({label.lower()})"><br>'
                             f'<sub><b>{label}.</b> {m["caption"] if key == "after" else m.get("before_caption", "")}</sub></td>')
        else:
            cells.append(f'<td width="50%"><img src="{m["image"]}" alt="{m["alt"]}"><br><sub>{m["caption"]}</sub></td>')
    out.append("<table>")
    for i in range(0, len(cells), 2):
        out.append("<tr>" + "".join(cells[i:i + 2]) + "</tr>")
    out.append("</table>")
    out.append("")
    return "\n".join(out)


def main(check):
    data = yaml.safe_load((ROOT / "gallery" / "skills.yaml").read_text()) or {}
    text = README.read_text()
    head, rest = text.split(START, 1)
    _, tail = rest.split(END, 1)
    new = f"{head}{START}\n{table(data.get('skills') or [])}\n{END}{tail}"
    if check:
        if new != text:
            print("README skills table is stale: run python3 scripts/build_gallery.py")
            return 1
        print("build_gallery: README up to date")
        return 0
    README.write_text(new)
    print("README updated")
    return 0


if __name__ == "__main__":
    sys.exit(main("--check" in sys.argv))
