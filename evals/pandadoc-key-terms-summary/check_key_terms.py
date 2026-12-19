#!/usr/bin/env python3
"""Check a key terms box inserted by the pandadoc-key-terms-summary skill.

Usage: python3 check_key_terms.py <get_document.json> <case_id> [cases.json]

<get_document.json> is the saved result of content_get(get_document) after the run (the whole tool
result, or just its "data"). Prints one line per check and a JSON summary; exits 1 if any check fails.
"""
import json
import pathlib
import sys


def text_of(content):
    out = []
    for p in (content or {}).get("paragraphs", []):
        out.append("".join(s.get("text", "") for s in p.get("segments", []) or []))
        for it in p.get("items", []) or []:
            out.append("".join(s.get("text", "") for s in it.get("segments", [])))
    return "\n".join(out)


def segments(content):
    for p in (content or {}).get("paragraphs", []):
        yield from p.get("segments", []) or []


def blocks(data):
    for sec in data["sections"]:
        for page in sec["pages"]:
            root = page.get("root_node") or {}
            for i, it in enumerate(root.get("items", [])):
                yield root, i, it


def is_box(it):
    if it.get("type") != "table":
        return False
    rows = it["content"]["rows"]
    return bool(rows) and text_of(rows[0]["cells"][0]["content"]).strip().lower().startswith("key terms")


def main(argv):
    doc = json.load(open(argv[1]))
    data = doc.get("data", doc)
    case_id = argv[2]
    cases = json.load(open(argv[3] if len(argv) > 3 else pathlib.Path(__file__).with_name("cases.json")))
    case = next(c for c in cases["cases"] if c["id"] == case_id)
    ex = case["expect"]
    res = []

    def check(name, ok, info=""):
        res.append({"check": name, "ok": bool(ok), "info": info})
        print(("PASS " if ok else "FAIL ") + name + (f"  ({info})" if info else ""))

    items = list(blocks(data))
    boxes = [(r, i, it) for r, i, it in items if is_box(it)]
    check("exactly one key terms box", len(boxes) == 1, f"{len(boxes)} found")
    if not boxes:
        print(json.dumps({"case": case_id, "passed": False}))
        return 1
    root, idx, box = boxes[0]
    rows = box["content"]["rows"]
    ncol = len(rows[0]["cells"])
    check("every row has one cell per column", all(len(r["cells"]) == ncol for r in rows), f"{ncol} columns")

    if ex.get("after_text"):
        prev = root["items"][idx - 1] if idx > 0 else None
        ptxt = text_of(prev.get("content")) if prev and prev.get("type") == "text" else ""
        check("placed right after the opening paragraph", ex["after_text"] in ptxt, ptxt[:60])

    head = rows[0]["cells"][0]
    hbg = (head.get("shown_background_color") or head.get("style", {}).get("background_color") or "").upper()
    check("title row colour from the document", hbg in [c.upper() for c in ex["header_bg"]], hbg)
    check("title row merged across the table", head.get("col_span", 1) == ncol)

    grid = [c for r in rows for c in r["cells"] if c.get("col_span", 1) != 0 and any(
        c.get("style", {}).get(k) not in (None, "none") for k in
        ("border_left_style", "border_top_style", "border_right_style"))]
    check("no side or top borders", not grid, f"{len(grid)} cells with borders")

    body_rows = [r for r in rows[1:] if r["cells"][0].get("col_span", 1) == 1]
    lo, hi = ex.get("rows", [1, 99])
    check("term rows in range", lo <= len(body_rows) <= hi, f"{len(body_rows)} rows, want {lo}-{hi}")
    group_rows = [r for r in rows[1:-1] if r["cells"][0].get("col_span", 1) == ncol]
    if ex.get("no_group_rows"):
        check("no group rows in a short list", not group_rows, f"{len(group_rows)} group rows")

    full = "\n".join(text_of(c.get("content")) for r in rows for c in r["cells"])
    low = full.lower()
    for s in ex.get("must_include", []):
        check(f"box says {s!r}", s.lower() in low)
    for s in ex.get("must_not_include", []):
        check(f"box does not say {s!r}", s.lower() not in low)

    if ex.get("no_refs"):
        check("no reference column without numbered or headed sections", ncol == 2, f"{ncol} columns")
    if ex.get("footnote_word"):
        last = text_of(rows[-1]["cells"][0].get("content")).lower()
        check(f"closing line names the {ex['footnote_word']}", ex["footnote_word"] in last, last[:60])

    if ex.get("highlight"):
        h = ex["highlight"]
        found = [s for r in body_rows for c in r["cells"] for s in segments(c.get("content"))
                 if h["text"] in s.get("text", "")]
        colors = {(s.get("color") or "").upper() for s in found}
        ok = any(c in [x.upper() for x in h["colors"]] for c in colors)
        check(f"{h['text']} highlighted in the accent", ok, ",".join(sorted(colors)) or "not found")

    if any(r["cells"][-1].get("content") for r in body_rows) and ncol == 3:
        refs = [text_of(r["cells"][2].get("content")).strip() for r in body_rows]
        check("every term cites a section", all(refs), f"{sum(1 for x in refs if not x)} rows without")

    passed = all(r["ok"] for r in res)
    print(json.dumps({"case": case_id, "passed": passed,
                      "checks": f"{sum(r['ok'] for r in res)}/{len(res)}"}))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
