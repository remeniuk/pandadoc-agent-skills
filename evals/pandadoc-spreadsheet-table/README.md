# Evals: pandadoc-spreadsheet-table

`test_build.py` (needs openpyxl) checks the scripts offline: number parsing (codes, dates, "Under 50",
"0,70" and zero-padded ids stay text; "(480)" and "8.5%" are numbers), the build of a synthetic budget
workbook (`make_sample.py`: 33 formulas, merged groups, fills, number formats), the formulas in
metadata (round trip, keys and values ≤100 characters), a recalc that changes one input and sends only
the 12 changed cells, the refusal to overwrite a formula cell, and the formula check in `spec2xlsx.py`.

Field test (Dec 2026): 59 table screenshots found in ~9,000 production documents were each rebuilt
from the picture by an agent with these scripts and compared with the source (the documents are
customer data and are not in this repository). First run: values exact in 48/59, 252 formulas
reproduced, 0 mismatches; the 19 failures were converter bugs (text read as numbers, column widths,
vertical merges, a forced header row), fixed in this version; the rerun of those 19 got every value right.
