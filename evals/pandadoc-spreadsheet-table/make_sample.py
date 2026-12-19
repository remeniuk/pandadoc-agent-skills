"""Synthetic implementation budget workbook: formulas, merged headers, fills, number formats."""
import sys
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

NAVY, LIGHT, GREY, RED = "1F3864", "D9E1F2", "F2F2F2", "C00000"
wb = Workbook()
ws = wb.active
ws.title = "Budget"

def fill(c): return PatternFill("solid", start_color=c, end_color=c)
thin = Side(style="thin", color="8EA9DB")
thick = Side(style="medium", color=NAVY)

# Header: grouped row + column row
ws.append(["Scope", None, "Effort", None, "Pricing", None, None])
ws.merge_cells("A1:B1"); ws.merge_cells("C1:D1"); ws.merge_cells("E1:G1")
ws.append(["Deliverable", "Role", "Hours", "Rate", "Cost", "Discount", "Net"])
for r in (1, 2):
    for c in range(1, 8):
        cell = ws.cell(r, c)
        cell.font = Font(bold=True, color="FFFFFF" if r == 1 else NAVY)
        cell.fill = fill(NAVY if r == 1 else LIGHT)
        cell.alignment = Alignment(horizontal="center" if r == 1 or c >= 3 else "left")

sections = [
    ("1 · Discovery & design", [
        ("Stakeholder workshops", "Lead consultant", 16, 220, 0),
        ("Process mapping", "Business analyst", 24, 160, 0),
        ("Solution design", "Solution architect", 20, 240, 0.10),
    ]),
    ("2 · Build & integrate", [
        ("Template library (12 templates)", "Implementation specialist", 36, 150, 0),
        ("CRM integration", "Integration engineer", 40, 190, 0.05),
        ("Approval workflows", "Implementation specialist", 18, 150, 0),
        ("QA & UAT support", "QA engineer", 22, 130, 0),
    ]),
    ("3 · Launch", [
        ("Admin training", "Lead consultant", 8, 220, 0),
        ("Go-live hypercare (2 weeks)", "Support engineer", 30, 120, 0.15),
    ]),
]
subtotal_rows = []
for title, lines in sections:
    r = ws.max_row + 1
    ws.cell(r, 1, title); ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=7)
    ws.cell(r, 1).font = Font(bold=True, color=NAVY); ws.cell(r, 1).fill = fill(GREY)
    first = r + 1
    for d, role, h, rate, disc in lines:
        r += 1
        ws.append([d, role, h, rate, f"=C{r}*D{r}", disc, f"=E{r}*(1-F{r})"])
        ws.cell(r, 3).number_format = "0"
        ws.cell(r, 4).number_format = '"$"#,##0'
        ws.cell(r, 5).number_format = '"$"#,##0'
        ws.cell(r, 6).number_format = "0%"
        ws.cell(r, 7).number_format = '"$"#,##0'
        if disc:
            ws.cell(r, 6).font = Font(color=RED)
        for c in range(3, 8):
            ws.cell(r, c).alignment = Alignment(horizontal="right")
        for c in range(1, 8):
            ws.cell(r, c).border = Border(bottom=thin)
    last = r
    r += 1
    ws.cell(r, 1, f"Subtotal · {title.split('· ')[1]}")
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=2)
    ws.cell(r, 3, f"=SUM(C{first}:C{last})"); ws.cell(r, 5, f"=SUM(E{first}:E{last})")
    ws.cell(r, 7, f"=SUM(G{first}:G{last})")
    for c in range(1, 8):
        ws.cell(r, c).font = Font(bold=True, italic=True)
        if c >= 3: ws.cell(r, c).alignment = Alignment(horizontal="right")
    ws.cell(r, 3).number_format = "0"
    for c in (5, 7): ws.cell(r, c).number_format = '"$"#,##0'
    subtotal_rows.append(r)

r = ws.max_row + 1
sub = lambda col: "+".join(f"{col}{x}" for x in subtotal_rows)
ws.cell(r, 1, "Total before tax"); ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=2)
ws.cell(r, 3, f"={sub('C')}"); ws.cell(r, 5, f"={sub('E')}"); ws.cell(r, 7, f"={sub('G')}")
ws.cell(r, 6, "=1-G{0}/E{0}".format(r))  # blended discount
ws.cell(r, 3).number_format = "0"; ws.cell(r, 6).number_format = "0.0%"
for c in (5, 7): ws.cell(r, c).number_format = '"$"#,##0'
for c in range(1, 8):
    ws.cell(r, c).font = Font(bold=True); ws.cell(r, c).border = Border(top=thick)
    if c >= 3: ws.cell(r, c).alignment = Alignment(horizontal="right")
tot = r
r += 1
ws.cell(r, 1, "Sales tax"); ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=5)
ws.cell(r, 6, 0.085); ws.cell(r, 6).number_format = "0.0%"
ws.cell(r, 7, f"=ROUND(G{tot}*F{r},0)"); ws.cell(r, 7).number_format = '"$"#,##0'
for c in (6, 7): ws.cell(r, c).alignment = Alignment(horizontal="right")
tax = r
r += 1
ws.cell(r, 1, "Total due"); ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=6)
ws.cell(r, 7, f"=G{tot}+G{tax}"); ws.cell(r, 7).number_format = '"$"#,##0'
for c in range(1, 8):
    ws.cell(r, c).font = Font(bold=True, color="FFFFFF"); ws.cell(r, c).fill = fill(NAVY)
ws.cell(r, 7).alignment = Alignment(horizontal="right")

for col, w in zip("ABCDEFG", (34, 26, 9, 10, 12, 11, 12)):
    ws.column_dimensions[col].width = w
wb.save(sys.argv[1] if len(sys.argv) > 1 else "budget.xlsx")
