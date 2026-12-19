#!/usr/bin/env python3
"""Offline checks of build_process_steps.py (no PandaDoc calls). Run: python3 test_build.py"""
import copy
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
SKILL = HERE.parents[1] / "skills" / "pandadoc-process-steps"
sys.path.insert(0, str(SKILL / "scripts"))
import build_process_steps as p  # noqa: E402

ok = fail = 0


def t(name, cond):
    global ok, fail
    print(("PASS " if cond else "FAIL ") + name)
    ok, fail = ok + bool(cond), fail + (not cond)


def table(ops):
    a = ops[0]["arguments"]
    if "blocks" in a:
        return a["blocks"][0]["block"]["table"]
    return a["edit"]["pages"][0]["blocks"][-1]["table"]


def texts(cell):
    out = []
    for para in cell["content"]["paragraphs"]:
        for item in para.get("items", [para]):
            out.append("".join(s.get("text", "") for s in item.get("segments", [])))
    return out


base = json.load(open(SKILL / "assets" / "example-spec.json"))

# auto choice
t("4 short steps with dates -> strip", p.choose(base)[0] == "strip")
six = copy.deepcopy(base)
six["steps"] = [{"title": f"Step number {i} of the method", "points": ["a", "b"]} for i in range(6)]
t("6 steps with points -> cards", p.choose(six)[0] == "cards")
long = copy.deepcopy(base)
long["steps"] = [{"title": f"Phase {i}", "text": "x" * 160} for i in range(4)]
t("long step text -> timeline", p.choose(long)[0] == "timeline")
many = copy.deepcopy(base)
many["steps"] = [{"title": f"S{i}"} for i in range(11)]
t("11 steps -> timeline", p.choose(many)[0] == "timeline")

# shapes
for layout in p.LAYOUTS:
    spec = copy.deepcopy(base)
    spec["layout"] = layout
    tb = table(p.build(spec))
    n = len(tb["widths"])
    t(f"{layout}: every row has one cell per column", all(len(r["cells"]) == n for r in tb["rows"]))
    t(f"{layout}: widths add to 100 and are positive", abs(sum(tb["widths"]) - 100) < 0.05 and min(tb["widths"]) > 0)
    t(f"{layout}: hidden header row first", tb["rows"][0]["kind"] == "header" and tb["show_header"] is False)
    allt = [x for r in tb["rows"] for c in r["cells"] for x in texts(c)]
    t(f"{layout}: titles in order", [x for x in allt if x in ("Kickoff", "Discovery", "Build", "Launch")]
      == ["Kickoff", "Discovery", "Build", "Launch"])
    t(f"{layout}: every cell sets all four borders (no default grid)",
      all(all(f"border_{s}_style" in c.get("style", {}) for s in ("left", "right", "top", "bottom"))
          for r in tb["rows"][1:] for c in r["cells"]))

# colours
fills = p.ramp("#12355B", 4)
t("ramp starts at the accent", fills[0] == "#12355B")
t("ramp gets lighter", p.luminance(fills[-1]) > p.luminance(fills[0]))
t("white text on navy", p.on("#12355B", "#222222") == "#FFFFFF")
t("body text on a pale fill", p.on("#E8EEF6", "#222222") == "#222222")
spec = copy.deepcopy(base); spec["layout"] = "strip"; spec["style"]["accent"] = "#F2C14E"
tile = table(p.build(spec))["rows"][1]["cells"][0]
t("light accent tile gets dark text", tile["content"]["paragraphs"][1]["segments"][0]["color"] == "#1F2937")

spec = copy.deepcopy(base); spec["layout"] = "strip"
tiles = table(p.build(spec))["rows"][1]["cells"]
t("no arrow after the last tile", texts(tiles[-1])[0] == "04" and texts(tiles[0])[0].endswith("›"))
spec["cycle"] = True
t("cycle marks the last tile", texts(table(p.build(spec))["rows"][1]["cells"][-1])[0].endswith("↻"))

# cards grid fill
spec = copy.deepcopy(six); spec["layout"] = "cards"; spec["steps"] = spec["steps"][:5]
tb = table(p.build(spec))
t("5 cards in 3 columns -> 2 rows, last padded", len(tb["rows"]) == 3 and len(tb["rows"][2]["cells"]) == 3)
spec["steps"] = spec["steps"][:4]; spec["columns"] = None
t("4 cards -> 2 columns", len(table(p.build(spec))["widths"]) == 2)

# numbering and fonts
spec = copy.deepcopy(base); spec["layout"] = "timeline"; spec["numbering"] = "1"
t("numbering 1", texts(table(p.build(spec))["rows"][1]["cells"][0]) == ["1"])
spec2 = copy.deepcopy(base); spec2["layout"] = "cards"; spec2["style"]["font_size"] = 13
segs2 = [s for r in table(p.build(spec2))["rows"][1:] for c in r["cells"] for para in c["content"]["paragraphs"]
         for item in para.get("items", [para]) for s in item.get("segments", [])]
t("given font_size on every segment", segs2 and all("font_size" in s for s in segs2))
spec2["style"].pop("font_size")
segs2 = [s for r in table(p.build(spec2))["rows"][1:] for c in r["cells"] for para in c["content"]["paragraphs"]
         for item in para.get("items", [para]) for s in item.get("segments", [])]
t("no font_size given -> only relative sizes set", any("font_size" not in s for s in segs2))
spec["style"]["font_family"] = "Georgia"
segs = [s for r in table(p.build(spec))["rows"][1:] for c in r["cells"] for para in c["content"]["paragraphs"]
        for s in para.get("segments", [])]
t("font_family carried to every segment", segs and all(s.get("font_family") == "Georgia" for s in segs))

# page mode and errors
spec = copy.deepcopy(base); spec["insert"] = {"page_section": "<section uuid>", "page_title": "How we work"}
ops = p.build(spec)
t("page mode -> add_pages with heading + table", ops[0]["arguments"]["edit"]["action"] == "add_pages"
  and len(ops[0]["arguments"]["edit"]["pages"][0]["blocks"]) == 2)
bad = copy.deepcopy(six); bad["layout"] = "strip"
t("strip refuses 6 steps", any("at most 5" in e for e in p.check(bad)))
bad = copy.deepcopy(base); bad["steps"][1]["title"] = " "
t("empty title refused", any("title is empty" in e for e in p.check(bad)))

print(f"\n{ok} passed, {fail} failed")
sys.exit(1 if fail else 0)
