"""Texto de .docx sin dependencias: párrafos y filas de tabla ('celda | celda')."""
import re, sys, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
def ptext(p):
    return ''.join(t.text or '' for t in p.iter(W + 't')).strip()
for arch in sys.argv[1:]:
    root = ET.fromstring(zipfile.ZipFile(arch).read('word/document.xml'))
    body = root.find(W + 'body')
    out = []
    for el in body:
        if el.tag == W + 'p':
            t = ptext(el)
            if t: out.append(t)
        elif el.tag == W + 'tbl':
            for tr in el.iter(W + 'tr'):
                celdas = []
                for tc in tr.findall(W + 'tc'):
                    s = ' '.join(ptext(p) for p in tc.iter(W + 'p') if ptext(p))
                    if s and (not celdas or celdas[-1] != s): celdas.append(s)
                if celdas: out.append(' | '.join(celdas))
    dest = Path('texto') / (Path(arch).stem + '.txt')
    dest.write_text('\n'.join(out), encoding='utf-8')
    print(dest, len('\n'.join(out)))
