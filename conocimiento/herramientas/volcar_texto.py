import sys, openpyxl, warnings
warnings.filterwarnings('ignore')
wb = openpyxl.load_workbook(sys.argv[1])
ws = wb['FICHA']
a, b = int(sys.argv[2]), int(sys.argv[3])
for r in range(a, b+1):
    parts = []
    for c in ws[r]:
        v = c.value
        if v is None: continue
        s = str(v).replace('\n',' ')
        if len(s) > 70: s = s[:70]+'…'
        lock = '' if c.protection.locked else '*'
        parts.append(f"{c.coordinate}{lock}={s}")
    if parts: print(r, ' | '.join(parts))
