#!/usr/bin/env python3
"""Check a process steps layout inserted by the pandadoc-process-steps skill.

Usage: python3 check_process_steps.py <get_document.json> <case_id> [cases.json]

<get_document.json> is the saved result of content_get(get_document) after the run (the whole tool
result, or just its "data"). Prints one line per check and a JSON summary; exits 1 if any check fails.
The reply checks (reply_mentions) are scored by hand from the agent's answer.
"""
import json
import pathlib
import re
import sys


def text_of(content):
    out = []
    for p in (content or {}).get("paragraphs", []):
        out.append("".join(s.get("text", "") for s in p.get("segments", []) or []))
        for it in p.get("items", []) or []:
            out.append("".join(s.get("text", "") for s in it.get("segments", [])))
    return "\n".join(out)


def segs(content):
    for p in (content or {}).get("paragraphs", []):
        yield from p.get("segments", []) or []
        for it in p.get("items", []) or []:
            yield from it.get("segments", [])


def items(data):
    for sec in data["sections"]:
        for page in sec["pages"]:
            root = page.get("root_node") or {}
            for i, it in enumerate(root.get("items", [])):
                yield root, i, it


def block_text(it):
    if it.get("type") == "table":
        return "\n".join(text_of(c["content"]) for r in it["content"]["rows"] for c in r["cells"])
    return text_of(it.get("content") or it.get("text") or {})


def norm(s):
    return re.sub(r"[\s–—-]+", " ", s.lower()).strip()


def fill(cell):
    st = cell.get("style") or {}
    return (cell.get("shown_background_color") or st.get("background_color") or "").upper()


def layout_of(rows, n_steps):
    body = [r for r in rows if r.get("kind") != "header"]
    cols = len(body[0]["cells"]) if body else 0
    if cols == n_steps and len(body) <= 2:
        return "strip"
    if len(body) >= n_steps and cols in (2, 3):
        return "timeline"
    if cols in (2, 3):
        return "cards"
    return "unknown"


def main(argv):
    doc = json.load(open(argv[1]))
    data = doc.get("data", doc)
    cases = json.load(open(argv[3] if len(argv) > 3 else pathlib.Path(__file__).with_name("cases.json")))
    case = next(c for c in cases["cases"] if c["id"] == argv[2])
    ex = case["expect"]
    res = []

    def check(name, ok, info=""):
        res.append({"check": name, "ok": bool(ok), "info": info})
        print(("PASS " if ok else "FAIL ") + name + (f"  ({info})" if info else ""))

    all_items = list(items(data))
    want = [norm(s) for s in ex["steps"]]
    found = []
    for root, i, it in all_items:
        if it.get("type") != "table":
            continue
        t = norm(block_text(it))
        if all(w in t for w in want):
            found.append((root, i, it))
    check(f"exactly {ex.get('count', 1)} table with all steps", len(found) == ex.get("count", 1), f"{len(found)} found")
    if not found:
        print(json.dumps({"case": case["id"], "passed": False}))
        return 1
    root, idx, tb = found[0]
    rows = tb["content"]["rows"]
    t = norm(block_text(tb))
    pos = [t.find(w) for w in want]
    check("steps in the source's order", pos == sorted(pos), str(pos))
    lay = layout_of(rows, len(want))
    if "layout" in ex:
        check(f"layout is {ex['layout']}", lay == ex["layout"], lay)
    if "layout_any" in ex:
        check(f"layout is one of {ex['layout_any']}", lay in ex["layout_any"], lay)
    fills = {fill(c) for r in rows for c in r["cells"]} - {"", "#FFFFFF"}
    colours = fills | {(s.get("color") or "").upper() for r in rows for c in r["cells"] for s in segs(c["content"])}
    acc = [a.upper() for a in ex.get("accent", [])]
    check("the document's colour is used (step fill or card number)", any(a in colours for a in acc),
          ", ".join(sorted(fills))[:120])
    body_cells = [c for r in rows if r.get("kind") != "header" for c in r["cells"]]
    grid_off = all((c.get("style") or {}).get("border_left_style") for c in body_cells)
    check("borders set on every cell (no default grid)", grid_off)
    for w in ex.get("when", []):
        check(f"when '{w}' shown", norm(w) in t)
    for w in ex.get("when_includes", []) + ex.get("must_include", []):
        check(f"includes '{w}'", norm(w) in t)
    if ex.get("font_family"):
        # The new text must use the same family as the document's body text: the same font_family, or
        # none at all when the body carries none (both then use the theme font).
        body = {s.get("font_family") for _, _, it in all_items if it.get("type") != "table"
                for s in segs(it.get("content") or it.get("text") or {}) if s.get("text")}
        fams = {s.get("font_family") for c in body_cells for s in segs(c["content"]) if s.get("text")}
        check(f"font matches the body text ({ex['font_family']} fixture)", fams <= body or fams == {None} and None in body,
              f"new {fams}, body {body}")
    if ex.get("after_text"):
        before = [norm(block_text(it)) for it in root["items"][:idx]]
        check("placed after the source text / heading", any(norm(ex["after_text"]) in b for b in before))
    whole = norm("\n".join(block_text(it) for _, _, it in all_items if it is not tb))
    if ex.get("source_removed"):
        check("old list removed", norm(ex["source_removed"]) not in whole)
    if ex.get("source_kept"):
        check("source paragraph kept", norm(ex["source_kept"]) in whole)
    passed = all(r["ok"] for r in res)
    print(json.dumps({"case": case["id"], "passed": passed, "failed": [r["check"] for r in res if not r["ok"]]}))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
