#!/usr/bin/env python3
"""Build a PandaDoc `table_block` that draws a Gantt chart with filled bars.

Reads a JSON spec (file path or "-" for stdin) and prints the content_update
`operations` array for create_content. A report (scale, columns, each bar) goes
to stderr. No ids are hard-coded: the caller passes the container uuid and index.

Spec (all colours #RRGGBB):
{
  "container_uuid": "...", "index": 8,       # where to insert (from content_get)
  "name": "Project timeline",                 # optional table name
  "label_header": "Phase",                    # first column title
  "show_dates": true,                         # "Dates" column with each task's range
  "scale": {"unit": "auto",                   # auto | day | week | month
            "start": "2027-03-01"},           # optional: first day of a calendar axis
  "range_style": "upper",                     # for "2-4 weeks": upper = bar to 4 weeks;
                                              # tail = solid to 2, lighter tail to 4
  "tasks": [
    {"name": "Discovery", "start": "2027-03-01", "end": "2027-03-19"},   # calendar dates
    {"name": "Design", "from": 3, "to": 6, "in": "week"},                # relative: Week 3-6
    {"name": "Fabrication", "duration": [2, 4], "in": "week"},           # after the previous task
    {"name": "Install", "duration": 5, "in": "day", "business": true, "after": "Fabrication"},
    {"name": "Go-live", "at": "2027-05-21"},                             # milestone (or "at": 12, "in": "week")
    {"name": "Sign-off", "at": 12, "in": "week", "edge": "end"},         # "end of week 12" (edge: start|middle|end)
    {"name": "Walkthrough", "at": "end"},                                # on completion of the task before it
                                                                         # any task: "dates_text" replaces its Dates cell
    {"name": "Old style", "start_week": 2, "end_week": 4}                # same as from/to in weeks
  ],                                           # any task may set "color"
  "style": {
    "header_bg": "#1E4D3A", "header_text": "#FFFFFF",   # from the document's table header or headings
    "bar_colors": ["#1E4D3A", "#C8873A"],               # used in turn when a task has no colour
    "text_color": "#1F2A24", "muted_color": "#1F2A24",  # body text, dates and tick labels
    "font_size": "12",                                  # body size used in the document's tables
    "font_family": null,                                # only a family the document already uses
    "divider_color": "#D7E3DC"                          # row divider; null = no dividers
  },
  "layout": {
    "content_width": 688,   # px between the page margins (measure in the preview)
    "label_pct": null,      # share of the name + dates columns; default fits the longest texts
    "space_em": 0.25,       # width of a space in the theme font: 0.25 serif, 0.28 sans
    "cell_padding": 8,      # px each side, PandaDoc default
    "bar_size": null,       # bar thickness as a font size; default = style.font_size
    "fit": 0.90             # share of its span a bar fills; survives ~8 % narrower columns
  }
}

The axis is calendar when any task has ISO dates or scale.start is set, else relative
(Week 1, 2, 3 ...). Unit "auto": the source's own unit when every task uses one and it fits
(30-day blocks become months), else days up to 3 weeks, weeks up to 26 weeks, months up to 24. Legacy keys "start" + "weeks" at the top level still work.
"""
import calendar
import datetime as dt
import json
import math
import sys

NBSP = "\u00a0"
DAYS = {"day": 1.0, "week": 7.0, "month": 30.0}  # a relative month is 30 days ("Days 31-60" = Month 2)
ABBR = {"day": "Day", "week": "Wk", "month": "Mo"}
ABBR_RANGE = {"day": "Days", "week": "Wk", "month": "Mo"}
PLURAL = {"day": "Days", "week": "Weeks", "month": "Months"}
MAX_COLS = {"day": 31, "week": 26, "month": 24}
DIAMOND = "◆"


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


def tint(color, k=0.55):
    """Mix a #RRGGBB colour with white (k = share of white)."""
    r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02X%02X%02X" % tuple(round(c + (255 - c) * k) for c in (r, g, b))


def unit_days(unit, business=False):
    if business and unit == "day":
        return 7 / 5
    return DAYS[unit]


def is_date(v):
    return isinstance(v, str) and len(v) == 10 and v[4] == "-"


# ---------------------------------------------------------------- task layout in days

def place_tasks(spec):
    """Each task -> dict(s, e, e_min, milestone, range) in days from day 0 (end exclusive)."""
    tasks = spec["tasks"]
    start = spec.get("scale", {}).get("start") or spec.get("start")
    dates = [d(t[k]) for t in tasks for k in ("start", "end", "at") if is_date(t.get(k))]
    cal = bool(start) or bool(dates)
    origin = None
    if cal:
        origin = d(start) if start else min(dates)
        if dates and min(dates) < origin:
            origin = min(dates)
    zero_based = any(t.get("from") == 0 or t.get("at") == 0 for t in tasks)
    base = 0 if zero_based else 1
    out, by_name = [], {}
    for t in tasks:
        t = dict(t)
        if "start_week" in t:
            t.update({"from": t["start_week"], "to": t.get("end_week", t["start_week"]), "in": "week"})
        unit = t.get("in", "week")
        r = {"name": t["name"], "milestone": False, "range": False, "src": t}
        if "at" in t:
            r["milestone"] = True
            edge = {"start": 0.0, "middle": 0.5, "end": 1.0}[t.get("edge", "middle")]
            if t["at"] == "end":  # on completion of the previous task, or of t["after"]
                ref = by_name.get(t.get("after")) or (out[-1] if out else None)
                if ref is None:
                    raise SystemExit(f"milestone {t['name']!r}: nothing before it to end")
                p = ref["e"]
            elif is_date(t["at"]):
                p = (d(t["at"]) - origin).days + edge
            else:
                p = (float(t["at"]) - base + edge) * unit_days(unit)
            r.update(s=p, e=p, e_min=p)
        elif is_date(t.get("start")) and "duration" not in t:
            s = (d(t["start"]) - origin).days
            e = (d(t.get("end", t["start"])) - origin).days + 1
            r.update(s=s, e=e, e_min=e)
        elif "from" in t:
            s = (float(t["from"]) - base) * unit_days(unit)
            e = (float(t.get("to", t["from"])) - base + 1) * unit_days(unit)
            r.update(s=s, e=e, e_min=e)
        elif "duration" in t:
            after = t.get("after", "__prev__")
            if is_date(t.get("start")):
                s = float((d(t["start"]) - origin).days)
            elif after in (None, "start") or (after == "__prev__" and not out):
                s = 0.0
            elif after == "__prev__":
                s = out[-1]["e"]
            else:
                if after not in by_name:
                    raise SystemExit(f"task {t['name']!r}: 'after' names an unknown task {after!r}")
                s = by_name[after]["e"]
            ud = unit_days(unit, t.get("business"))
            s += float(t.get("lag", 0)) * ud
            dur = t["duration"]
            lo, hi = (dur, dur) if not isinstance(dur, list) else (dur[0], dur[-1])
            r.update(s=s, e=s + hi * ud, e_min=s + lo * ud, range=lo != hi)
        else:
            raise SystemExit(f"task {t['name']!r} needs dates, from/to, duration or at")
        out.append(r)
        by_name[t["name"]] = r
    lo = min(r["s"] for r in out)
    if not cal and lo < 0:  # a negative lag moved a task before day 0
        for r in out:
            for k in ("s", "e", "e_min"):
                r[k] -= lo
    return out, cal, origin, zero_based


# ---------------------------------------------------------------- axis

def pick_unit(spec, tasks):
    unit = spec.get("scale", {}).get("unit", "auto")
    if spec.get("weeks") and unit == "auto":
        return "week"
    if unit != "auto":
        return unit
    span = max(r["e"] for r in tasks)
    rel = [t for t in (r["src"] for r in tasks)
           if not is_date(t.get("start")) and ("from" in t or "duration" in t or ("at" in t and not is_date(t["at"])))]
    units = {t.get("in", "week") for t in rel}
    if rel and len(rel) == len(tasks) and len(units) == 1:  # say it in the source's own unit
        u = units.pop()
        if span / DAYS[u] <= MAX_COLS[u]:
            return u
        if u == "day":  # "Days 1-30 / 31-60": 30-day blocks read as months, 7-day blocks as weeks
            edges = [x for t in rel if "from" in t for x in (t["from"] - 1, t.get("to", t["from"]))]
            for blk, unit in ((30, "month"), (7, "week")):
                if edges and all(x % blk == 0 for x in edges):
                    return unit
    if span <= 21:
        return "day"
    if span <= 26 * 7 + 1:
        return "week"
    return "month"


class Axis:
    """Maps days-from-origin to column units."""

    def __init__(self, unit, cal, origin):
        self.unit, self.cal, self.origin, self.shift = unit, cal, origin, 0
        if cal:
            if unit == "week":
                self.origin = origin - dt.timedelta(days=origin.weekday())
            if unit == "month":
                self.origin = origin.replace(day=1)
            self.shift = (origin - self.origin).days

    def u(self, days):
        days += self.shift
        if not self.cal or self.unit != "month":
            return days / DAYS[self.unit]
        whole = math.floor(days)
        date = self.origin + dt.timedelta(days=whole)
        months = (date.year - self.origin.year) * 12 + date.month - self.origin.month
        dim = calendar.monthrange(date.year, date.month)[1]
        return months + (date.day - 1 + days - whole) / dim

    def col_date(self, i):
        if self.unit == "day":
            return self.origin + dt.timedelta(days=i)
        if self.unit == "week":
            return self.origin + dt.timedelta(weeks=i)
        y, m = divmod(self.origin.month - 1 + i, 12)
        return dt.date(self.origin.year + y, m + 1, 1)


# ---------------------------------------------------------------- text

def fmt_dates(r, origin):
    t = r["src"]
    if t.get("dates_text"):  # the source's own words, e.g. "On completion"
        return t["dates_text"]
    if r["milestone"] and t.get("at") == "end":
        return "On completion"
    approx = "~" if r["range"] else ""
    if origin is not None and (is_date(t.get("start")) or is_date(t.get("at")) or "duration" in t):
        a = origin + dt.timedelta(days=math.floor(r["s"]))
        if r["milestone"]:
            return f"{a:%b} {a.day}"
        b = origin + dt.timedelta(days=math.ceil(r["e"]) - 1)
        if a == b:
            return f"{approx}{a:%b} {a.day}"
        if a.month == b.month:
            return f"{approx}{a:%b} {a.day}–{b.day}"
        return f"{approx}{a:%b} {a.day}–{b:%b} {b.day}"
    unit = t.get("in", "week")
    if "from" in t:
        a, b = t["from"], t.get("to", t["from"])
        return f"{ABBR[unit]} {a}" if a == b else f"{ABBR_RANGE[unit]} {a}–{b}"
    if r["milestone"]:
        return f"{ABBR[unit]} {t['at']}"
    dur = t["duration"]
    word = {"day": "business days" if t.get("business") else "days", "week": "weeks", "month": "months"}[unit]
    if isinstance(dur, list) and dur[0] != dur[-1]:
        return f"{dur[0]}–{dur[-1]} {word}"
    n = dur[0] if isinstance(dur, list) else dur
    return f"{n} {word.replace('days', 'day').rstrip('s') if n == 1 else word}"


# ---------------------------------------------------------------- build

def build(spec):
    st = {"header_text": "#FFFFFF", "text_color": None, "muted_color": None, "font_size": "12",
          "font_family": None, "divider_color": None, **spec.get("style", {})}
    lay = {"content_width": 688, "label_pct": None, "space_em": 0.28, "cell_padding": 8,
           "bar_size": None, "fit": 0.90, **spec.get("layout", {})}
    tasks, cal, origin, zero_based = place_tasks(spec)
    unit = pick_unit(spec, tasks)
    axis = Axis(unit, cal, origin)
    for r in tasks:
        r["us"], r["ue"], r["ue_min"] = axis.u(r["s"]), axis.u(r["e"]), axis.u(r["e_min"])
    ncols = int(spec.get("weeks") or math.ceil(max(r["ue"] for r in tasks) - 1e-6))
    ncols = max(ncols, 1)
    if ncols > MAX_COLS[unit]:
        raise SystemExit(f"{ncols} {unit} columns is too many (max {MAX_COLS[unit]}); "
                         f"use a larger unit (scale.unit) or split the plan")

    show_dates = spec.get("show_dates", True)
    lead = 2 if show_dates else 1
    fs, ff = st["font_size"], st["font_family"]
    if lay["bar_size"] is None:  # same size as the row text keeps bar and labels on one line
        lay["bar_size"] = int(float(fs))
    texts = [fmt_dates(r, origin) for r in tasks]

    # widths that fit the longest task name and date text on one line
    char_w = 0.52 * float(fs)
    pad = 2 * lay["cell_padding"] + 4
    name_px = max(len(r["name"]) for r in tasks) * char_w + pad
    date_px = max(len(x) for x in texts) * char_w + pad
    need = name_px + (date_px if show_dates else 0)
    if lay["label_pct"] is None:
        lay["label_pct"] = round(min(50, max(30 if show_dates else 20, 100 * need / lay["content_width"])), 1)
    label_pct = float(lay["label_pct"])
    if show_dates:
        share = min(0.7, max(0.45, name_px / need))
        widths = [round(label_pct * share, 2), round(label_pct * (1 - share), 2)]
    else:
        widths = [label_pct]
    col_pct = (100 - sum(widths)) / ncols
    widths += [round(col_pct, 3)] * ncols
    widths[-1] = round(100 - sum(widths[:-1]), 3)
    col_px = lay["content_width"] * col_pct / 100

    none = {"border_left_style": "none", "border_top_style": "none", "border_right_style": "none"}
    if st["divider_color"]:
        body = {**none, "border_bottom_style": "solid", "border_bottom_width": 1,
                "border_bottom_color": st["divider_color"]}
    else:
        body = {**none, "border_bottom_style": "none"}
    head = {**none, "border_bottom_style": "none", "background_color": st["header_bg"]}

    def txt(t, bold=False, color=None, size=None, align=None):
        return para([seg(t, bold=bold or None, color=color, font_size=size or fs, font_family=ff)], align)

    # header row: label, (dates), groups merged over their columns
    hrow = [cell(txt(spec.get("label_header", "Phase"), True, st["header_text"]), style=head)]
    if show_dates:
        hrow.append(cell(txt("Dates", True, st["header_text"]), style=head))
    if cal:
        def key(i):
            c = axis.col_date(i)
            return c.year if unit == "month" else (c.year, c.month)
        groups, i = [], 0
        while i < ncols:
            n = 1
            while i + n < ncols and key(i + n) == key(i):
                n += 1
            c = axis.col_date(i)
            label = str(c.year) if unit == "month" else c.strftime("%B" if n * col_px >= 70 else "%b")
            if n * col_px < 26:
                label = label[-2:] if unit == "month" else label[:1]
            groups.append((label, n))
            i += n
    else:
        groups = [(PLURAL[unit] if ncols > 1 else PLURAL[unit][:-1], ncols)]
    for label, n in groups:
        hrow.append(cell(txt(label, True, st["header_text"], align="center"), span=n if n > 1 else None, style=head))
        hrow += [cell(span=0) for _ in range(n - 1)]
    rows = [{"kind": "header", "cells": hrow}]

    # tick row: day of month / week start / month name, or 1..N on a relative axis
    small = str(max(8, int(float(fs)) - 2))
    first = 0 if zero_based else 1
    trow = [cell(style=body) for _ in range(lead)]
    for i in range(ncols):
        if cal:
            c = axis.col_date(i)
            tick = str(c.day) if unit != "month" else c.strftime("%b")[: 3 if col_px >= 26 else 1]
        else:
            tick = str(i + first)
        trow.append(cell(txt(tick, color=st["muted_color"], size=small, align="center"), style=body))
    rows.append({"kind": "row", "cells": trow})

    # task rows
    colors = st["bar_colors"]
    nb_w = lay["space_em"] * lay["bar_size"]
    fit = float(lay["fit"])
    rstyle = spec.get("range_style", "upper")
    report = [{"unit": unit, "axis": "calendar" if cal else "relative", "columns": ncols,
               "label_pct": label_pct, "col_px": round(col_px, 1), "bar_size": lay["bar_size"], "fit": fit}]
    for i, (r, dtext) in enumerate(zip(tasks, texts)):
        color = r["src"].get("color") or colors[i % len(colors)]
        us, ue = max(r["us"], 0.0), min(r["ue"], float(ncols))
        if r["milestone"]:
            c0 = c1 = min(int(math.floor(us)), ncols - 1)
        else:
            c0 = int(math.floor(us + 1e-6))
            c1 = max(c0, int(math.ceil(ue - 1e-6)) - 1)
        if c0 >= ncols:
            raise SystemExit(f"task {r['name']!r} is outside the timeline")
        span = c1 - c0 + 1
        inner = span * col_px - 2 * lay["cell_padding"]

        def x(p):  # px from the start of the cell's text area to point p of the axis
            return min(max((p - c0) * col_px - lay["cell_padding"], 0.0), inner)

        size = str(lay["bar_size"])
        if r["milestone"]:
            glyph_w = 0.8 * lay["bar_size"]
            off = max(0, round((x(us) - glyph_w / 2) / nb_w))
            segs = ([seg(NBSP * off, font_size=size)] if off else []) + [seg(DIAMOND, color=color, font_size=size)]
            info = {"task": r["name"], "milestone_col": c0 + 1, "offset": off}
        else:
            solid_end = ue if (rstyle == "upper" or not r["range"]) else min(r["ue_min"], ue)
            solid = max(1, math.floor((x(solid_end) - x(us)) * fit / nb_w))
            tail = 0 if solid_end >= ue else max(0, math.floor((x(ue) - x(solid_end)) * fit / nb_w))
            off = max(0, round(x(us) / nb_w))  # all slack goes after the bar, where a narrower column takes it
            room = math.floor(inner * 0.985 / nb_w)  # never more than the cell holds on one line
            while off + solid + tail > room and off > 0:
                off -= 1
            segs = ([seg(NBSP * off, font_size=size)] if off else []) + [
                seg(NBSP * solid, background_color=color, font_size=size)]
            if tail:
                segs.append(seg(NBSP * tail, background_color=tint(color), font_size=size))
            info = {"task": r["name"], "cols": f"{c0 + 1}-{c1 + 1}", "offset": off, "nbsp": solid, "tail": tail}
        info["color"] = color
        row = [cell(txt(r["name"], color=st["text_color"]), style=body)]
        if show_dates:
            row.append(cell(txt(dtext, color=st["muted_color"]), style=body))
        row += [cell(style=body) for _ in range(c0)]
        row.append(cell(para(segs, "left"), span=span if span > 1 else None, style=body))
        row += [cell(span=0) for _ in range(span - 1)]
        row += [cell(style=body) for _ in range(ncols - c0 - span)]
        assert len(row) == len(hrow), (len(row), len(hrow))
        rows.append({"kind": "row", "cells": row})
        report.append(info)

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
    for line in report:
        print(json.dumps(line), file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv)
