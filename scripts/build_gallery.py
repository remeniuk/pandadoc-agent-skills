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
    rows = ["| Skill | Try asking | Status |", "| --- | --- | --- |"]
    for s in skills:
        name = s["name"]
        missing = [k for k in ("title", "summary", "prompt", "status") if k not in s]
        if missing:
            sys.exit(f"gallery/skills.yaml: {name} is missing {missing}")
        if not (ROOT / "skills" / name / "SKILL.md").exists() and s["status"] != "upstreamed":
            sys.exit(f"gallery/skills.yaml: skills/{name}/SKILL.md not found")
        cell = f"[**{s['title']}**](skills/{name}/)<br>{s['summary']}"
        if shots(s):
            cell += f"<br><br>{shots(s)}"
        rows.append(f"| {cell} | “{s['prompt']}” | {BADGE.get(s['status'], s['status'])} |")
    return "\n".join(rows)


def shots(s):
    """Before and after thumbnails for the table cell; each links to the full image."""
    m = s.get("media") or {}
    if not m:
        return ""
    for key in ("before", "after"):
        if not (ROOT / m[key]).exists():
            sys.exit(f"gallery/skills.yaml: {s['name']}: {m[key]} not found")
    img = lambda key: f'<a href="{m[key]}"><img src="{m[key]}" width="360" alt="{m["alt"]} ({key})"></a>'
    # A one-row inner table keeps before and after side by side; a plain cell wraps them under each other.
    return f"<table><tr><td>{img('before')}</td><td>→</td><td>{img('after')}</td></tr></table>"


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
