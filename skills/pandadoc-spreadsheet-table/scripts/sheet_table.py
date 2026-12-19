#!/usr/bin/env python3
"""Spreadsheet range -> native PandaDoc table, with formulas kept in document metadata.

  build  book.xlsx [--range A1:G22] [--font-size 10] [--name Budget] --container UUID --index N
         -> ops.json (content_update create_content) and meta.json (documents_update metadata)
  recalc --table table.json --meta meta.json --set C5=20 [--set F20=9%]
         -> update.json (content_update update_content: only the cells whose value changed)

PandaDoc tables have no formulas. The workbook's formulas are stored on the document as metadata
("sheet.<name>.fx1" = "E4:E6=C4*D4": one formula filled down/right over a range), so any agent that
reads the document can recompute the table after an edit, without the original file.
"""
import argparse, json, math, re, sys

# ---------------------------------------------------------------- A1 helpers
def col2n(c):
    n = 0
    for ch in c: n = n * 26 + ord(ch) - 64
    return n

def n2col(n):
    s = ""
    while n: n, r = divmod(n - 1, 26); s = chr(65 + r) + s
    return s

REF = re.compile(r"(\$?)([A-Z]{1,3})(\$?)(\d+)")
RNG = re.compile(r"\$?[A-Z]{1,3}\$?\d+:\$?[A-Z]{1,3}\$?\d+")

def shift(formula, dr, dc):
    """Move relative references by dr rows, dc columns (like Excel fill). Strings are left alone."""
    parts = re.split(r'("[^"]*")', formula)
    def mv(m):
        ca, c, ra, r = m.groups()
        c2 = c if ca else n2col(col2n(c) + dc)
        r2 = r if ra else str(int(r) + dr)
        return f"{ca}{c2}{ra}{r2}"
    return "".join(p if p.startswith('"') else REF.sub(mv, p) for p in parts)

def cells_in(rng):
    a, b = rng.split(":") if ":" in rng else (rng, rng)
    (c1, r1), (c2, r2) = [(col2n(REF.fullmatch(x).group(2)), int(REF.fullmatch(x).group(4)))
                          for x in (a.replace("$", ""), b.replace("$", ""))]
    return [(r, c) for r in range(r1, r2 + 1) for c in range(c1, c2 + 1)]

# ---------------------------------------------------------------- formula engine
FUNCS = {
    "SUM": lambda *a: sum(_flat(a)), "MIN": lambda *a: min(_flat(a)), "MAX": lambda *a: max(_flat(a)),
    "AVERAGE": lambda *a: (lambda v: sum(v) / len(v))(_flat(a)),
    "ROUND": lambda x, n=0: _xround(x, n), "ROUNDUP": lambda x, n=0: math.ceil(x * 10 ** n) / 10 ** n,
    "ROUNDDOWN": lambda x, n=0: math.floor(x * 10 ** n) / 10 ** n, "ABS": abs,
    "IF": lambda c, a, b=0: a if c else b, "COUNT": lambda *a: len(_flat(a)),
}

def _xround(x, n=0):
    q = 10 ** int(n)
    return math.floor(abs(x) * q + 0.5) / q * (1 if x >= 0 else -1)

def _flat(a):
    out = []
    for x in a:
        if isinstance(x, list): out += [v for v in x if isinstance(v, (int, float))]
        elif isinstance(x, (int, float)): out.append(x)
    return out

def to_python(f):
    f = f.lstrip("=")
    f = RNG.sub(lambda m: f'_R("{m.group(0).replace("$", "")}")', f)
    f = re.sub(r'(?<![A-Z"_:])(\$?[A-Z]{1,3}\$?\d+)(?![\d(":])', lambda m: f'_V("{m.group(1).replace("$", "")}")', f)
    f = re.sub(r"(\d+(?:\.\d+)?)%", r"(\1/100)", f)
    f = f.replace("^", "**").replace("<>", "!=")
    f = re.sub(r"(?<![<>!=])=(?!=)", "==", f)
    return re.sub(r"\b([A-Z]+)\(", lambda m: f'_F["{m.group(1)}"](', f)

class Sheet:
    def __init__(self, values, formulas):
        self.v, self.f, self.cache = dict(values), dict(formulas), {}

    def get(self, a1):
        if a1 in self.f:
            if a1 not in self.cache:
                self.cache[a1] = None  # cycle guard
                self.cache[a1] = eval(to_python(self.f[a1]), {"__builtins__": {}},
                                      {"_V": self._num, "_R": self._rng, "_F": FUNCS})
            return self.cache[a1]
        return self.v.get(a1)

    def _num(self, a1):
        x = self.get(a1)
        return 0 if x is None or isinstance(x, str) else x

    def _rng(self, rng):
        return [self.get(f"{n2col(c)}{r}") for r, c in cells_in(rng)]

    def all(self):
        return {a: self.get(a) for a in set(self.v) | set(self.f)}

# ---------------------------------------------------------------- formula compression (metadata)
def r1c1(formula, r, c):
    def rel(m):
        ca, cc, ra, rr = m.groups()
        cs = f"C{col2n(cc)}" if ca else f"C[{col2n(cc) - c}]"
        rs = f"R{rr}" if ra else f"R[{int(rr) - r}]"
        return rs + cs
    return REF.sub(rel, formula)

def compress(formulas):
    """Group cells that share one relative formula into fill-down / fill-right runs."""
    left, runs = dict(formulas), []
    for a1 in sorted(formulas, key=lambda a: (col2n(REF.fullmatch(a).group(2)), int(REF.fullmatch(a).group(4)))):
        if a1 not in left: continue
        m = REF.fullmatch(a1); c, r = col2n(m.group(2)), int(m.group(4))
        key = r1c1(left.pop(a1), r, c)
        r2 = r
        while (n := f"{m.group(2)}{r2 + 1}") in left and r1c1(left[n], r2 + 1, c) == key:
            left.pop(n); r2 += 1
        c2 = c
        if r2 == r:
            while (n := f"{n2col(c2 + 1)}{r}") in left and r1c1(left[n], r, c2 + 1) == key:
                left.pop(n); c2 += 1
        end = f"{n2col(c2)}{r2}"
        f0 = formulas[a1].lstrip("=")
        runs.append(f"{a1}:{end}={f0}" if end != a1 else f"{a1}={f0}")
    return runs

def expand(runs):
    out = {}
    for run in runs:
        target, f = run.split("=", 1)
        cells = cells_in(target)
        r0, c0 = cells[0]
        for r, c in cells:
            out[f"{n2col(c)}{r}"] = shift("=" + f, r - r0, c - c0)
    return out

def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:30]

def meta_for(name, origin, runs, width):
    key = slug(name)
    meta = {f"sheet.{key}": f"table={name};origin={origin};cols={width};fx={len(runs)}"}
    for i, run in enumerate(runs, 1):
        if len(run) > 100:
            print(f"WARNING formula longer than 100 chars, not stored in metadata: {run}", file=sys.stderr)
            continue
        meta[f"sheet.{key}.fx{i}"] = run
    return meta

def read_meta(meta, name=None):
    heads = [k for k in meta if k.startswith("sheet.") and k.count(".") == 1]
    key = slug(name) if name else heads[0].split(".", 1)[1]
    info = dict(p.split("=", 1) for p in meta[f"sheet.{key}"].split(";"))
    runs = [meta[f"sheet.{key}.fx{i}"] for i in range(1, int(info["fx"]) + 1)]
    return info["table"], info["origin"], int(info["cols"]), runs

# ---------------------------------------------------------------- number formats
def fmt(value, nf):
    if value is None: return ""
    if isinstance(value, str): return value
    secs = (nf or "General").split(";")
    if value < 0 and len(secs) > 1:                    # "#,##0;(#,##0)": the negative section, no minus
        neg = secs[1]
        body = fmt(-value, neg.replace("(", "").replace(")", "").replace("-", ""))
        return f"({body})" if "(" in neg else f"-{body}"
    nf = secs[0]
    if nf == "@":
        return str(value)
    if nf == "General":
        return f"{value:,.10g}" if isinstance(value, float) and value != int(value) else f"{int(value):,}" if abs(value) >= 1000 else f"{value:g}"
    pct = "%" in nf
    x = value * 100 if pct else value
    dec = len(m.group(1)) if (m := re.search(r"\.(0+)", nf)) else 0
    s = f"{abs(x):,.{dec}f}" if "," in nf else f"{abs(x):.{dec}f}"
    cur = m.group(1) if (m := re.search(r'"([^"]+)"|\[\$([^\]-]+)', nf)) and m.group(1) else (
        m.group(2) if m else ("$" if "$" in nf else ""))
    neg = "-" if x < 0 else ""
    return f"{neg}{cur}{s}{'%' if pct else ''}"

def infer_fmt(text):
    """Number format that writes a new value the way the cell already shows its old one."""
    t = text.strip()
    paren = t.startswith("(") and t.endswith(")")
    t = t.strip("()")
    cur = re.match(r"^-?([^\d\-.,]*)", t).group(1)
    dec = len(m.group(1)) if (m := re.search(r"\.(\d+)", t)) else 0
    body = ("#,##0" if "," in t else "0") + ("." + "0" * dec if dec else "")
    f = (f'"{cur}"' if cur else "") + body + ("%" if t.endswith("%") else "")
    return f"{f};({f})" if paren else f

NUM = re.compile(r"(\()?(-)?([$€£¥₹])?(-)?(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?(%)?(\))?")

def parse_num(text):
    """A number only when the whole cell is one: "$1,200.50", "-3", "(480)", "8.5%".
    Codes, dates, "Under 50", "0,70" and zero-padded ids ("0172") stay text."""
    if not isinstance(text, str):
        return text
    t = text.strip().replace(" ", "").replace(" ", "")
    if not t:
        return None
    m = NUM.fullmatch(t)
    if not m or bool(m.group(1)) != bool(m.group(8)):
        return text
    digits = m.group(5)
    if len(digits) > 1 and digits.startswith("0") and "," not in digits:
        return text                                    # leading zeros: an id, not a number
    x = float(digits.replace(",", "") + (m.group(6) or ""))
    if m.group(1) or m.group(2) or m.group(4):
        x = -x
    if m.group(7):
        x = round(x / 100, 12)
    return int(x) if x == int(x) and not m.group(6) and not m.group(7) else x

# ---------------------------------------------------------------- build
def argb(c):
    if c is None or c.type != "rgb" or not isinstance(c.rgb, str): return None
    return "#" + c.rgb[-6:].upper()

def build(a):
    import openpyxl
    wb_f = openpyxl.load_workbook(a.book)
    ws = wb_f[a.sheet] if a.sheet else wb_f.active
    rng = a.range or ws.dimensions
    cells = cells_in(rng)
    r1, c1 = cells[0]; r2, c2 = cells[-1]
    width = c2 - c1 + 1
    values, formulas = {}, {}
    for r, c in cells:
        x = ws.cell(r, c).value
        if isinstance(x, str) and x.startswith("="): formulas[f"{n2col(c)}{r}"] = x
        elif x is not None: values[f"{n2col(c)}{r}"] = x
    calc = Sheet(values, formulas).all()

    merges, vfake = {}, {}
    for mr in ws.merged_cells.ranges:
        merges[(mr.min_row, mr.min_col)] = (mr.max_row - mr.min_row + 1, mr.max_col - mr.min_col + 1)
        for rr in range(mr.min_row, mr.max_row + 1):          # PandaDoc does not render row_span: fake it
            for cc in range(mr.min_col, mr.max_col + 1):
                vfake[(rr, cc)] = (rr > mr.min_row, rr < mr.max_row)
        for rr in range(mr.min_row, mr.max_row + 1):
            for cc in range(mr.min_col, mr.max_col + 1):
                if (rr, cc) != (mr.min_row, mr.min_col):
                    merges[(rr, cc)] = ("cov", rr > mr.min_row, cc > mr.min_col)

    def border(side):
        if not side or not side.style: return None
        w = {"thin": 1, "hair": 1, "medium": 2, "thick": 3, "double": 3}.get(side.style, 1)
        return {"style": "solid", "width": w, "color": argb(side.color) or "#000000"}

    def cell_json(r, c, span):
        x = ws.cell(r, c)
        a1 = f"{n2col(c)}{r}"
        text = fmt(calc.get(a1), x.number_format) if a1 in calc else ""
        seg = {"kind": "text", "text": text}
        if a.font_size: seg["font_size"] = a.font_size
        if x.font.b: seg["bold"] = True
        if x.font.i: seg["italic"] = True
        if (col := argb(x.font.color)) and col != "#000000": seg["color"] = col
        para = {"kind": "paragraph", "segments": [seg] if text else []}
        h = x.alignment.horizontal
        if h in ("center", "right", "left"): para["align"] = h
        elif isinstance(calc.get(a1), (int, float)): para["align"] = "right"
        st = {s: "none" for s in ("border_left_style", "border_right_style", "border_top_style", "border_bottom_style")}
        # A line between two rows is drawn once: as this cell's top unless the cell above has a bottom.
        for side, b in (("bottom", border(x.border.bottom)), ("top", border(x.border.top))):
            if b and not (side == "top" and r > r1 and border(ws.cell(r - 1, c).border.bottom)):
                st.update({f"border_{side}_style": b["style"], f"border_{side}_width": b["width"],
                           f"border_{side}_color": b["color"]})
        if x.fill and x.fill.fill_type == "solid" and (bg := argb(x.fill.start_color)):
            st["background_color"] = bg
        if grid:
            st = {k: v for k, v in st.items() if not k.startswith("border_")}
        if r == r1 and "background_color" not in st:
            st["background_color"] = "#FFFFFF"   # PandaDoc shades the header row unless told otherwise
        if para.get("align") == "left":
            del para["align"]
        out = {"content": {"paragraphs": [para] if text or "align" in para else []}}
        if st:
            out["style"] = st
        if span[1] > 1: out["col_span"] = span[1]
        return out

    # Full-grid tables: PandaDoc draws a grid by default, so borders are left out (payload ~3x smaller).
    sides = [ws.cell(r, c).border for r, c in cells]
    grid = sum(bool(b.left and b.left.style and b.right and b.right.style) for b in sides) >= 0.6 * len(sides)

    def vline(cell, r, c):
        up, down = vfake.get((r, c), (False, False))
        if up or down:
            st = cell.setdefault("style", {})
            st.setdefault("border_left_style", "solid" if grid else "none")
            st.setdefault("border_right_style", "solid" if grid else "none")
            if up: st["border_top_style"] = "none"
            if down: st["border_bottom_style"] = "none"
            for k in ("border_top", "border_bottom"):
                if st.get(k + "_style") == "none":
                    st.pop(k + "_width", None); st.pop(k + "_color", None)
        return cell

    rows = []
    for r in range(r1, r2 + 1):
        span0 = merges.get((r, c1), (1, 1))
        if r > r1 and span0 == (1, width):                       # full-width merge -> section row
            rows.append({"kind": "section", "cells": [cell_json(r, c1, (1, 1))]})
            continue
        row = []
        for c in range(c1, c2 + 1):
            span = merges.get((r, c), (1, 1))
            if span[0] == "cov" and span[2] and not span[1]:
                row.append({"content": {"paragraphs": []}, "col_span": 0})
            elif span[0] == "cov":                       # below a vertical merge: an empty cell of the merge
                anchor_c = c
                while merges.get((r, anchor_c), (1, 1))[0] == "cov" and merges[(r, anchor_c)][2]:
                    anchor_c -= 1
                cov = {"content": {"paragraphs": []}}
                if anchor_c != c: cov["col_span"] = 0
                row.append(vline(cov, r, c))
            else:
                row.append(vline(cell_json(r, c, span), r, c))
        rows.append({"kind": "header" if r == r1 else "row", "cells": row})

    # Column share: the Excel width, but never narrower than the longest unmerged text in it
    # (the document font is wider than Calibri, so short headers like "Discount" would wrap).
    def longest(c):
        n = 0
        for r in range(r1, r2 + 1):
            if merges.get((r, c), (1, 1))[0] != 1: continue
            a1 = f"{n2col(c)}{r}"
            t = fmt(calc.get(a1), ws.cell(r, c).number_format) if a1 in calc else ""
            n = max(n, len(t) + (2 if ws.cell(r, c).font.b else 1))
        return n
    # A full-width table holds ~90 characters of body text. Short columns (numbers) get what their
    # longest text needs; the rest of the width goes to text columns in proportion to their Excel widths.
    # Widths in characters. Floor: the longest word or number in the column (merged text counts too,
    # spread over its columns), so nothing breaks mid-word. Target: the source width (spec/Excel), else the
    # longest line capped at 40. Then everything is scaled to 100%, so a width is never negative.
    cols = range(c1, c2 + 1)
    floor = {c: 3 for c in cols}
    for r in range(r1, r2 + 1):
        for c in cols:
            sp = merges.get((r, c), (1, 1))
            if sp[0] == "cov": continue
            a1 = f"{n2col(c)}{r}"
            t = fmt(calc.get(a1), ws.cell(r, c).number_format) if a1 in calc else ""
            word = max((len(w) for w in t.split()), default=0) + (2 if ws.cell(r, c).font.b else 1)
            for cc in range(c, c + sp[1]):
                if cc in floor: floor[cc] = max(floor[cc], word / sp[1])
    def target(c):
        cd = ws.column_dimensions.get(n2col(c))
        xw = cd.width if cd is not None and cd.customWidth else None   # openpyxl reports 13 for unset widths
        return xw if xw else min(max(longest(c), 4), 40)
    w = [max(floor[c] * 1.15, target(c)) for c in cols]
    # Fit check in page units: a portrait page gives a table ~708 units; a cell has ~18 units of padding and a
    # character is ~0.65 x (caps, digits) the font size. Keep the theme font (14) if the longest words fit, else the largest
    # smaller size that fits; then give each column at least its longest word and share the rest by target width.
    PAGE, PAD = 708, 18
    def floor_units(fs, k=0.65): return [floor[c] * fs * k + PAD for c in cols]
    # Mixed-case text averages ~0.55 x font: that decides the font; widths use the safer 0.65.
    fs = int(a.font_size) if a.font_size else next((f for f in (14, 12, 11, 10, 9, 8) if sum(floor_units(f, 0.55)) <= PAGE), 8)
    if not a.font_size and fs < 14:
        for row in rows:
            for cell in row["cells"]:
                for para in cell["content"]["paragraphs"]:
                    for seg in para.get("segments", []):
                        seg.setdefault("font_size", str(fs))
        print(f"wide table: font {fs}px so the longest words fit", file=sys.stderr)
    base = floor_units(fs)
    spare = max(PAGE - sum(base), 0)
    tw = [max(target(c) - floor[c] * 1.15, 0) for c in cols]
    w = [b + (spare * t / sum(tw) if sum(tw) else spare / len(base)) for b, t in zip(base, tw)]
    widths = [round(x / sum(w) * 100, 2) for x in w]
    widths[-1] = round(100 - sum(widths[:-1]), 2)
    no_header = "noheader" in (wb_f.properties.keywords or "")
    if no_header:                                      # source has no header row: hidden empty one on top
        rows[0]["kind"] = "row"
        rows.insert(0, {"kind": "header", "cells": [{"content": {"paragraphs": []}} for _ in cols]})
    table = {"show_header": not no_header, "name": a.name, "rows": rows, "widths": widths}
    if a.page_section:
        heading = {"type": "text_block", "text": {"paragraphs": [{"kind": "header-two", "segments": [
            {"kind": "text", "text": a.page_title or a.name}]}]}}
        ops = [{"operation": "edit_document_structure", "arguments": {"edit": {
            "action": "add_pages", "section_uuid": a.page_section,
            "pages": [{"name": a.page_title or a.name, "blocks": [heading, {"type": "table_block", "table": table}]}]}}}]
    else:
        ops = [{"operation": "create_content", "arguments": {"blocks": [{
            "block": {"type": "table_block", "table": table},
            "target_container_uuid": a.container, "target_index": a.index}]}}]
    runs = compress(formulas)
    assert expand(runs) == {k: "=" + v.lstrip("=") for k, v in formulas.items()}, "compression round-trip"
    meta = meta_for(a.name, f"{n2col(c1)}{r1}", runs, width)
    json.dump(ops, open(a.out, "w"), separators=(",", ":"), ensure_ascii=False)
    json.dump(meta, open(a.meta, "w"), indent=1)
    print(f"{r2 - r1 + 1} rows x {width} cols, {len(formulas)} formulas in {len(runs)} metadata runs", file=sys.stderr)
    for k, v in meta.items(): print(f"  {k} = {v}", file=sys.stderr)

# ---------------------------------------------------------------- recalc
def table_grid(block, origin):
    """Map the table read from content_get to A1 cells: {a1: (cell, row)}."""
    m = REF.fullmatch(origin); c0, r0 = col2n(m.group(2)), int(m.group(4))
    grid = {}
    for i, row in enumerate(block["rows"]):
        for j, cell in enumerate(row["cells"]):
            if cell.get("col_span") == 0 or cell.get("row_span") == 0: continue
            grid[f"{n2col(c0 + j)}{r0 + i}"] = cell
    return grid

def cell_text(cell):
    return "".join(s.get("text", "") for p in cell["content"]["paragraphs"] for s in p.get("segments", []))

def find_table(doc, name):
    stack = [doc]
    while stack:
        x = stack.pop()
        if isinstance(x, dict):
            t = x.get("table") if isinstance(x.get("table"), dict) else (
                x.get("content") if x.get("type") == "table" else None)   # content_get(get_blocks) shape
            if t and (t.get("name") == name or name is None) and "rows" in t:
                return x.get("uuid") or x.get("block_uuid"), t
            stack += list(x.values())
        elif isinstance(x, list): stack += x
    sys.exit(f"table {name!r} not found")

def recalc(a):
    meta = json.load(open(a.meta))
    meta = meta.get("metadata", meta)
    name, origin, width, runs = read_meta(meta, a.name)
    block_uuid, table = find_table(json.load(open(a.table)), name)
    grid = table_grid(table, origin)
    formulas = expand(runs)
    values = {a1: parse_num(cell_text(c)) for a1, c in grid.items() if a1 not in formulas}
    before = Sheet(values, formulas).all()
    sets = dict(s.split("=", 1) for s in a.set)
    for a1, v in sets.items():
        if a1 in formulas: sys.exit(f"{a1} is a formula cell ({formulas[a1]}); change its inputs instead")
        values[a1] = parse_num(v)
    after = Sheet(values, formulas).all()
    updates = []
    for a1 in sorted(after, key=lambda k: (int(REF.fullmatch(k).group(4)), col2n(REF.fullmatch(k).group(2)))):
        if a1 not in grid or (before.get(a1) == after.get(a1) and a1 not in sets): continue
        cell = grid[a1]
        old = cell_text(cell)
        new = fmt(after[a1], infer_fmt(old if old.strip() else str(sets.get(a1, "0")))) \
            if isinstance(after[a1], (int, float)) else str(after[a1])
        if new == old: continue
        paras = json.loads(json.dumps(cell["content"]["paragraphs"]))
        segs = [s for p in paras for s in p.get("segments", [])]
        if segs:
            segs[0]["text"] = new
            for s in segs[1:]: s["text"] = ""
            for p in paras: p["segments"] = [s for s in p.get("segments", []) if s.get("text")]
        else:
            paras = [{"kind": "paragraph", "align": "right", "segments": [{"kind": "text", "text": new}]}]
        updates.append({"type": "table_cell", "block_uuid": block_uuid, "cell_uuid": cell["uuid"],
                        "content": {"paragraphs": paras}})
        print(f"  {a1}: {old or '∅'} -> {new}" + ("   (input)" if a1 in sets else f"   {formulas.get(a1, '')}"),
              file=sys.stderr)
    json.dump([{"operation": "update_content", "arguments": {"blocks": updates}}], open(a.out, "w"),
              indent=1, ensure_ascii=False)
    print(f"{len(updates)} cells to update", file=sys.stderr)

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    sp = p.add_subparsers(dest="cmd", required=True)
    b = sp.add_parser("build"); b.add_argument("book"); b.add_argument("--sheet"); b.add_argument("--range")
    b.add_argument("--name", default="Budget"); b.add_argument("--font-size", help="default: the document theme size")
    b.add_argument("--container", default="<container-uuid>"); b.add_argument("--index", type=int, default=0)
    b.add_argument("--page-section", help="add the table on a new page of this section (eval runs)")
    b.add_argument("--page-title")
    b.add_argument("--out", default="ops.json"); b.add_argument("--meta", default="meta.json")
    r = sp.add_parser("recalc"); r.add_argument("--table", required=True); r.add_argument("--meta", required=True)
    r.add_argument("--name"); r.add_argument("--set", action="append", default=[]); r.add_argument("--out", default="update.json")
    a = p.parse_args()
    build(a) if a.cmd == "build" else recalc(a)
