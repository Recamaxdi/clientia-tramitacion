#!/usr/bin/env python3
"""Cuenta plazos judiciales chilenos. Es una ayuda: la fecha la confirma el abogado.

  python3 plazos.py 2026-12-09 6 judicial        días hábiles: no cuenta domingos ni feriados; el sábado SÍ cuenta
  python3 plazos.py 2026-12-09 5 administrativo  no cuenta sábados, domingos ni feriados
  python3 plazos.py 2026-12-09 10 corrido        cuenta todos los días
  python3 plazos.py 2026-12-09 10 penal          corridos; si vence en feriado o domingo, pasa al siguiente hábil
  python3 plazos.py 2026-06-25 6 meses           meses de fecha a fecha (abandono y similares)
  python3 plazos.py 2027-01-20 -5 judicial       hacia atrás: "con cinco días de antelación" a una audiencia
  python3 plazos.py --feriados 2027

El día de la notificación no se cuenta. Antes de usar un tipo, confirmar en la ley del
procedimiento qué días se cuentan. No incluye feriados regionales ni los creados por
leyes especiales: agrégalos con --extra AAAA-MM-DD.
"""
import argparse, calendar, datetime as dt
D = dt.date
INDIGENA = {2024: 20, 2025: 20, 2026: 21, 2027: 21, 2028: 20, 2029: 20, 2030: 21, 2031: 21}  # solsticio de invierno, hora de Chile
DIAS = ['lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado', 'domingo']


def pascua(a):
    b, c = divmod(a, 100); n = a % 19; d = b // 4; e = b % 4; f = (b + 8) // 25; g = (b - f + 1) // 3
    h = (19 * n + b - d - g + 15) % 30; i, k = divmod(c, 4); l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (n + 11 * h + 22 * l) // 451; x = h + l - 7 * m + 114
    return D(a, x // 31, x % 31 + 1)


def movible(f):  # traslado a lunes: 29 de junio y 12 de octubre
    w = f.weekday()
    if w in (1, 2, 3): return f - dt.timedelta(w)
    if w == 4: return f + dt.timedelta(3)
    return f


def feriados(a):
    if a not in INDIGENA: raise SystemExit(f'Sin feriados verificados para {a}. Actualiza plazos.py.')
    p = pascua(a); F = {}
    def s(f, n): F[f] = n
    s(D(a, 1, 1), 'Año Nuevo')
    if D(a, 1, 1).weekday() == 6: s(D(a, 1, 2), 'Feriado adicional de Año Nuevo')
    s(p - dt.timedelta(2), 'Viernes Santo'); s(p - dt.timedelta(1), 'Sábado Santo')
    s(D(a, 5, 1), 'Día del Trabajo'); s(D(a, 5, 21), 'Glorias Navales')
    s(D(a, 6, INDIGENA[a]), 'Pueblos Indígenas'); s(movible(D(a, 6, 29)), 'San Pedro y San Pablo')
    s(D(a, 7, 16), 'Virgen del Carmen'); s(D(a, 8, 15), 'Asunción de la Virgen')
    s(D(a, 9, 18), 'Independencia Nacional'); s(D(a, 9, 19), 'Glorias del Ejército')
    w = D(a, 9, 18).weekday()
    if w == 1: s(D(a, 9, 17), 'Feriado adicional de Fiestas Patrias')
    if w == 5: s(D(a, 9, 17), 'Feriado adicional de Fiestas Patrias')
    if w == 2: s(D(a, 9, 20), 'Feriado adicional de Fiestas Patrias')
    s(movible(D(a, 10, 12)), 'Encuentro de Dos Mundos')
    e = D(a, 10, 31)
    if e.weekday() == 1: e = D(a, 10, 27)
    elif e.weekday() == 2: e = D(a, 11, 2)
    s(e, 'Iglesias Evangélicas'); s(D(a, 11, 1), 'Todos los Santos')
    s(D(a, 12, 8), 'Inmaculada Concepción'); s(D(a, 12, 25), 'Navidad')
    return dict(sorted(F.items()))


def es_feriado(d, extra=()): return d in feriados(d.year) or d in extra


def calcular(desde, n, tipo, extra=()):
    """Devuelve (vencimiento, [(fecha saltada, motivo)])."""
    d, salt = desde, []
    if tipo == 'meses':
        a = desde.year + (desde.month - 1 + n) // 12; m = (desde.month - 1 + n) % 12 + 1
        return D(a, m, min(desde.day, calendar.monthrange(a, m)[1])), []
    if tipo in ('corrido', 'penal'):
        d = desde + dt.timedelta(n)
        while tipo == 'penal' and (d.weekday() == 6 or es_feriado(d, extra)):
            salt.append((d, 'vence en domingo o feriado')); d += dt.timedelta(1)
        return d, salt
    c, paso = 0, 1 if n > 0 else -1
    while c < abs(n):
        d += dt.timedelta(paso)
        if d.weekday() == 6: salt.append((d, 'domingo'))
        elif es_feriado(d, extra): salt.append((d, feriados(d.year).get(d, 'feriado agregado')))
        elif tipo == 'administrativo' and d.weekday() == 5: salt.append((d, 'sábado'))
        else: c += 1
    return d, salt


def main():
    a = argparse.ArgumentParser(); a.add_argument('desde', nargs='?'); a.add_argument('n', nargs='?', type=int)
    a.add_argument('tipo', nargs='?', choices=['judicial', 'administrativo', 'corrido', 'penal', 'meses'])
    a.add_argument('--feriados', type=int); a.add_argument('--extra', action='append', default=[])
    z = a.parse_args(); ex = {D.fromisoformat(x) for x in z.extra}
    if z.feriados:
        for f, n in feriados(z.feriados).items(): print(f, DIAS[f.weekday()], n)
        return
    if not (z.desde and z.n and z.tipo): a.error('indica fecha, cantidad y tipo')
    d0 = D.fromisoformat(z.desde); v, s = calcular(d0, z.n, z.tipo, ex)
    print(f'Notificación o inicio: {d0} ({DIAS[d0.weekday()]})\nPlazo: {z.n} · {z.tipo}\n{"VENCE" if z.n > 0 else "ÚLTIMO DÍA (presentar antes, por seguridad)"}: {v} ({DIAS[v.weekday()]})')
    if s: print('No contó: ' + '; '.join(f'{x} {m}' for x, m in s))
    print('Confirmar con la notificación que consta en autos y con la ley del procedimiento.')


if __name__ == '__main__': main()
