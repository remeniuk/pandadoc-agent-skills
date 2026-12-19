#!/usr/bin/env python3
"""Build a native PandaDoc "process steps" table (step strip, step cards or vertical timeline).

Usage:
  python3 build_process_steps.py build spec.json > ops.json   # content_update operations array
  python3 build_process_steps.py choose spec.json             # which layout "auto" picks, and why
  python3 build_process_steps.py                              # this help and the spec fields

Spec (see assets/example-spec.json):
  layout       "strip" | "cards" | "timeline" | "auto" (default auto)
  name         table name, unique in the document (default "Process steps")
  numbering    "01" (default) | "1" | "none"
  cycle        true when the last step leads back to the first: the strip marks the last tile with ↻
  columns      cards per row, 2 or 3 (cards only; default 3, or 2 for 4 steps)
  steps        [{"title": "Kickoff", "when": "Week 1", "points": ["...", "..."], "text": "..."}]
               title is required; when, points (short bullets) and text (one sentence) are optional
  style        {"accent": "#2E5597",          # a colour the document already uses for headings or a table header
                "text_color": "#1F2937", "muted_color": "#6B7280",
                "font_size": 14, "font_family": null}
  insert       {"container": "<column uuid>", "index": 3}   -> create_content
               or {"page_section": "<section uuid>", "page_title": "How we work"} -> add_pages (new page)
"""
import json
import sys

LAYOUTS = ("strip", "cards", "timeline")
PAGE_UNITS = 708          # a portrait page's content width in editor units (816 page, ~54 margins)
WHITE = "#FFFFFF"


def mix(hex_color, t, other=WHITE):
    """hex_color mixed with `other`; t = share of `other` (0..1)."""
    a = [int(hex_color[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(other[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(a, b))


def luminance(hex_color):
    r, g, b = (int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5))
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in (r, g, b)]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def on(fill, dark_text):
    """Text colour that reads on `fill`: white on dark fills, the body colour on light ones."""
    return WHITE if luminance(fill) < 0.35 else dark_text


def ramp(accent, n):
    """n fills from the accent towards a lighter tint (dark to light reads as progress)."""
    if n == 1:
        return [accent]
    return [mix(accent, 0.45 * i / (n - 1)) for i in range(n)]


def choose(spec):
    steps = spec["steps"]
    n = len(steps)
    long_text = any(len(s.get("text", "")) > 140 or len(s.get("points", [])) > 4 for s in steps)
    many_points = sum(len(s.get("points", [])) >= 2 for s in steps) >= max(2, n // 2)
    longest_title = max(len(s["title"]) for s in steps)
    if n > 9 or long_text:
        return "timeline", f"{n} steps or long step text: one row per step reads best"
    if n <= 5 and longest_title <= 22 and not any(len(s.get("text", "")) > 90 for s in steps):
        return "strip", f"{n} short steps fit side by side"
    if 3 <= n <= 9 and many_points:
        return "cards", f"{n} steps with bullet points: a grid of cards"
    return "timeline", "default for steps that do not fit side by side"


def check(spec):
    errs = []
    steps = spec.get("steps") or []
    if not steps:
        errs.append("steps: at least one step is needed")
    for i, s in enumerate(steps):
        if not str(s.get("title", "")).strip():
            errs.append(f"steps[{i}].title is empty")
    layout = spec.get("layout", "auto")
    if layout not in LAYOUTS + ("auto",):
        errs.append(f"layout must be one of {LAYOUTS + ('auto',)}")
    if layout == "strip" and len(steps) > 5:
        errs.append("strip holds at most 5 steps on a portrait page: use cards or timeline")
    if layout == "cards" and not 2 <= len(steps) <= 12:
        errs.append("cards: 2 to 12 steps")
    st = spec.get("style", {})
    for k in ("accent", "text_color", "muted_color"):
        v = st.get(k)
        if v and not (isinstance(v, str) and len(v) == 7 and v.startswith("#")):
            errs.append(f"style.{k} must be #RRGGBB")
    ins = spec.get("insert", {})
    if not (ins.get("container") or ins.get("page_section")):
        errs.append("insert: give container (+ index) or page_section")
    return errs


class Builder:
    def __init__(self, spec):
        st = spec.get("style", {})
        self.accent = st.get("accent") or "#2E5597"
        self.text = st.get("text_color") or "#1F2937"
        self.muted = st.get("muted_color") or "#6B7280"
        self.fs = int(st.get("font_size") or 14)
        self.fs_given = bool(st.get("font_size"))       # a size the document's body text carries: put it on every segment
        self.family = st.get("font_family")
        self.numbering = spec.get("numbering", "01")
        self.cycle = bool(spec.get("cycle"))

    def seg(self, text, size=None, **marks):
        s = {"kind": "text", "text": text}
        s.update({k: v for k, v in marks.items() if v not in (None, False)})
        size = size or self.fs
        if size != self.fs or self.fs_given:
            s["font_size"] = str(size)
        if self.family:
            s["font_family"] = self.family
        return s

    def para(self, *segs, align=None):
        p = {"kind": "paragraph", "segments": list(segs)}
        if align:
            p["align"] = align
        return p

    def bullets(self, items, color=None):
        return {"kind": "bulleted-list",
                "items": [{"segments": [self.seg(i, color=color)]} for i in items]}

    def num(self, i):
        return {"01": f"{i + 1:02d}", "1": str(i + 1)}.get(self.numbering, "")

    @staticmethod
    def cell(paras, fill=WHITE, gap=6, **extra):
        st = {"background_color": fill}
        for side in ("left", "right", "top", "bottom"):   # white borders read as gaps between tiles
            st.update({f"border_{side}_style": "solid", f"border_{side}_width": gap,
                       f"border_{side}_color": WHITE})
        c = {"content": {"paragraphs": paras}, "style": st}
        c.update(extra)
        return c

    @staticmethod
    def hidden_header(n):
        return {"kind": "header", "cells": [{"content": {"paragraphs": []}} for _ in range(n)]}

    def body(self, s, color):
        out = []
        if s.get("text"):
            out.append(self.para(self.seg(s["text"], color=color)))
        if s.get("points"):
            out.append(self.bullets(s["points"], color=None if color == self.text else color))
        return out

    # A. strip: a coloured tile per step (number, title, when), details under each tile
    def strip(self, steps):
        fills = ramp(self.accent, len(steps))
        tiles = []
        for i, (s, f) in enumerate(zip(steps, fills)):
            fg = on(f, self.text)
            paras = []
            if self.num(i):
                last = i == len(steps) - 1
                mark = ("  ↻" if self.cycle else "") if last else "  ›"   # no arrow after the last step
                paras.append(self.para(self.seg(f"{self.num(i)}{mark}", self.fs - 2, bold=True, color=fg)))
            paras.append(self.para(self.seg(s["title"], self.fs + 4, bold=True, color=fg)))
            if s.get("when"):
                paras.append(self.para(self.seg(s["when"], self.fs - 2,
                                                color=mix(fg, 0.25, f) if fg == WHITE else self.muted)))
            tiles.append(self.cell(paras, f))
        rows = [self.hidden_header(len(steps)), {"kind": "row", "cells": tiles}]
        if any(s.get("points") or s.get("text") for s in steps):
            tint = mix(self.accent, 0.94)
            rows.append({"kind": "row", "cells": [self.cell(self.body(s, self.text), tint) for s in steps]})
        w = round(100 / len(steps), 2)
        return rows, [w] * (len(steps) - 1) + [round(100 - w * (len(steps) - 1), 2)]

    # B. cards: a grid of light tiles with a big number, a bold title and bullets
    def cards(self, steps, cols):
        tint = mix(self.accent, 0.94)
        tiles = []
        for i, s in enumerate(steps):
            paras = []
            if self.num(i):
                paras.append(self.para(self.seg(self.num(i).lstrip("0") or "0", self.fs * 2 + 2, bold=True,
                                                color=self.accent)))
            title = self.seg(s["title"], self.fs, bold=True, color=self.text)
            paras.append(self.para(title))
            if s.get("when"):
                paras.append(self.para(self.seg(s["when"], self.fs - 2, color=self.muted)))
            paras += self.body(s, self.text)
            tiles.append(self.cell(paras, tint, gap=8))
        while len(tiles) % cols:                               # fill the last row with blank white tiles
            tiles.append(self.cell([], WHITE, gap=8))
        rows = [self.hidden_header(cols)] + [{"kind": "row", "cells": tiles[r:r + cols]}
                                             for r in range(0, len(tiles), cols)]
        w = round(100 / cols, 2)
        return rows, [w] * (cols - 1) + [round(100 - w * (cols - 1), 2)]

    # C. timeline: a coloured number badge, the step, and when on the right
    def timeline(self, steps):
        fills = ramp(self.accent, len(steps))
        has_when = any(s.get("when") for s in steps)
        rows = [self.hidden_header(3 if has_when else 2)]
        for i, (s, f) in enumerate(zip(steps, fills)):
            badge = self.cell([self.para(self.seg(self.num(i) or "•", self.fs + 2, bold=True, color=on(f, self.text)),
                                         align="center")], f, gap=4)
            paras = [self.para(self.seg(s["title"], bold=True, color=self.text))]
            if s.get("text"):
                paras.append(self.para(self.seg(s["text"], color=self.muted)))
            if s.get("points"):
                paras.append(self.para(self.seg(", ".join(s["points"]), color=self.muted)))
            cells = [badge, self.cell(paras, WHITE, gap=4)]
            if has_when:
                cells.append(self.cell([self.para(self.seg(s.get("when", ""), bold=True, color=self.accent),
                                                  align="right")] if s.get("when") else [], WHITE, gap=4))
            rows.append({"kind": "row", "cells": cells})
        longest_when = max((len(s.get("when", "")) for s in steps), default=0)
        when_pct = min(30, max(14, round((longest_when * self.fs * 0.6 + 24) / PAGE_UNITS * 100)))
        badge_pct = max(8, round((3 * (self.fs + 2) * 0.65 + 24) / PAGE_UNITS * 100))
        widths = [badge_pct, 100 - badge_pct - when_pct, when_pct] if has_when else [badge_pct, 100 - badge_pct]
        return rows, widths


def build(spec):
    errs = check(spec)
    if errs:
        raise SystemExit("spec errors:\n  " + "\n  ".join(errs))
    layout = spec.get("layout", "auto")
    if layout == "auto":
        layout, why = choose(spec)
        print(f"layout auto -> {layout}: {why}", file=sys.stderr)
    b = Builder(spec)
    steps = spec["steps"]
    if layout == "strip":
        rows, widths = b.strip(steps)
    elif layout == "cards":
        cols = spec.get("columns") or (2 if len(steps) in (2, 4) else 3)
        rows, widths = b.cards(steps, cols)
    else:
        rows, widths = b.timeline(steps)
    n = len(widths)
    assert all(len(r["cells"]) == n for r in rows), "every row needs one cell per column"
    table = {"show_header": False, "name": spec.get("name") or "Process steps", "rows": rows, "widths": widths}
    block = {"type": "table_block", "table": table}
    ins = spec["insert"]
    if ins.get("page_section"):
        blocks = []
        if ins.get("page_title"):
            blocks.append({"type": "text_block", "text": {"paragraphs": [
                {"kind": "header-two", "segments": [b.seg(ins["page_title"])]}]}})
        blocks.append(block)
        return [{"operation": "edit_document_structure", "arguments": {"edit": {
            "action": "add_pages", "section_uuid": ins["page_section"],
            "pages": [{"name": ins.get("page_title") or table["name"], "blocks": blocks}]}}}]
    return [{"operation": "create_content", "arguments": {"blocks": [{
        "block": block, "target_container_uuid": ins["container"], "target_index": ins.get("index", 0)}]}}]


def main(argv):
    if len(argv) < 3 or argv[1] not in ("build", "choose"):
        print(__doc__)
        return 0
    spec = json.load(open(argv[2]))
    if argv[1] == "choose":
        print("%s: %s" % choose(spec))
        return 0
    json.dump(build(spec), sys.stdout, ensure_ascii=False, separators=(",", ":"))
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
