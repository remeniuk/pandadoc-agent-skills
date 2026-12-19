#!/usr/bin/env python3
"""Build a PandaDoc `table_block` that draws a Gantt chart with filled bars.

Reads a JSON spec (file path or "-" for stdin) and prints the content_update
`operations` array for create_content. No ids are hard-coded: the caller passes
the container uuid and index of the place in the document.

Spec (all colours #RRGGBB):
{
  "container_uuid": "...", "index": 8,          # where to insert (from content_get)
  "name": "Project timeline",                    # optional table name
  "start": "2027-03-01",                         # first day of the timeline (a Monday is best)
  "weeks": 12,                                   # number of week columns (1-26)
  "label_header": "Phase",                       # first column title
  "show_dates": true,                            # add a "Dates" column with the task range
  "tasks": [{"name": "Discovery", "start": "2027-03-01", "end": "2027-03-19", "color": "#1E4D3A"},
            {"name": "Design", "start_week": 3, "end_week": 6}],   # or 1-based week numbers
  "style": {
    "header_bg": "#1E4D3A", "header_text": "#FFFFFF",   # from the document's table header or headings
    "bar_colors": ["#1E4D3A", "#C8873A"],               # used in turn when a task has no colour
    "text_color": "#1F2A24", "muted_color": "#6B7A72",  # body text, week labels
    "font_size": "12",                                  # body size used in the document's tables
    "font_family": null,                                # only a family the document already uses
    "divider_color": "#D7E3DC"                          # row divider; null = no dividers
  },
  "layout": {
    "content_width": 688,   # px between the page margins (measure a full-width table in the preview)
    "label_pct": null,      # share of the label + dates columns; default fits the longest texts
    "space_em": 0.25,       # width of a space in the theme font: 0.25 serif, 0.28 sans (Arial/Helvetica)
    "cell_padding": 8,      # px each side, PandaDoc default
    "bar_size": null        # bar thickness as a font size; default = style.font_size (12 -> ~13 px)
  }
}
"""
import datetime as dt
import json
import math
import sys

NBSP = " "


def d(s):
    return dt.date.fromisoformat(s)


def seg(text, **marks):
    s = {"kind": "text", "text": text}
    s.update({k: v for k, v in marks.items() if v is not None})
    return s


def para(segments, align=None):
    p = {"kind": "paragraph", "segments": segments}
    if align:
        p["align"] = align
    return {"paragraphs": [p]}


def cell(content=None, span=None, style=None):
    c = {"content": content or {"paragraphs": []}}
    if span is not None:
        c["col_span"] = span
    if style:
        c["style"] = dict(style)
    return c


def week_span(task, start, weeks):
    if "start_week" in task:  # 1-based week numbers instead of dates
        s, e = int(task["start_week"]) - 1, int(task.get("end_week", task["start_week"])) - 1
    else:
        s = (d(task["start"]) - start).days // 7
        e = (d(task["end"]) - start).days // 7
    if e < 0 or s >= weeks:
        raise SystemExit(f"task {task['name']!r} is outside the timeline")
    s, e = max(s, 0), min(e, weeks - 1)
    return s, e - s + 1  # 0-based first week, length in weeks


def fmt_range(task):
    if "start_week" in task:
        a, b = task["start_week"], task.get("end_week", task["start_week"])
        return f"Wk {a}" if a == b else f"Wk {a}–{b}"
    a, b = d(task["start"]), d(task["end"])
    if a == b:
        return f"{a:%b} {a.day}"
    if a.month == b.month:
        return f"{a:%b} {a.day}–{b.day}"
    return f"{a:%b} {a.day}–{b:%b} {b.day}"


def build(spec):
    st = {"header_text": "#FFFFFF", "text_color": None, "muted_color": None, "font_size": "12",
          "font_family": None, "divider_color": None, **spec.get("style", {})}
    lay = {"content_width": 688, "label_pct": None, "space_em": 0.28, "cell_padding": 8,
           "bar_size": None, **spec.get("layout", {})}
    start, weeks = d(spec["start"]), int(spec["weeks"])
    if not 1 <= weeks <= 26:
        raise SystemExit("weeks must be 1-26")
    show_dates = spec.get("show_dates", True)
    lead = 2 if show_dates else 1
    fs, ff = st["font_size"], st["font_family"]
    if lay["bar_size"] is None:  # same size as the row text keeps bar and labels on one line
        lay["bar_size"] = int(float(fs))
    # widths that fit the longest task name and date text on one line
    char_w = 0.52 * float(fs)
    pad = 2 * lay["cell_padding"] + 4
    name_px = max(len(t["name"]) for t in spec["tasks"]) * char_w + pad
    date_px = max(len(fmt_range(t)) for t in spec["tasks"]) * char_w + pad
    need = name_px + (date_px if show_dates else 0)
    if lay["label_pct"] is None:
        lay["label_pct"] = round(min(50, max(30 if show_dates else 20, 100 * need / lay["content_width"])), 1)

    # column widths (percent)
    label_pct = float(lay["label_pct"])
    if show_dates:
        share = min(0.7, max(0.45, name_px / need))
        widths = [round(label_pct * share, 2), round(label_pct * (1 - share), 2)]
    else:
        widths = [label_pct]
    wk_pct = (100 - sum(widths)) / weeks
    widths += [round(wk_pct, 3)] * weeks
    widths[-1] = round(100 - sum(widths[:-1]), 3)
    week_px = lay["content_width"] * wk_pct / 100

    # cell styles
    none = {"border_left_style": "none", "border_top_style": "none", "border_right_style": "none"}
    if st["divider_color"]:
        body = {**none, "border_bottom_style": "solid", "border_bottom_width": 1,
                "border_bottom_color": st["divider_color"]}
    else:
        body = {**none, "border_bottom_style": "none"}
    head = {**none, "border_bottom_style": "none", "background_color": st["header_bg"]}

    def txt(t, bold=False, color=None, size=None, align=None):
        return para([seg(t, bold=bold or None, color=color, font_size=size or fs, font_family=ff)], align)

    # header row: label, (dates), months merged over their weeks
    hrow = [cell(txt(spec.get("label_header", "Phase"), True, st["header_text"]), style=head)]
    if show_dates:
        hrow.append(cell(txt("Dates", True, st["header_text"]), style=head))
    w = 0
    while w < weeks:
        m = (start + dt.timedelta(weeks=w)).month
        n = 1
        while w + n < weeks and (start + dt.timedelta(weeks=w + n)).month == m:
            n += 1
        label = (start + dt.timedelta(weeks=w)).strftime("%b" if n < 3 else "%B")
        hrow.append(cell(txt(label if n > 1 else label[:3], True, st["header_text"], align="center"),
                         span=n if n > 1 else None, style=head))
        hrow += [cell(span=0) for _ in range(n - 1)]
        w += n
    rows = [{"kind": "header", "cells": hrow}]

    # week-label row: day of month each week starts
    small = str(max(8, int(float(fs)) - 2))
    wrow = [cell(style=body)] + ([cell(style=body)] if show_dates else [])
    for i in range(weeks):
        day = (start + dt.timedelta(weeks=i)).day
        wrow.append(cell(txt(str(day), color=st["muted_color"], size=small, align="center"), style=body))
    rows.append({"kind": "row", "cells": wrow})

    # task rows
    colors = st["bar_colors"]
    nb_w = lay["space_em"] * lay["bar_size"]
    report = [{"label_pct": label_pct, "widths_lead": widths[:lead], "bar_size": lay["bar_size"],
               "week_px": round(week_px, 1)}]
    for i, t in enumerate(spec["tasks"]):
        s, n = week_span(t, start, weeks)
        color = t.get("color") or colors[i % len(colors)]
        avail = n * week_px - 2 * lay["cell_padding"]
        count = max(1, math.floor(avail * 0.97 / nb_w))
        bar = para([seg(NBSP * count, background_color=color, font_size=str(lay["bar_size"]))], "center")
        r = [cell(txt(t["name"], color=st["text_color"]), style=body)]
        if show_dates:
            r.append(cell(txt(fmt_range(t), color=st["muted_color"]), style=body))
        r += [cell(style=body) for _ in range(s)]
        r.append(cell(bar, span=n if n > 1 else None, style=body))
        r += [cell(span=0) for _ in range(n - 1)]
        r += [cell(style=body) for _ in range(weeks - s - n)]
        assert len(r) == len(hrow), (len(r), len(hrow))
        rows.append({"kind": "row", "cells": r})
        report.append({"task": t["name"], "first_week": s + 1, "weeks": n, "nbsp": count, "color": color})

    table = {"show_header": True, "rows": rows, "widths": widths}
    if spec.get("name"):
        table["name"] = spec["name"]
    ops = [{"operation": "create_content", "arguments": {"blocks": [{
        "target_container_uuid": spec["container_uuid"], "target_index": int(spec["index"]),
        "block": {"type": "table_block", "table": table}}]}}]
    return ops, report


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        sys.exit(__doc__)
    src = sys.stdin if argv[1] == "-" else open(argv[1])
    ops, report = build(json.load(src))
    print(json.dumps(ops, separators=(",", ":")))
    print(json.dumps(report), file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv)
