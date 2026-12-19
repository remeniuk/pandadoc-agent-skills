#!/usr/bin/env python3
"""Offline checks of the spreadsheet-table scripts (no PandaDoc calls). Needs openpyxl.
Run: python3 test_build.py"""
import json
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
SCRIPTS = HERE.parents[1] / "skills" / "pandadoc-spreadsheet-table" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import sheet_table as st  # noqa: E402

ok = fail = 0


def t(name, cond):
    global ok, fail
    print(("PASS " if cond else "FAIL ") + name)
    ok, fail = ok + bool(cond), fail + (not cond)


def run(*args):
    return subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True)


def text(cell):
    return "".join(s.get("text", "") for p in cell["content"]["paragraphs"] for s in p.get("segments", []))


# number parsing: only whole-cell numbers
t("money", st.parse_num("$1,200.50") == 1200.5)
t("accounting negative", st.parse_num("(480)") == -480)
t("percent", abs(st.parse_num("8.5%") - 0.085) < 1e-12)
for s in ("Under 50", "0,70", "0172", "Fri, Nov 20", "ABC123", "Item 10"):
    t(f"'{s}' stays text", st.parse_num(s) == s)
t("format keeps brackets", st.fmt(-480, st.infer_fmt("(480)")) == "(480)")
t("format keeps decimals in %", st.fmt(0.8, st.infer_fmt("80.00%")) == "80.00%")

tmp = pathlib.Path(tempfile.mkdtemp())
r = run(HERE / "make_sample.py", tmp / "budget.xlsx")
t("sample workbook", r.returncode == 0)
r = run(SCRIPTS / "sheet_table.py", "build", tmp / "budget.xlsx", "--name", "Budget", "--container", "<column uuid>",
        "--index", "3", "--out", tmp / "ops.json", "--meta", tmp / "meta.json")
t("build runs", r.returncode == 0)
ops = json.load(open(tmp / "ops.json"))
table = ops[0]["arguments"]["blocks"][0]["block"]["table"]
n = len(table["widths"])
t("every row has one cell per column", all(len(row["cells"]) == n or row["kind"] == "section" for row in table["rows"]))
t("widths positive and add to 100", min(table["widths"]) > 0 and abs(sum(table["widths"]) - 100) < 0.05)
meta = json.load(open(tmp / "meta.json"))
t("formulas in metadata", "sheet.budget" in meta and "fx=" in meta["sheet.budget"])
t("metadata keys and values <= 100 chars", all(len(k) <= 100 and len(v) <= 100 for k, v in meta.items()))
name, origin, width, runs = st.read_meta(meta)
t("33 formulas round-trip", len(st.expand(runs)) == 33)
t("total shown", any(text(c) == "$37,628" for row in table["rows"] for c in row["cells"]))

# recalc: give cells uuids as a get_blocks read would, change one input
i = 0
for row in table["rows"]:
    for c in row["cells"]:
        c["uuid"] = f"cell-{i}"; i += 1
blocks = {"blocks": [{"uuid": "table-1", "type": "table", "content": table}]}
json.dump(blocks, open(tmp / "table.json", "w"))
r = run(SCRIPTS / "sheet_table.py", "recalc", "--table", tmp / "table.json", "--meta", tmp / "meta.json",
        "--set", "C10=56", "--out", tmp / "update.json")
t("recalc runs", r.returncode == 0)
upd = json.load(open(tmp / "update.json"))[0]["arguments"]["blocks"]
new = {u["cell_uuid"]: "".join(s["text"] for p in u["content"]["paragraphs"] for s in p["segments"]) for u in upd}
t("only changed cells sent (12)", len(upd) == 12)
t("new total", "$40,761" in new.values())
r = run(SCRIPTS / "sheet_table.py", "recalc", "--table", tmp / "table.json", "--meta", tmp / "meta.json",
        "--set", "G20=1", "--out", tmp / "u2.json")
t("refuses to overwrite a formula cell", r.returncode != 0)

# spec -> xlsx: formula checked against the shown value
spec = {"name": "Rates", "rows": [["Item", "Qty", "Price", "Total"],
                                  ["A", 2, "$10.00", {"v": "$20.00", "f": "=B2*C2"}],
                                  ["B", 3, "$5.00", {"v": "$16.00", "f": "=B3*C3"}]]}
json.dump(spec, open(tmp / "spec.json", "w"))
r = run(SCRIPTS / "spec2xlsx.py", tmp / "spec.json", tmp / "s.xlsx")
t("spec2xlsx flags the wrong total", r.returncode == 0 and "MISMATCH" in (r.stdout + r.stderr))

print(f"\n{ok} passed, {fail} failed")
sys.exit(1 if fail else 0)
