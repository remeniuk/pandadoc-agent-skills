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
    # An HTML table: GitHub keeps td width, so the picture gets half the row instead of what the text leaves.
    rows = ["<table>", '<tr><th width="50%">Skill</th><th width="50%">Result</th></tr>']
    for s in skills:
        name = s["name"]
        missing = [k for k in ("title", "summary", "prompt", "status") if k not in s]
        if missing:
            sys.exit(f"gallery/skills.yaml: {name} is missing {missing}")
        if not (ROOT / "skills" / name / "SKILL.md").exists() and s["status"] != "upstreamed":
            sys.exit(f"gallery/skills.yaml: skills/{name}/SKILL.md not found")
        text = (f'<a href="skills/{name}/"><b>{s["title"]}</b></a><br><br>{s["summary"]}<br><br>'
                f"<b>Try asking:</b> “{s['prompt']}”<br><br>{BADGE.get(s['status'], s['status'])}")
        rows.append(f'<tr><td width="50%" valign="top">{text}</td><td width="50%">{shots(s)}</td></tr>')
    return "\n".join(rows + ["</table>"])


def shots(s):
    """Before and after thumbnails for the table cell; each links to the full image."""
    m = s.get("media") or {}
    if not m:
        return ""
    for key in ("before", "after"):
        if not (ROOT / m[key]).exists():
            sys.exit(f"gallery/skills.yaml: {s['name']}: {m[key]} not found")
    img = lambda key: f'<a href="{m[key]}"><img src="{m[key]}" width="100%" alt="{m["alt"]}"></a>'
    return img("after")   # the result only; "before" stays in skills.yaml for the skill pages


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
