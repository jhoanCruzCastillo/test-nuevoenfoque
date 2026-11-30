import sys, openpyxl
from openpyxl.utils import get_column_letter
wb = openpyxl.load_workbook(sys.argv[1], data_only=False)
print("hojas:", wb.sheetnames)
ws = wb['FICHA']
print("dim", ws.dimensions, "protegida", ws.protection.sheet)
print("validaciones:", len(ws.data_validations.dataValidation))
for dv in ws.data_validations.dataValidation[:80]:
    print("  DV", dv.type, repr(dv.formula1)[:80], str(dv.sqref)[:120])
unl = []
for row in ws.iter_rows():
    for c in row:
        if c.protection and c.protection.locked is False:
            unl.append(c.coordinate)
print("celdas desbloqueadas:", len(unl), unl[:60])
print("merged:", len(ws.merged_cells.ranges))
print("defined names:", [ (n, wb.defined_names[n].attr_text) for n in list(wb.defined_names)[:40]])
