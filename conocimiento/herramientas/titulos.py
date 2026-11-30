import sys, re, openpyxl, warnings
warnings.filterwarnings('ignore')
wb = openpyxl.load_workbook(sys.argv[1])
ws = wb['FICHA']
pat = re.compile(r'^\s*[A-Z]?(\d+(?:\.\d+)*)\.?\s+\S')
for row in ws.iter_rows(min_col=2, max_col=16):
    for c in row:
        v = c.value
        if isinstance(v, str) and pat.match(v) and not v.startswith('='):
            print(c.coordinate, v.strip().replace('\n',' ')[:90])
print('hidden cols', [k for k,d in ws.column_dimensions.items() if d.hidden][:40])
print('max visible?', ws.max_row)
