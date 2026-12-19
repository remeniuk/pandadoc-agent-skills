#!/usr/bin/env python3
"""Table spec (what an agent reads off a screenshot or a CSV) -> .xlsx, so sheet_table.py build can use it.

  python spec2xlsx.py spec.json out.xlsx      # prints formula checks: computed vs the value shown in the source

Spec:
{
  "name": "Rate card",
  "widths": [30, 12, 12],                 # optional, characters per column (Excel-like)
  "lines": "rows" | "grid" | "none",      # rules between rows (default rows), "grid" adds vertical lines too
  "line_color": "#D0D7E2",
  "rows": [                               # one list per row, one item per column; a merged area lists only its anchor
    [{"v": "Item", "b": 1, "bg": "#1F3864", "color": "#FFFFFF"}, {"v": "Qty"}, {"v": "Total"}],
    ["Widget", 3, {"v": 30, "f": "=B2*10", "fmt": "$#,##0.00"}],
    [{"v": "Phase 2", "span": 3, "bg": "#F2F2F2", "b": 1}]
  ]
}
Cell = plain value, or {v, f, fmt, t, b, i, color, bg, align, span, rspan, line_top, line_bottom}.
  t: 1 keeps v as text (ids, codes, "0,70"); span/rspan merge right/down; a row under an rspan lists
  only the cells that are not covered. Spec "header": false when the source has no header row.
  Numbers are recognised only when the whole cell is one ("$1,200.50", "(480)", "8.5%").
"v" is what the source shows; with "f" it is checked against the formula's result.
"""
import json
import sys

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from sheet_table import Sheet, infer_fmt, parse_num  # noqa: E402

FMT_GUESS = [("$", '"$"#,##0'), ("€", '"€"#,##0'), ("£", '"£"#,##0'), ("%", "0%")]


def hexc(c):
    return c.lstrip("#").upper() if c else None


def guess_fmt(text):
    """Excel format that shows the parsed number exactly as the source wrote it."""
    if not isinstance(text, str) or isinstance(parse_num(text), str) or parse_num(text) is None:
        return None
    return infer_fmt(text)


def main(spec_path, out):
    spec = json.load(open(spec_path))
    wb = Workbook()
    ws = wb.active
    ncols = max(sum((c.get("span", 1) if isinstance(c, dict) else 1) for c in row) for row in spec["rows"])
    lines = spec.get("lines", "rows")
    lc = hexc(spec.get("line_color", "#D0D7E2"))
    thin = Side(style="thin", color=lc)
    shown, formulas, taken = {}, {}, set()
    if spec.get("header") is False:
        wb.properties.keywords = "noheader"
    for r, row in enumerate(spec["rows"], 1):
        c = 1
        for cell in row:
            d = cell if isinstance(cell, dict) else {"v": cell}
            v = d.get("v")
            while ws.cell(r, c).coordinate in taken:            # covered by a merge from a row above
                c += 1
            num = v if d.get("t") else (parse_num(v) if isinstance(v, str) else v)
            x = ws.cell(r, c)
            if d.get("f"):
                x.value = d["f"] if d["f"].startswith("=") else "=" + d["f"]
                formulas[x.coordinate] = x.value
                shown[x.coordinate] = num
            else:
                x.value = num if isinstance(num, (int, float)) else v
            nf = "@" if d.get("t") else (d.get("fmt") or guess_fmt(v))
            if nf:
                x.number_format = nf
            x.font = Font(bold=bool(d.get("b")), italic=bool(d.get("i")), color=hexc(d.get("color")))
            if d.get("bg"):
                x.fill = PatternFill("solid", start_color=hexc(d["bg"]), end_color=hexc(d["bg"]))
            if d.get("align"):
                x.alignment = Alignment(horizontal=d["align"])
            span, rspan = d.get("span", 1), d.get("rspan", 1)
            if span > 1 or rspan > 1:
                ws.merge_cells(start_row=r, start_column=c, end_row=r + rspan - 1, end_column=c + span - 1)
                for rr in range(r + 1, r + rspan):
                    for cc in range(c, c + span):
                        taken.add(ws.cell(rr, cc).coordinate)
            for cc in range(c, c + span):
                y = ws.cell(r, cc)
                top = Side(style="medium", color=hexc(d["line_top"])) if d.get("line_top") else None
                bot = Side(style="medium", color=hexc(d["line_bottom"])) if d.get("line_bottom") else (
                    thin if lines in ("rows", "grid") and r < len(spec["rows"]) else None)
                side = thin if lines == "grid" else None
                y.border = Border(top=top, bottom=bot, left=side, right=side)
            c += span
    for rng in spec.get("merges", spec.get("merge", [])):      # "A1:A3": merges given as ranges
        ws.merge_cells(rng)
    for i, w in enumerate(spec.get("widths") or [], 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    wb.save(out)
    # check: do the inferred formulas reproduce what the source shows?
    vals = {k: (ws[k].value if not isinstance(ws[k].value, str) or not ws[k].value.startswith("=") else None)
            for row in ws.iter_rows() for x in row for k in [x.coordinate] if x.value is not None}
    calc = Sheet({k: v for k, v in vals.items() if v is not None}, formulas).all()
    bad = 0
    for k, f in formulas.items():
        want, got = shown.get(k), calc.get(k)
        if isinstance(want, (int, float)) and isinstance(got, (int, float)) and abs(want - got) > max(0.011, abs(want) * 1e-4):
            bad += 1
            print(f"  MISMATCH {k}: source shows {want}, {f} gives {round(got, 4)} -> kept the source value, no formula",
                  file=sys.stderr)
            ws[k].value = want
    if bad:
        wb.save(out)
    print(f"{spec_path}: {len(spec['rows'])} rows x {ncols} cols, {len(formulas)} formulas, {bad} mismatches",
          file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
