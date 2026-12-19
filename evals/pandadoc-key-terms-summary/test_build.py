#!/usr/bin/env python3
"""Offline checks of build_key_terms.py (no PandaDoc calls). Run: python3 test_build.py"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "skills" / "pandadoc-key-terms-summary" / "scripts"))
import build_key_terms as k  # noqa: E402

ok = 0
fail = 0


def t(name, cond):
    global ok, fail
    print(("PASS " if cond else "FAIL ") + name)
    ok, fail = ok + bool(cond), fail + (not cond)


c = k.calc({"effective": "2027-03-01", "initial_months": 24, "renewal_months": 12, "notice_days": 60,
            "monthly": 4950, "one_time": 6500})
t("24 months from Mar 1 ends Feb 28", c["initial_term_ends"] == "Feb 28, 2029")
t("60-day notice deadline", c["notice_deadline"] == "Dec 30, 2028")
t("initial term value", c["initial_term_value"] == "$125,300")
t("first renewal ends", c["first_renewal_ends"] == "Feb 28, 2030")
c = k.calc({"effective": "2027-02-01", "initial_months": 6, "monthly": 3800})
t("6 months from Feb 1 ends Jul 31", c["initial_term_ends"] == "Jul 31, 2027")
t("no notice without notice_days", "notice_deadline" not in c)
t("value without one-time", c["initial_term_value"] == "$22,800")
c = k.calc({"effective": "2027-01-31", "initial_months": 1})
t("month end clamps (Jan 31 + 1 month - 1 day)", c["initial_term_ends"] == "Feb 27, 2027")
c = k.calc({"effective": "2027-03-01", "initial_months": 36, "notice_days": 60, "monthly": 5200, "one_time": 6500})
t("36 months, new fee", c["initial_term_ends"] == "Feb 28, 2030" and c["notice_deadline"] == "Dec 30, 2029"
  and c["initial_term_value"] == "$193,700")
c = k.calc({"annual": 24000, "initial_months": 12})
t("annual fee", c["initial_term_value"] == "$24,000")
t("nothing stated, nothing worked out", k.calc({}) == {})

spec = json.load(open(HERE.parents[1] / "skills" / "pandadoc-key-terms-summary" / "assets" / "example-spec.json"))
ops, rep = k.build(spec)
tbl = ops[0]["arguments"]["blocks"][0]["block"]["table"]
rows = tbl["rows"]
t("one create_content op", len(ops) == 1 and ops[0]["operation"] == "create_content")
t("equal cell counts", len({len(r["cells"]) for r in rows}) == 1)
t("widths add to 100", abs(sum(tbl["widths"]) - 100) < 0.01)
t("title + 3 groups + 15 terms + note", len(rows) == 1 + 3 + 15 + 1)
t("header kind first", rows[0]["kind"] == "header" and rows[0]["cells"][0]["col_span"] == 3)
hl = [s for r in rows for c in r["cells"] for p in c["content"]["paragraphs"] for s in p["segments"]
      if s.get("text") == "Give notice by Dec 30, 2028"]
t("highlight in accent, bold", hl and hl[0]["color"] == "#D1495B" and hl[0].get("bold"))
bold = [s for r in rows for c in r["cells"] for p in c["content"]["paragraphs"] for s in p["segments"]
        if s.get("text") == "$4,950 per month"]
t("**bold** marks become a bold segment", bold and bold[0].get("bold"))
sides = all(c.get("style", {}).get("border_left_style") == "none"
            for r in rows for c in r["cells"] if c.get("col_span", 1) != 0)
t("every visible cell drops side borders", sides)

flat = dict(spec, groups=[{"rows": spec["groups"][1]["rows"]}], show_refs=False, footnote=False)
ops, _ = k.build(flat)
rows = ops[0]["arguments"]["blocks"][0]["block"]["table"]["rows"]
t("flat list without refs: 2 columns, no group rows", len(rows[0]["cells"]) == 2 and len(rows) == 1 + 5)
nodiv = dict(spec, style=dict(spec["style"], divider_color=None))
ops, _ = k.build(nodiv)
rows = ops[0]["arguments"]["blocks"][0]["block"]["table"]["rows"]
t("no divider colour, no dividers", all(c.get("style", {}).get("border_bottom_style") in (None, "none")
                                        for r in rows for c in r["cells"]))

print(f"{ok}/{ok + fail} passed")
sys.exit(1 if fail else 0)
