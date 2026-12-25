#!/usr/bin/env python3
"""Leyes chilenas en texto, separadas por artículo.

  python3 leyes.py listar [--dir CARPETA ...]
  python3 leyes.py buscar cpc 152 153 "18-C"   [--dir CARPETA ...]
  python3 leyes.py texto  cpc "abandono del procedimiento"
  python3 leyes.py convertir ley.pdf --clave l18101 --salida CARPETA [--nombre "Ley 18.101"]
  python3 leyes.py revisar CARPETA_O_ARCHIVO

convertir lee el PDF oficial de Ley Chile (BCN). Separa el texto legal de las notas al
margen por el tipo de letra. No resume ni corrige nada. No sirve para PDF escaneados.
"""
import argparse, os, re, sys, unicodedata, datetime

AQUI = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(os.path.dirname(AQUI), 'leyes')
SUF = r'(?:bis|ter|qu[aá]ter|quinquies|sexies|septies|octies|nonies|decies|undecies|duodecies)'
NUM = r'\d{1,4}(?:\.\d{3})?'
# encabezado de artículo al comienzo de un párrafo
ART = re.compile(
    r'^[“"«]?\s*(?:ART[IÍ]CULO|Art[ií]culo|ART|Art)\s*\.?\s*'
    r'(?P<n>' + NUM + r')\s*(?P<o>[°ºo](?![a-z]))?\s*\.?'
    r'(?:-(?P<g>\d{1,2})(?=\s*[°º]?\s*[\.\-–:]))?'
    r'(?:\s*[-.]?\s*(?P<s>(?i:' + SUF + r'))\b)?'
    r'(?:\s*[- ]?\s*(?P<l>[A-ZÑ])(?=\s*[°º]?\s*[\.\-–:)]))?'
    r'(?P<r>.*)$', re.S)
ORD0 = re.compile(r'^[“"«]?\s*(?:ART[IÍ]CULO|Art[ií]culo)\s+transitorio\s*\.?\s*[-–:]', re.I)
ORD = re.compile(r'^[“"«]?\s*(?:ART[IÍ]CULO|Art[ií]culo|Art\.)\s+(?P<w>[ÚUúu]nico|[A-ZÁÉÍÓÚa-záéíóú]+(?:\s+[a-záéíóú]+)?)\s*'
                 r'(?P<t>transitorio)?\s*\.?\s*[-–:]', re.S)
PALABRAS = {'unico','primero','segundo','tercero','cuarto','quinto','sexto','septimo','octavo','noveno','decimo',
            'undecimo','duodecimo','decimoprimero','decimosegundo','decimotercero','decimocuarto','decimoquinto',
            'decimosexto','decimoseptimo','decimoctavo','decimonoveno','vigesimo','final'}
CUERPO = re.compile(r'^ART[IÍ]CULO\s+(\d+)\s*[°º]?\s*[:.\-]*\s*F[ií]jase el siguiente', re.I)
TIT = re.compile(r'^[“"«]?\s*(?:LIBRO|Libro|T[IÍ]TULO|T[ií]tulo|P[AÁ]RRAFO|P[aá]rrafo|§|DISPOSICIONES TRANSITORIAS|Disposiciones transitorias)\b.{0,160}$', re.S)


def sin(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn').lower()


def parrafos(pdf):
    """Párrafos del texto legal, sin encabezados, pies ni notas al margen. Devuelve (parrafos, cabecera, notas)."""
    try:
        import pdfplumber
    except ImportError:
        sys.exit('Falta pdfplumber: pip install pdfplumber --break-system-packages')
    out, cab, notas, act, prev = [], [], 0, [], None
    with pdfplumber.open(pdf) as d:
        # Algunas leyes traen las notas de modificación en una columna derecha con la misma letra
        # del texto ("LEY 18705 / Art. único / D.O. ..."). Todas parten en la misma posición.
        cols = {}
        for pg in d.pages:
            for w in pg.extract_words(extra_attrs=['fontname', 'size']):
                if w['text'] == 'D.O.' and 'courier' in w['fontname'].lower() and w['x0'] > 380:
                    cols[round(w['x0'])] = cols.get(round(w['x0']), 0) + 1
            pg.close()
        margen = max(cols, key=cols.get) if cols and max(cols.values()) >= 2 else None
        for i, pg in enumerate(d.pages):
            ws = pg.extract_words(extra_attrs=['fontname', 'size'], keep_blank_chars=False, use_text_flow=False)
            cuerpo = [w for w in ws if 'courier' in w['fontname'].lower() and w['size'] > 8.5]
            notas += sum(1 for w in ws if w['size'] <= 7.6)
            if i == 0:
                tl = [l['text'] for l in pg.extract_text_lines()]; cab = tl[:14] + tl[-4:]
            lin = {}
            for w in cuerpo:
                k = next((y for y in lin if abs(y - w['top']) < 3), w['top'])
                lin.setdefault(k, []).append(w)
            if not lin:
                pg.close(); continue
            izq = min(min(w['x0'] for w in v) for v in lin.values())
            for y in sorted(lin):
                v = sorted(lin[y], key=lambda w: w['x0'])
                if margen:
                    for j, w in enumerate(v):
                        if abs(w['x0'] - margen) < 1.6 and (j == 0 or w['x0'] - v[j-1]['x1'] > 7):
                            notas += len(v) - j; v = v[:j]; break
                    if not v: continue
                t = ' '.join(w['text'] for w in v)
                sangria = v[0]['x0'] - izq
                salto = prev is not None and prev[0] == i and y - prev[1] > 17
                if act and (sangria > 12 or salto):
                    out.append(' '.join(act)); act = []
                act.append(t); prev = (i, y)
            pg.close()
    if act: out.append(' '.join(act))
    ps = []
    for p in out:                              # "Art. 106. Derogado. Art. 107. Derogado."
        ps += re.split(r'(?<=[Dd]erogado\.)\s+(?=Art)|(?<=DEROGADO\.)\s+(?=A[Rr][Tt])', p)
    return [re.sub(r'\s+', ' ', p).strip() for p in ps if p.strip()], cab, notas


def clave_art(p):
    m = CUERPO.match(p)
    if m: return ('cuerpo', m.group(1))
    m = ART.match(p)
    if m:
        k = m.group('n').replace('.', '')
        if m.group('g'): k += '-' + m.group('g')
        if m.group('s'): k += ' ' + sin(m.group('s'))
        if m.group('l'): k += '-' + m.group('l')
        if re.match(r'\s*[-–.]?\s*transitorio', m.group('r'), re.I): k += ' transitorio'
        r = m.group('r').lstrip()
        # evita referencias al inicio de línea: "artículo 12 de la ley..."
        if re.match(r'^(?:de|del|y|o|inciso|letra|N[°º]|en|se(?:rá|a)?|precedente|anterior|siguiente|,|;)\b', r) and not m.group('o') \
           and not re.search(r'\d\s*[°º]?\s*\.', p[:len(p)-len(m.group('r'))+1]): return None
        if p[:1].islower(): return None
        return ('art', k)
    if ORD0.match(p): return ('art', 'transitorio')
    m = ORD.match(p)
    if m:
        w = sin(m.group('w')).split()
        if w and w[0] in PALABRAS:
            return ('art', ' '.join(w) + (' transitorio' if m.group('t') and 'transitorio' not in w else ''))
    return None


def convertir(pdf, clave, salida, nombre=None, solo=None):
    ps, cab, notas = parrafos(pdf)
    if len(' '.join(ps)) < 500:
        sys.exit('No encontré texto legal: puede ser un PDF escaneado o no venir de Ley Chile (BCN).')
    c = ' '.join(cab)
    g = lambda r: (re.search(r, c) or [None, ''])[1].strip()
    gen = g(r'documento generado el (\S+)')
    ver = g(r'Versi[oó]n:\s*(.*?)\s*(?:Inicio|Fin|[UÚ]ltima Modif|Materias|Url|Resumen|$)')
    mod = g(r'[UÚ]ltima Modificaci[oó]n:\s*(\S+ (?:Ley|Decreto|DFL|DL)[^U|]*?)\s*(?:Materias|Url|Inicio|Fin|Resumen|$)')
    url = g(r'(https?://bcn\.cl/\S+)')
    L = [f'# {nombre or clave}', f'clave: {clave}', 'fuente: Biblioteca del Congreso Nacional de Chile, Ley Chile',
         f'enlace: {url or "[no informado]"}', f'version: {ver or "[no informada]"}',
         f'ultima_modificacion: {mod or "[no informada]"}', f'documento_generado: {gen or "[no informado]"}',
         f'convertido: {datetime.date.today().isoformat()}',
         'aviso: copia de trabajo no oficial. Confirmar vigencia en www.bcn.cl/leychile antes de citar.', '']
    cu = ''
    for p in ps:
        k = clave_art(p)
        if k and k[0] == 'cuerpo': cu = k[1]; L += ['', f'# CUERPO {cu}: {p[:200]}', '']; continue
        if k:
            ins = p[:1] in '“"«' and any(x.startswith('## Art.') for x in L)   # artículo de otra ley citado entre comillas
            L += ['', f'## Art. {k[1]}' + (' (inserto en otra ley)' if ins else ''), p]
        elif TIT.match(p) and len(p) < 170: L += ['', f'### {p}']
        else: L.append(p)
    os.makedirs(salida, exist_ok=True)
    f = os.path.join(salida, clave + '.md')
    open(f, 'w', encoding='utf8').write('\n'.join(L) + '\n')
    print(f'{f}: {len(ps)} párrafos, {sum(1 for x in L if x.startswith("## Art."))} artículos, {notas} palabras de notas al margen excluidas')
    return f


def leer(f):
    meta, arts, cu, tit, act = {}, [], '', '', None
    for l in open(f, encoding='utf8'):
        l = l.rstrip('\n')
        if l.startswith('# CUERPO '): cu = l[9:]; tit = ''; act = None; continue
        if l.startswith('### '): tit = l[4:]; act = None; continue
        if l.startswith('## Art. '): act = {'n': l[8:], 'cuerpo': cu, 'titulo': tit, 'p': []}; arts.append(act); continue
        if l.startswith('# ') and 'nombre' not in meta: meta['nombre'] = l[2:]; continue
        m = re.match(r'^(clave|fuente|enlace|version|ultima_modificacion|documento_generado|convertido|aviso): (.*)', l)
        if m and not arts: meta[m[1]] = m[2]; continue
        if act is not None and l.strip(): act['p'].append(l)
    return meta, arts


def archivos(dirs):
    v = []
    for d in [*(dirs or []), BASE]:          # primero lo que subió el abogado
        if os.path.isdir(d): v += [os.path.join(d, x) for x in sorted(os.listdir(d)) if x.endswith('.md') and x != 'LEEME.md']
    return v


def norm(n):
    n = sin(n).replace('art.', '').replace('articulo', '').replace('°', '').replace('º', '').strip()
    return re.sub(r'\s+', ' ', re.sub(r'(\d)\.(\d{3})', r'\1\2', n)).replace(' - ', '-')


def elegir(clave, dirs):
    q = sin(clave).replace('.', '').replace(' ', '')
    ex = [f for f in archivos(dirs) if q in (sin(leer(f)[0].get('clave', '')), sin(leer(f)[0].get('clave', '')).lstrip('l'))]
    if ex: return ex                      # la clave exacta manda sobre el nombre
    r = []
    for f in archivos(dirs):
        meta, _ = leer(f)
        c = sin(meta.get('clave', '')); nm = sin(meta.get('nombre', '')).replace('.', '').replace(' ', '')
        if q == c or q == c.lstrip('l') or q in nm: r.append(f)
    return r


def main():
    a = argparse.ArgumentParser(); s = a.add_subparsers(dest='c', required=True)
    for c in ('listar', 'buscar', 'texto'):
        x = s.add_parser(c); x.add_argument('--dir', action='append', default=[])
        if c != 'listar': x.add_argument('ley'); x.add_argument('q', nargs='+')
    x = s.add_parser('convertir'); x.add_argument('pdf'); x.add_argument('--clave', required=True)
    x.add_argument('--salida', required=True); x.add_argument('--nombre')
    x = s.add_parser('revisar'); x.add_argument('ruta')
    z = a.parse_args()
    if z.c == 'convertir': return convertir(z.pdf, z.clave, z.salida, z.nombre)
    if z.c == 'listar':
        for f in archivos(z.dir):
            m, r = leer(f)
            print(f"{m.get('clave','?'):10} {m.get('nombre','?')} | {len(r)} artículos | versión {m.get('version')} | generado {m.get('documento_generado')}")
        return
    if z.c == 'revisar':
        fs = [z.ruta] if z.ruta.endswith('.md') else [os.path.join(z.ruta, x) for x in sorted(os.listdir(z.ruta)) if x.endswith('.md') and x != 'LEEME.md']
        for f in fs:
            m, r = leer(f); por = {}
            for x in r: por.setdefault(x['cuerpo'][:3], []).append(x['n'])
            for cu, ns in por.items():
                ns = [n for n in ns if 'inserto' not in n]; e = [int(n) for n in ns if n.isdigit()]; dup = sorted({n for n in ns if ns.count(n) > 1}, key=lambda q: (len(q), q))
                falta = [i for i in range(1, max(e) + 1) if i not in set(e)] if e else []
                print(f"{m.get('clave')} {('cuerpo ' + cu) if cu else ''}: {len(ns)} artículos, hasta el {max(e) if e else '-'}; faltan {falta[:40]}{'…' if len(falta) > 40 else ''}; repetidos {dup[:25]}")
        return
    fs = elegir(z.ley, z.dir)
    if not fs: sys.exit(f'No tengo "{z.ley}". Usa listar. No cites de memoria.')
    for f in fs:
        m, r = leer(f)
        print(f"== {m.get('nombre')} | versión {m.get('version')} | {m.get('enlace')} | {f}")
        if z.c == 'buscar':
            for q in z.q:
                h = [x for x in r if norm(x['n'].replace(' (inserto en otra ley)', '')) == norm(q)]
                if not h: print(f'-- Art. {q}: NO ESTÁ en este texto. No lo cites sin verificar en BCN.')
                for x in h:
                    print(f"-- Art. {x['n']}" + (f" [{x['cuerpo'][:90]}]" if x['cuerpo'] else '') + (f" ({x['titulo'][:90]})" if x['titulo'] else ''))
                    print('\n'.join(x['p']))
                if len(h) > 1: print('   OJO: hay más de un artículo con ese número (cuerpos distintos, transitorios o leyes insertas). Elige por el contexto.')
        else:
            q = sin(' '.join(z.q)); k = 0
            for x in r:
                t = ' '.join(x['p'])
                if q in sin(t):
                    k += 1
                    if k <= 25:
                        i = sin(t).find(q); print(f"-- Art. {x['n']}" + (f" [{x['cuerpo'][:40]}]" if x['cuerpo'] else '') + ': …' + t[max(0, i-90):i+160] + '…')
            print(f'{k} artículos')


if __name__ == '__main__': main()
