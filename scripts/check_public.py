#!/usr/bin/env python3
"""Fail if anything that must stay private would be published.

Blocks: PandaDoc document/template ids (22-char mixed-case tokens), UUIDs,
links into the PandaDoc app, e-mail addresses, and local home paths.
Usage: python3 scripts/check_public.py [paths...]   (default: whole repo)
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKIP_DIRS = {".git", "node_modules", "dist", "__pycache__"}
TEXT_EXT = {".md", ".json", ".yaml", ".yml", ".py", ".html", ".txt", ".js", ".mjs", ".ts", ".css", ".svg"}
ALLOW_EMAIL = re.compile(r"(noreply@|@example\.(com|org)|@users\.noreply\.github\.com)")

CHECKS = [
    ("doc id", re.compile(r"(?<![A-Za-z0-9_/.-])(?=[A-Za-z0-9]{22}(?![A-Za-z0-9_-]))(?=[^ ]*[a-z])(?=[^ ]*[A-Z])(?=[^ ]*[0-9])[A-Za-z0-9]{22}")),
    ("uuid", re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b", re.I)),
    ("app link", re.compile(r"app\.pandadoc\.com/a/#/(documents|templates)", re.I)),
    ("email", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")),
    ("home path", re.compile(r"/Users/[A-Za-z0-9._-]+/|/home/[A-Za-z0-9._-]+/")),
]


def files(args):
    roots = [pathlib.Path(a) for a in args] or [ROOT]
    for r in roots:
        items = [r] if r.is_file() else r.rglob("*")
        for p in items:
            if p.is_file() and p.suffix.lower() in TEXT_EXT and not SKIP_DIRS & set(p.parts):
                yield p


def main(argv):
    me = pathlib.Path(__file__).resolve()
    hits = 0
    for p in files(argv):
        if p.resolve() == me:
            continue
        for n, line in enumerate(p.read_text(errors="ignore").splitlines(), 1):
            for label, rx in CHECKS:
                for m in rx.finditer(line):
                    if label == "email" and ALLOW_EMAIL.search(m.group(0)):
                        continue
                    hits += 1
                    print(f"{p.relative_to(ROOT) if p.is_relative_to(ROOT) else p}:{n}: {label}: {m.group(0)[:12]}...")
    if hits:
        print(f"\n{hits} private value(s) found. Replace them with placeholders before publishing.")
        return 1
    print("check_public: clean")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
