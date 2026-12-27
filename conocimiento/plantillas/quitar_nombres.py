"""Quita de una ficha en blanco los nombres de las personas que editaron el formato oficial: autores de los
comentarios (y el nombre que Excel escribe al inicio de cada uno), personas de los comentarios encadenados,
propiedades del archivo, carpeta donde se guardó y correo oculto de la exportación a web. Pone la entidad. Las demás partes del libro se copian sin tocarlas.

    python -I quitar_nombres.py <base.xlsx|xlsm> <ENTIDAD>
"""
import os
import re
import sys
import zipfile


def limpiar_partes(files, entidad):
    """`files`: {parte: bytes}. Devuelve las partes que cambiaron."""
    cambios = {}
    for n, data in files.items():
        if re.fullmatch(r'xl/comments\d*\.xml', n):
            s = data.decode('utf-8')
            # «tc={…}» no es una persona: enlaza con el comentario encadenado.
            nuevo = re.sub(r'<author>(?!tc=)[^<]+', '<author>' + entidad, s)
            # Excel escribe «NOMBRE:» como primer tramo del comentario. Solo se cambia si es un autor: otros
            # empiezan igual con un encabezado («Ejemplo:», «Tasa de cambio:»).
            autores = [set(a.upper().split()) for a in re.findall(r'<author>([^<]+)', s)]

            def inicio(m):
                es_autor = any(len(a & set(m.group(2).upper().split())) >= 2 for a in autores)
                return m.group(1) + entidad + ':' if es_autor else m.group(0)
            nuevo = re.sub(r'(<text><r>(?:<rPr>(?:(?!</rPr>).)*</rPr>)?<t[^>]*>)([^<:]+):', inicio, nuevo, flags=re.S)
        elif re.fullmatch(r'xl/persons/person\d*\.xml', n):
            s = data.decode('utf-8')
            nuevo = re.sub(r'displayName="[^"]*"', f'displayName="{entidad}"', s)
            nuevo = re.sub(r'userId="[^"]*"', f'userId="{entidad}"', nuevo)
            nuevo = re.sub(r'providerId="[^"]*"', 'providerId="None"', nuevo)
        elif n == 'docProps/core.xml':
            s = data.decode('utf-8')
            nuevo = re.sub(r'(<dc:creator>|<cp:lastModifiedBy>)[^<]*', r'\g<1>' + entidad, s)
            nuevo = re.sub(r'(<cp:keywords>)[^<]*', r'\1', nuevo)
        elif n == 'xl/workbook.xml':
            s = data.decode('utf-8')
            # La carpeta donde se guardó por última vez suele llevar el usuario de Windows.
            nuevo = re.sub(r'<mc:AlternateContent\b[^>]*><mc:Choice\b[^>]*><x15ac:absPath\b[^>]*/></mc:Choice></mc:AlternateContent>', '', s)
            # Nombres ocultos que dejó «Guardar como página web»: uno es el correo de quien lo hizo.
            nuevo = re.sub(r'(<definedName name="HTML\d*_\d+" hidden="1">)"[^"<]*@[^"<]*"', r'\1""', nuevo)
        else:
            continue
        if nuevo != s:
            cambios[n] = nuevo.encode('utf-8')
    return cambios


def main(ruta, entidad):
    with zipfile.ZipFile(ruta) as z:
        partes = [(i, z.read(i)) for i in z.infolist()]
    cambios = limpiar_partes({i.filename: d for i, d in partes}, entidad)
    if not cambios:
        return print(f'{ruta}: sin nombres')
    tmp = ruta + '.tmp'
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as out:
        for i, d in partes:
            zi = zipfile.ZipInfo(i.filename, date_time=i.date_time)
            zi.compress_type = i.compress_type
            zi.external_attr = i.external_attr
            out.writestr(zi, cambios.get(i.filename, d))
    os.replace(tmp, ruta)
    print(f'{ruta}: {len(cambios)} partes cambiadas: {", ".join(cambios)}')


if __name__ == '__main__':
    main(*sys.argv[1:3])
