#!/usr/bin/env python3
"""Offline checks of scripts/build_gantt.py on every plan shape the skill supports.

Run: python3 evals/pandadoc-gantt-chart/test_build.py   (prints one line per case, exit 1 on failure)
The shapes come from how real proposals and SOWs write plans: relative weeks, 30-day blocks,
days from signing, chains of durations with ranges, milestones, calendar months.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "skills" / "pandadoc-gantt-chart" / "scripts"))
import build_gantt  # noqa: E402

NBSP = "\u00a0"
STYLE = {"header_bg": "#1E4D3A", "bar_colors": ["#1E4D3A", "#C8873A"], "divider_color": "#D7E3DC"}
LAYOUT = {"content_width": 688, "space_em": 0.25}


def spec(tasks, **kw):
    return {"container_uuid": "<page column uuid>", "index": 1,
            "style": STYLE, "layout": LAYOUT, "tasks": tasks, **kw}


CASES = [
    # name, spec, expected unit, axis, columns, {task: (first col, last col)}
    ("relative weeks", spec([{"name": "Discovery", "from": 1, "to": 2, "in": "week"},
                             {"name": "Build", "from": 3, "to": 6, "in": "week"},
                             {"name": "Handover", "from": 7, "to": 7, "in": "week"}]),
     "week", "relative", 7, {"Discovery": (1, 2), "Build": (3, 6), "Handover": (7, 7)}),
    ("30-day blocks", spec([{"name": "Foundation", "from": 1, "to": 30, "in": "day"},
                            {"name": "Growth", "from": 31, "to": 60, "in": "day"},
                            {"name": "Scale", "from": 61, "to": 90, "in": "day"}]),
     "month", "relative", 3, {"Foundation": (1, 1), "Growth": (2, 2), "Scale": (3, 3)}),
    ("30-day blocks on weeks", spec([{"name": "Foundation", "from": 1, "to": 30, "in": "day"},
                                     {"name": "Growth", "from": 31, "to": 60, "in": "day"},
                                     {"name": "Scale", "from": 61, "to": 90, "in": "day"}], scale={"unit": "week"}),
     "week", "relative", 13, {"Foundation": (1, 5), "Growth": (5, 9), "Scale": (9, 13)}),
    ("30-day blocks as months", spec([{"name": "Foundation", "from": 1, "to": 30, "in": "day"},
                                      {"name": "Growth", "from": 31, "to": 60, "in": "day"},
                                      {"name": "Scale", "from": 61, "to": 90, "in": "day"}],
                                     scale={"unit": "month"}),
     "month", "relative", 3, {"Foundation": (1, 1), "Growth": (2, 2), "Scale": (3, 3)}),
    ("days from signing", spec([{"name": "Signed", "at": 0, "in": "day"},
                                {"name": "Setup", "from": 1, "to": 2, "in": "day"},
                                {"name": "Creative", "from": 3, "to": 5, "in": "day"},
                                {"name": "Launch", "from": 6, "to": 7, "in": "day"}]),
     "day", "relative", 8, {"Signed": (1, 1), "Setup": (2, 3), "Creative": (4, 6), "Launch": (7, 8)}),
    ("chain with ranges", spec([{"name": "Shop drawings", "duration": [5, 7], "in": "day", "business": True},
                                {"name": "Fabrication", "duration": [2, 4], "in": "week"},
                                {"name": "Installation", "duration": 1, "in": "week"},
                                {"name": "Walkthrough", "at": "end"}], range_style="tail"),
     "week", "relative", 7, {"Shop drawings": (1, 2), "Fabrication": (2, 6), "Installation": (6, 7),
                             "Walkthrough": (7, 7)}),
    ("end of week milestone", spec([{"name": "Build", "from": 1, "to": 10, "in": "week"},
                                    {"name": "Go-live", "at": 12, "in": "week", "edge": "end"}]),
     "week", "relative", 12, {"Build": (1, 10), "Go-live": (12, 12)}),
    ("dated milestones", spec([{"name": "Engagement begins", "at": "2027-07-13"},
                               {"name": "Design", "start": "2027-07-13", "end": "2027-07-16"},
                               {"name": "R1 package", "at": "2027-07-15"},
                               {"name": "Renderings", "at": "2027-07-17"},
                               {"name": "Revisions", "start": "2027-07-18", "end": "2027-07-30"}]),
     "day", "calendar", 18, {"Engagement begins": (1, 1), "Design": (1, 4), "Revisions": (6, 18)}),
    ("calendar months", spec([{"name": "Prototype", "start": "2027-01-01", "end": "2027-02-28"},
                              {"name": "Pilot", "start": "2027-03-01", "end": "2027-04-30"},
                              {"name": "Expand", "start": "2027-07-15", "end": "2027-12-31"}]),
     "month", "calendar", 12, {"Prototype": (1, 2), "Pilot": (3, 4), "Expand": (7, 12)}),
    ("legacy weeks", spec([{"name": "A", "start": "2027-03-01", "end": "2027-03-19"},
                           {"name": "B", "start_week": 3, "end_week": 6}], start="2027-03-01", weeks=12),
     "week", "calendar", 12, {"A": (1, 3), "B": (3, 6)}),
]


def bar_cols(table, lead):
    got = {}
    for r in table["rows"][2:]:
        col = 0
        name = r["cells"][0]["content"]["paragraphs"][0]["segments"][0]["text"]
        for c in r["cells"]:
            span = c.get("col_span", 1)
            if span == 0:
                continue
            segs = [s for p in c["content"]["paragraphs"] for s in p["segments"]]
            if any(s.get("background_color") or s["text"] == "◆" for s in segs):
                got[name] = (col - lead + 1, col - lead + span)
                width = sum(len(s["text"]) for s in segs)
                got[name + "#width"] = width
            col += span
    return got


def main():
    bad = 0
    for name, sp, unit, axis, ncols, want in CASES:
        ops, report = build_gantt.build(json.loads(json.dumps(sp)))
        t = ops[0]["arguments"]["blocks"][0]["block"]["table"]
        head = report[0]
        lead = 2
        errs = []
        if (head["unit"], head["axis"], head["columns"]) != (unit, axis, ncols):
            errs.append(f"scale {head['unit']}/{head['axis']}/{head['columns']} != {unit}/{axis}/{ncols}")
        n = len(t["rows"][0]["cells"])
        if any(len(r["cells"]) != n for r in t["rows"]):
            errs.append("rows have different cell counts")
        if abs(sum(t["widths"]) - 100) > 0.01:
            errs.append(f"widths sum {sum(t['widths'])}")
        got = bar_cols(t, lead)
        for task, cols in want.items():
            if got.get(task) != cols:
                errs.append(f"{task}: cols {got.get(task)} != {cols}")
        # nothing may be wider than its cell can hold on one line
        col_px = head["col_px"]
        for task in (k for k in got if not k.endswith("#width")):
            a, b = got[task]
            inner = (b - a + 1) * col_px - 16
            if got[task + "#width"] * 0.25 * float(head["bar_size"]) > inner:
                errs.append(f"{task}: bar wider than its cell")
        print(("ok   " if not errs else "FAIL ") + name + ("" if not errs else ": " + "; ".join(errs)))
        bad += bool(errs)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
