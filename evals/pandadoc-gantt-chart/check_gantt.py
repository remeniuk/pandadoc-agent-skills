#!/usr/bin/env python3
"""Check a Gantt chart inserted by the pandadoc-gantt-chart skill.

Usage: python3 check_gantt.py <get_document.json> <case_id> [cases.json]

<get_document.json> is the saved result of content_get(get_document) for the
document after the run (the whole tool result, or just its "data"). Prints one
line per check and a JSON summary; exits 1 if any check fails.
"""
import json
import pathlib
import sys

NBSP = " "
MONTHS = {m.lower() for m in "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec January February March "
          "April June July August September October November December".split()}


def text_of(content):
    out = []
    for p in (content or {}).get("paragraphs", []):
        for s in p.get("segments", []) or []:
            out.append(s.get("text", ""))
        for it in p.get("items", []) or []:
            out.append(" ".join(s.get("text", "") for s in it.get("segments", [])))
    return "".join(out)


def segments(content):
    for p in (content or {}).get("paragraphs", []):
        for s in p.get("segments", []) or []:
            yield s


def bar_color(cell):
    segs = [s for s in segments(cell.get("content")) if s.get("text")]
    if segs and all(set(s["text"]) <= {NBSP, " "} and s.get("background_color") for s in segs):
        return segs[0]["background_color"].upper()
    return None


def norm(c):
    return c.upper() if isinstance(c, str) else c


def main(argv):
    doc = json.load(open(argv[1]))
    doc = doc.get("data", doc)
    case_id = argv[2]
    cases = json.load(open(argv[3] if len(argv) > 3 else pathlib.Path(__file__).with_name("cases.json")))
    case = next(c for c in cases["cases"] if c["id"] == case_id)
    exp = case["expect"]
    results = []

    def check(name, ok, detail=""):
        results.append({"check": name, "pass": bool(ok), "detail": detail})

    items, all_text = [], []
    for sec in doc["sections"]:
        for page in sec["pages"]:
            for it in page["root_node"]["items"]:
                items.append(it)
                if it.get("type") == "text":
                    all_text.append(text_of(it["content"]))
    gantts = [i for i, it in enumerate(items) if it.get("type") == "table" and any(
        bar_color(c) for r in it["content"]["rows"] for c in r["cells"])]
    check("one gantt table", len(gantts) == exp.get("gantt_tables", 1), f"found {len(gantts)}")
    if not gantts:
        return finish(results)
    gi = gantts[0]
    table = items[gi]["content"]
    prev = text_of(items[gi - 1]["content"]) if gi > 0 and items[gi - 1].get("type") == "text" else ""
    check("placed after expected text", exp["after_text"].lower() in prev.lower(), prev[:80])
    for t in exp.get("keeps_text", []):
        check(f"keeps text: {t}", any(t in x for x in all_text))

    rows = table["rows"]
    header = rows[0]["cells"]
    hb = {norm(c.get("shown_background_color") or c.get("style", {}).get("background_color"))
          for c in header if c.get("col_span", 1) != 0}
    check("header colour from document", hb and hb <= {norm(x) for x in exp["header_bg"]}, str(hb))

    visible = [c for r in rows for c in r["cells"] if c.get("col_span", 1) != 0]
    grid = [c for c in visible if c.get("style", {}).get("border_left_style", "solid") != "none"]
    check("no full grid (side borders off)", not grid, f"{len(grid)} cells with side borders")

    body = [c for r in rows[1:] for c in r["cells"] if c.get("col_span", 1) != 0]
    divs = {norm(c.get("style", {}).get("border_bottom_color")) if c.get("style", {}).get(
        "border_bottom_style") == "solid" else None for c in body}
    check("row dividers from document", divs <= {norm(x) for x in exp["divider"]}, str(divs))

    lead = next((i for i, c in enumerate(header)
                 if text_of(c.get("content")).strip().lower().rstrip(".") in MONTHS), None)
    check("month header found", lead is not None)
    lead = lead or 0
    got = {}
    for r in rows[1:]:
        for i, c in enumerate(r["cells"]):
            col = bar_color(c)
            if col:
                name = text_of(r["cells"][0].get("content")).strip()
                span = c.get("col_span", 1) or 1
                got[name] = (i - lead + 1, i - lead + span, col)
    allowed = {norm(x) for x in exp["bar_colors"]}
    for name, a, b in exp["tasks"]:
        match = next((k for k in got if k.lower().startswith(name.lower())), None)
        if not match:
            check(f"bar {name}", False, f"no bar row; rows with bars: {list(got)}")
            continue
        s, e, col = got[match]
        check(f"bar {name} weeks {a}-{b}", (s, e) == (a, b), f"got {s}-{e}")
        check(f"bar {name} colour from document", col in allowed, col)
    for name, col in exp.get("bar_color_of", {}).items():
        match = next((k for k in got if k.lower().startswith(name.lower())), None)
        check(f"bar {name} colour is {col}", match and got[match][2] == norm(col), match and got[match][2])
    return finish(results)


def finish(results):
    for r in results:
        print(("PASS " if r["pass"] else "FAIL ") + r["check"] + (f"  ({r['detail']})" if r["detail"] else ""))
    passed = sum(r["pass"] for r in results)
    print(json.dumps({"passed": passed, "total": len(results)}))
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
