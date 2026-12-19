#!/usr/bin/env python3
"""Key terms box for a PandaDoc contract: dates helper and table builder.

  build_key_terms.py calc calc.json     -> key dates and money derived from the contract (JSON on stdout)
  build_key_terms.py build spec.json    -> content_update operations array (create_content, one table)

calc.json (every field optional; give only what the contract states):
  {"effective": "2027-03-01", "initial_months": 24, "renewal_months": 12, "notice_days": 60,
   "monthly": 4950, "annual": null, "one_time": 6500, "currency": "$"}
  Term ends on the day before the anniversary (Mar 1, 2027 + 24 months -> Feb 28, 2029).
  Notice deadline = term end minus notice_days. Value of the initial term = one-time + recurring x term.

spec.json: see assets/example-spec.json. Each row: {"label", "value", "note"?, "ref"?, "highlight"?}.
A flat list is one group without a name: "groups": [{"rows": [...]}]. "doc_noun" (default "agreement")
names the document in the closing line ("letter", "SOW"). "footnote": false drops that line.
`value` may mark bold parts with **double stars**. `note` is a muted second line (a computed date).
A report (columns, rows) goes to stderr.
"""
import calendar
import datetime as dt
import json
import re
import sys

NONE = {"border_left_style": "none", "border_top_style": "none", "border_right_style": "none"}


# ---------- calc ----------

def add_months(d, n):
    y, m = divmod(d.month - 1 + n, 12)
    y, m = d.year + y, m + 1
    return dt.date(y, m, min(d.day, calendar.monthrange(y, m)[1]))


def fmt_date(d):
    return d.strftime("%b %-d, %Y")


def money(x, cur="$"):
    s = f"{x:,.2f}".rstrip("0").rstrip(".")
    return f"{cur}{s}"


def calc(c):
    out = {}
    cur = c.get("currency", "$")
    eff = c.get("effective")
    if eff and c.get("initial_months"):
        e = dt.date.fromisoformat(eff)
        end = add_months(e, int(c["initial_months"])) - dt.timedelta(days=1)
        out["initial_term_ends"] = fmt_date(end)
        if c.get("notice_days"):
            out["notice_deadline"] = fmt_date(end - dt.timedelta(days=int(c["notice_days"])))
        if c.get("renewal_months"):
            r_end = add_months(end + dt.timedelta(days=1), int(c["renewal_months"])) - dt.timedelta(days=1)
            out["first_renewal_ends"] = fmt_date(r_end)
            if c.get("notice_days"):
                out["next_notice_deadline_after_renewal"] = fmt_date(r_end - dt.timedelta(days=int(c["notice_days"])))
    months = c.get("initial_months")
    rec = None
    if c.get("monthly") is not None:
        rec = float(c["monthly"])
        out["annual_recurring"] = money(rec * 12, cur)
    elif c.get("annual") is not None:
        rec = float(c["annual"]) / 12
    if months and rec is not None:
        total = rec * int(months) + float(c.get("one_time") or 0)
        out["initial_term_value"] = money(total, cur)
    return out


# ---------- build ----------

def tint(color, k):
    r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02X%02X%02X" % tuple(round(v + (255 - v) * k) for v in (r, g, b))


def segs_from(text, color, size, family, bold_all=False):
    """Split **bold** marks into segments."""
    out = []
    for i, part in enumerate(re.split(r"\*\*", text)):
        if not part:
            continue
        s = {"kind": "text", "text": part, "font_size": size}
        if color:
            s["color"] = color
        if family:
            s["font_family"] = family
        if bold_all or i % 2 == 1:
            s["bold"] = True
        out.append(s)
    return out or [{"kind": "text", "text": "", "font_size": size}]


def para(segs, align=None):
    p = {"kind": "paragraph", "segments": segs}
    if align:
        p["align"] = align
    return p


def cell(paragraphs=None, span=None, style=None):
    c = {"content": {"paragraphs": paragraphs or []}}
    if span is not None:
        c["col_span"] = span
    if style:
        c["style"] = dict(style)
    return c


def build(spec):
    st = {"header_text": "#FFFFFF", "text_color": None, "muted_color": None, "accent": None,
          "font_size": "11", "font_family": None, "divider_color": None, "group_bg": None, **spec.get("style", {})}
    fs, ff = str(st["font_size"]), st["font_family"]
    small = str(max(8, int(float(fs)) - 1))
    accent = st["accent"] or st["header_bg"]
    group_bg = st["group_bg"] or tint(st["header_bg"], 0.9)
    groups = spec["groups"]
    show_refs = spec.get("show_refs", any(r.get("ref") for g in groups for r in g["rows"]))
    ncol = 3 if show_refs else 2

    rows_all = [r for g in groups for r in g["rows"]]
    char_w = 0.55 * float(fs)
    lab_px = max(len(r["label"]) for r in rows_all) * char_w + 24
    cw = float(spec.get("layout", {}).get("content_width", 688))
    lab = spec.get("layout", {}).get("label_pct") or round(min(34, max(20, 100 * lab_px / cw)), 1)
    ref = spec.get("layout", {}).get("ref_pct") or (round(max(9, 100 * (7 * char_w + 20) / cw), 1) if show_refs else 0)
    widths = [lab, round(100 - lab - ref, 2)] + ([ref] if show_refs else [])

    div = ({**NONE, "border_bottom_style": "solid", "border_bottom_width": 1, "border_bottom_color": st["divider_color"]}
           if st["divider_color"] else {**NONE, "border_bottom_style": "none"})
    flat = {**NONE, "border_bottom_style": "none"}
    head = {**flat, "background_color": st["header_bg"]}
    grp = {**flat, "background_color": group_bg}

    def merged(paragraphs, style):
        return [cell(paragraphs, span=ncol, style=style)] + [cell(span=0) for _ in range(ncol - 1)]

    title = spec.get("title", "Key terms at a glance")
    title_size = str(int(float(fs)) + 2)
    rows = [{"kind": "header", "cells": merged(
        [para(segs_from(title, st["header_text"], title_size, ff, bold_all=True))], head)}]
    report = [{"columns": ncol, "widths": widths}]
    for g in groups:
        if g.get("name"):
            rows.append({"kind": "row", "cells": merged(
                [para(segs_from(g["name"].upper(), st["header_bg"], small, ff, bold_all=True))], grp)})
        for i, r in enumerate(g["rows"]):
            last = i == len(g["rows"]) - 1
            style = flat if last and g.get("name") else div
            vcolor = accent if r.get("highlight") else st["text_color"]
            vparas = [para(segs_from(r["value"], vcolor, fs, ff, bold_all=bool(r.get("highlight"))))]
            if r.get("note"):
                vparas.append(para(segs_from(r["note"], st["muted_color"] or st["text_color"], small, ff)))
            cells = [cell([para(segs_from(r["label"], st["text_color"], fs, ff, bold_all=True))], style=style),
                     cell(vparas, style=style)]
            if show_refs:
                cells.append(cell([para(segs_from(r.get("ref", ""), st["muted_color"] or st["text_color"], small, ff),
                                        "right")], style=style))
            rows.append({"kind": "row", "cells": cells})
            report.append({"row": r["label"], "ref": r.get("ref"), "highlight": bool(r.get("highlight"))})
    if spec.get("footnote", True):
        text = spec["footnote"] if isinstance(spec.get("footnote"), str) else \
            f"Summary for convenience. Where it differs from the {spec.get('doc_noun', 'agreement')}, " \
            f"the {spec.get('doc_noun', 'agreement')} governs."
        fn = segs_from(text, st["muted_color"] or st["text_color"], small, ff)
        for s in fn:
            s["italic"] = True
        rows.append({"kind": "row", "cells": merged([para(fn)], flat)})

    for r in rows:
        assert len(r["cells"]) == ncol, r
    table = {"show_header": True, "rows": rows, "widths": widths, "name": spec.get("name", "Key terms")}
    ops = [{"operation": "create_content", "arguments": {"blocks": [{
        "target_container_uuid": spec["container_uuid"], "target_index": int(spec["index"]),
        "block": {"type": "table_block", "table": table}}]}}]
    return ops, report


def main(argv):
    if len(argv) < 3 or argv[1] not in ("calc", "build") or argv[2] in ("-h", "--help"):
        sys.exit(__doc__)
    data = json.load(sys.stdin if argv[2] == "-" else open(argv[2]))
    if argv[1] == "calc":
        print(json.dumps(calc(data), indent=1))
        return
    ops, report = build(data)
    print(json.dumps(ops, separators=(",", ":"), ensure_ascii=True))
    for line in report:
        print(json.dumps(line), file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv)
