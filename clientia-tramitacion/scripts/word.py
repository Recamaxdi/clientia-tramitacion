#!/usr/bin/env python3
"""Genera los escritos en Word.

  python3 word.py escritos.json --perfil perfil.json --salida "CARPETA"

escritos.json: lista de
 {"rol":"C-1-2026","materia":"Solicita nuevo día y hora","tribunal":"1º Juzgado Civil de Temuco","caratula":"PÉREZ/SOTO",
  "nota":[["Estado","..."],["Por qué este escrito","..."],["Plazo","..."],["Verifica","..."]],
  "suma":"SOLICITA NUEVO DÍA Y HORA.","sjl":"1º CIVIL DE TEMUCO","cuerpo":["párrafo 1","**POR TANTO, A US. PIDO:** ..."]}
**texto** va en negrita. [texto] queda en amarillo: es un dato que falta.
Para Cortes usar "encabezado":"ILTMA. CORTE DE APELACIONES DE TEMUCO" en vez de "sjl".
La primera hoja es una nota para el abogado, que él borra antes de pasar a PDF.
"""
import argparse, json, os, re, sys
try:
    from docx import Document
except ImportError:
    sys.exit('Falta python-docx: pip install python-docx --break-system-packages')
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH as A, WD_BREAK
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

F0 = {'fuente': 'Arial', 'tamano': 11, 'papel': 'oficio', 'interlineado': 1.35, 'margen_lateral': 1.3, 'margen_vertical': 1.1}
PAPEL = {'oficio': (8.5, 13), 'carta': (8.5, 11), 'a4': (8.27, 11.69)}
GRIS = 'EDEDED'


def letra(r, f, t, b=None):
    r.font.name = f; r.font.size = Pt(t); r.bold = b
    x = r._element.get_or_add_rPr().get_or_add_rFonts()
    for k in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'): x.set(qn(k), f)


def par(d, F, texto, alin=A.JUSTIFY, tam=None, desp=9, lin=None, negrita=False, nota=False):
    p = d.add_paragraph(); p.alignment = alin
    p.paragraph_format.space_before = Pt(0); p.paragraph_format.space_after = Pt(desp); p.paragraph_format.line_spacing = lin or F['interlineado']
    for i, s in enumerate(re.split(r'\*\*', texto)):
        for t in re.split(r'(\[[^\]]+\])', s):
            if not t: continue
            r = p.add_run(t); letra(r, F['fuente'], tam or F['tamano'], negrita or i % 2 == 1)
            if t[0] == '[' and t[-1] == ']' and not nota:
                h = OxmlElement('w:highlight'); h.set(qn('w:val'), 'yellow'); r._element.get_or_add_rPr().append(h)
    if nota:
        s = OxmlElement('w:shd'); s.set(qn('w:val'), 'clear'); s.set(qn('w:color'), 'auto'); s.set(qn('w:fill'), GRIS)
        p._p.get_or_add_pPr().append(s)
    return p


def limpio(s): return re.sub(r'\s+', ' ', re.sub(r'[^\w \-.]', ' ', s)).strip()[:110]


def uno(e, F, salida, n, marca):
    for k in ('rol', 'materia', 'tribunal', 'nota', 'suma', 'cuerpo'):
        if not e.get(k): sys.exit(f"Falta {k} en el escrito {n} ({e.get('rol')})")
    d = Document(); s = d.sections[0]; w, h = PAPEL[F['papel']]
    s.page_width, s.page_height = Inches(w), Inches(h)
    s.left_margin = s.right_margin = Inches(F['margen_lateral']); s.top_margin = s.bottom_margin = Inches(F['margen_vertical'])
    d.styles['Normal'].font.name = F['fuente']; d.styles['Normal'].font.size = Pt(F['tamano'])
    # nota para borrar
    q = lambda t, tam=10, desp=6, b=False: par(d, F, t, A.LEFT, tam, desp, 1.12, b, True)
    q('NOTA PARA EL ABOGADO: BORRAR ESTA HOJA ANTES DE PASAR A PDF', 10.5, 4, True)
    q(f"{e['rol']} “{e.get('caratula', '')}” · {e['tribunal']}", 10, 8)
    for t, x in e['nota']: q(f'**{t}.** {x}')
    q('Borrador preparado con inteligencia artificial. El abogado revisa, decide, firma y presenta.' + (f' {marca}' if marca else ''), 8, 0)
    p = d.add_paragraph(); p.add_run().add_break(WD_BREAK.PAGE); p.paragraph_format.space_after = Pt(0)
    # escrito: sin marca, sin avisos
    par(d, F, e['suma'], desp=24, negrita=True)
    if e.get('encabezado'): par(d, F, e['encabezado'], A.CENTER, desp=24, negrita=True)
    else:
        par(d, F, 'S.          J.          L.', A.CENTER, desp=6, negrita=True)
        par(d, F, e.get('sjl') or e['tribunal'].upper(), A.CENTER, desp=24, negrita=True)
    for x in e['cuerpo']: par(d, F, x)
    d.core_properties.title = limpio(f"{e['rol']} - {e['materia']}"); d.core_properties.author = ''
    f = f"{n:02d} - {limpio(e['rol'] + ' - ' + e['materia'])}.docx"
    d.save(os.path.join(salida, f)); return f


def main():
    a = argparse.ArgumentParser(); a.add_argument('json'); a.add_argument('--perfil'); a.add_argument('--salida', required=True)
    a.add_argument('--desde', type=int, default=1, help='número del primer archivo'); z = a.parse_args()
    P = json.load(open(z.perfil, encoding='utf8')) if z.perfil else {}
    F = {**F0, **P.get('formato', {})}; os.makedirs(z.salida, exist_ok=True)
    E = json.load(open(z.json, encoding='utf8')); r = []
    for i, e in enumerate(E):
        f = uno(e, F, z.salida, z.desde + i, P.get('marca_nota', 'Clientia Tramitación · clientia.cl')); r.append({'rol': e['rol'], 'tribunal': e['tribunal'], 'archivo': f}); print(f)
    json.dump(r, open(os.path.splitext(z.json)[0] + '_archivos.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)


if __name__ == '__main__': main()
