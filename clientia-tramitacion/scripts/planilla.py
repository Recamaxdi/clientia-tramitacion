#!/usr/bin/env python3
"""Planilla de control de la revisión.

  python3 planilla.py causas.json --salida "CARPETA/00 - Control de causas.xlsx" [--anterior "00 - Control de causas.xlsx"]

causas.json: lista de {"jurisdiccion","rol","tribunal","caratula","cliente","rut_cliente","calidad","contraparte","rut_contraparte",
 "procedimiento","ingreso","estado","ultimo_movimiento","ultima_resolucion","semaforo":"rojo|amarillo|verde",
 "que_corresponde","tipo":"escrito|fondo|esperar|gestion|terminada","vence","archivo","motivo","agendar":[["AAAA-MM-DD","qué"]]}
Con --anterior marca qué causas son nuevas o tuvieron movimiento.
"""
import argparse, json, re, datetime as dt
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
COL = {'rojo': 'F8CBAD', 'amarillo': 'FFF2A8', 'verde': 'D5EBD0'}
CAMPOS = [('Semáforo', 'semaforo', 11), ('Novedad', 'novedad', 13), ('Jurisdicción', 'jurisdiccion', 14), ('Rol o RIT', 'rol', 14), ('Tribunal', 'tribunal', 28),
          ('Carátula', 'caratula', 26), ('Cliente', 'cliente', 32), ('RUT cliente', 'rut_cliente', 14), ('Calidad', 'calidad', 15), ('Contraparte', 'contraparte', 32),
          ('RUT contraparte', 'rut_contraparte', 14), ('Procedimiento', 'procedimiento', 20), ('Ingreso', 'ingreso', 12), ('Estado', 'estado', 15),
          ('Último movimiento', 'ultimo_movimiento', 13), ('Última resolución', 'ultima_resolucion', 44), ('Qué corresponde', 'que_corresponde', 44), ('Archivo', 'archivo', 34)]


def dv(n):
    s, m = 0, 2
    for c in reversed(n): s += int(c) * m; m = 2 if m == 7 else m + 1
    return {11: '0', 10: 'K'}.get(11 - s % 11, str(11 - s % 11))


def fecha(x):
    try: return dt.date.fromisoformat(x)
    except Exception: return x or ''


def hoja(w, enc, filas, anchos):
    w.append(enc)
    for f in filas: w.append(f)
    b = Border(bottom=Side(style='thin', color='D0D0D0'))
    for r in w.iter_rows():
        for c in r:
            c.font = Font(name='Arial', size=10, bold=c.row == 1, color='FFFFFF' if c.row == 1 else '000000')
            c.alignment = Alignment(wrap_text=True, vertical='top'); c.border = b
            if isinstance(c.value, dt.date): c.number_format = 'DD-MM-YYYY'
            if c.row == 1: c.fill = PatternFill('solid', fgColor='1F3A5F')
            elif c.value in COL: c.fill = PatternFill('solid', fgColor=COL[c.value])
            elif isinstance(c.value, str) and 'POR CONFIRMAR' in c.value: c.fill = PatternFill('solid', fgColor='FFF2A8')
    for i, a in enumerate(anchos, 1): w.column_dimensions[L(i)].width = a
    w.freeze_panes = 'A2'; w.auto_filter.ref = w.dimensions
    w.page_setup.orientation = 'landscape'; w.page_setup.fitToWidth = 1; w.page_setup.fitToHeight = 0; w.sheet_properties.pageSetUpPr.fitToPage = True


def main():
    a = argparse.ArgumentParser(); a.add_argument('json'); a.add_argument('--salida', required=True); a.add_argument('--anterior'); z = a.parse_args()
    C = json.load(open(z.json, encoding='utf8')); prev = {}
    if z.anterior:
        w = load_workbook(z.anterior, read_only=True)['Causas']; it = w.iter_rows(values_only=True); h = list(next(it))
        for r in it:
            d = dict(zip(h, r)); prev[(d['Rol o RIT'], d['Tribunal'])] = d['Último movimiento']
    vis = set()
    for c in C:
        k = (c['rol'], c['tribunal'])
        if k in vis: print('REPETIDA', k)
        vis.add(k)
        for q in ('rut_cliente', 'rut_contraparte'):
            for n, d in re.findall(r'\b([\d.]{7,11})-([\dKk])\b', c.get(q) or ''):
                if dv(n.replace('.', '')) != d.upper(): print('RUT CON DÍGITO MALO', k, n, d)
        if z.anterior:
            p = prev.get(k, 'x'); p = p.date() if isinstance(p, dt.datetime) else p
            c['novedad'] = 'nueva' if p == 'x' else ('con movimiento' if str(p) != str(fecha(c.get('ultimo_movimiento'))) else 'sin cambios')
    o = {'rojo': 0, 'amarillo': 1, 'verde': 2}; C.sort(key=lambda c: (o.get(c.get('semaforo'), 3), c.get('vence') or '9', c['rol']))
    wb = Workbook(); w = wb.active; w.title = 'Atención'
    at = [c for c in C if c.get('tipo') in ('fondo', 'gestion') or c.get('semaforo') == 'rojo']
    hoja(w, ['Semáforo', 'Tipo', 'Rol o RIT', 'Tribunal', 'Cliente', 'Qué corresponde', 'Vence', 'Por qué', 'Archivo'],
         [[c.get('semaforo'), 'REQUIERE ESCRITO DE FONDO' if c.get('tipo') == 'fondo' else c.get('tipo'), c['rol'], c['tribunal'], c.get('cliente'), c.get('que_corresponde'), fecha(c.get('vence')), c.get('motivo'), c.get('archivo') or ''] for c in at], [11, 18, 14, 28, 32, 48, 13, 60, 34])
    hoja(wb.create_sheet('Causas'), [x[0] for x in CAMPOS], [[fecha(c.get(x[1])) if x[1] in ('ingreso', 'ultimo_movimiento') else c.get(x[1], '') for x in CAMPOS] for c in C], [x[2] for x in CAMPOS])
    sin = [c for c in C if not c.get('archivo') and c.get('tipo') != 'terminada']
    hoja(wb.create_sheet('Sin escrito'), ['Rol o RIT', 'Tribunal', 'Cliente', 'Por qué no se preparó', 'Qué hacer'], [[c['rol'], c['tribunal'], c.get('cliente'), c.get('motivo'), c.get('que_corresponde')] for c in sin], [14, 28, 32, 80, 52])
    ag = sorted([[fecha(f), c['rol'], c['tribunal'], c.get('cliente'), q] for c in C for f, q in c.get('agendar', [])], key=lambda x: str(x[0]))
    hoja(wb.create_sheet('Fechas para agendar'), ['Fecha', 'Rol o RIT', 'Tribunal', 'Cliente', 'Qué'], ag, [13, 14, 28, 32, 60])
    wb.save(z.salida); print(f'{len(C)} causas · {len(at)} de atención · {len(sin)} sin escrito · {len(ag)} fechas · {z.salida}')


if __name__ == '__main__': main()
