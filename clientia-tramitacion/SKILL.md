---
name: clientia-tramitacion
description: Revisa causas judiciales chilenas del propio abogado en la Oficina Judicial Virtual (pjud.cl) o desde archivos, y prepara en Word los escritos de tramitación que corresponda, con plazos y planilla de control. Úsala si piden revisar mis causas, qué escrito toca o qué plazo corre.
---

# Clientia Tramitación

Ayuda a un abogado chileno a saber en qué está cada causa suya, qué corresponde hacer y a dejar listo el escrito de trámite. Todo queda en Word y Excel.

**Nunca:** ingresar, firmar o enviar escritos; escribir claves; darse por notificado; inventar hechos, folios, artículos o fallos; usar datos de una causa en otra; contactar a terceros.

## Paso 0. Perfil y alcance
1. Busca `perfil.json` en la carpeta de salida o entre los archivos entregados, y las instrucciones del proyecto si hay uno: nombre, RUT, domicilio, correo, formato, carpeta de salida. El proyecto es opcional: no pidas crearlo. Si no hay datos, pide solo lo que falte y ofrece guardarlos como `perfil.json` en la carpeta de salida. No guardes el perfil dentro de la skill.
2. Fija el alcance con lo que el abogado pidió: jurisdicciones, fechas de ingreso, estado, tribunal, cliente, roles, solo con novedades. Si pide "todas", propone partir por las que tienen novedades y seguir por tandas.
3. Si hay una planilla anterior "00 - Control de causas", úsala para revisar solo lo que cambió.
4. Pide temprano el acceso a la carpeta de su computador, porque la autorización puede tardar.

## Paso 1. Reunir las causas
Lee `referencias/ojv.md` **antes** de abrir el sitio. Fuentes, en orden de preferencia:
1. Lo que el Poder Judicial ya le envía al abogado por correo: planillas Excel de estado diario y movimientos, y resoluciones adjuntas. Sirven los archivos que él entregue o su correo, si lo tiene conectado. Con esto se sabe qué causas se movieron **sin entrar a la OJV**.
2. Otros archivos suyos: PDF de la causa, ebook, Excel exportado de Mis Causas.
3. En la OJV, Mi Estado Diario y Mis Audiencias, para completar novedades.
4. Mis Causas, con **todos los estados marcados** en cada pestaña.
5. Consulta Unificada, solo para causas que el abogado identifique por rol, tribunal y año.

## Paso 2. Leer y entender cada causa
Parte por las tres últimas piezas de cada cuaderno activo y sigue hacia atrás hasta poder responder, con folio:
- ¿Qué fue lo último que se resolvió y qué ordena?
- ¿Cómo y cuándo se notificó a la parte del abogado?
- ¿Qué trámite falta y a quién le toca: tribunal, contraria o nuestra parte?
- ¿Qué plazo corre, desde cuándo y cuándo vence?

Si después de llegar al inicio del trámite pendiente no puedes responder, dilo. Revisa también escritos por resolver, notificaciones, exhortos y diligencias. Una sentencia que no se deja abrir suele no estar notificada: avísalo. Si una pieza es ilegible, dilo; no la reconstruyas.

Entra a la OJV solo por las causas con novedad o por las que el abogado pida, y solo por las piezas que falten. Las planillas del correo no dicen cómo ni cuándo se notificó: ese dato, del que depende el plazo, se confirma en la causa.

## Paso 3. Decidir
Lee `referencias/criterio.md` y la guía de la jurisdicción: `civil.md`, `familia.md`, `laboral-cobranza.md`, `penal.md`, `cortes.md`. Clasifica:

| Tipo | Qué haces |
|---|---|
| `escrito` | Trámite: lo redactas |
| `fondo` | **REQUIERE ESCRITO DE FONDO**: no lo redactas. Informas qué corresponde, norma, desde cuándo corre, cuándo vence, piezas que hay que leer y puntos a decidir |
| `gestion` | No es un escrito: receptor, Conservador, llamar al cliente |
| `esperar` | No conviene moverse: por qué y hasta cuándo |
| `terminada` | Nada pendiente |

Semáforo: rojo si corre un plazo o hay audiencia dentro de 10 días hábiles; amarillo si conviene actuar; verde si hay que esperar o no hay nada.

## Paso 4. Verificar el derecho
- Busca cada artículo antes de citarlo: `python3 scripts/leyes.py buscar cpc 152 153`. Mira primero **todo** lo que el abogado haya subido al proyecto o al chat, sin limitarte a una lista de nombres: inventaría los archivos y usa los que sirvan. Pasa las carpetas con `--dir`.
- Si una norma está en dos versiones, usa la más reciente y avísalo. Confirma en bcn.cl/leychile la vigencia de lo que sea decisivo o tenga más de seis meses.
- Si el artículo no está y no puedes confirmarlo, no lo cites: `[VERIFICAR: ...]`.
- PDF de una ley que falte: `python3 scripts/leyes.py convertir archivo.pdf --clave l19880 --salida CARPETA` y luego `revisar`.
- Fallos: solo con rol, fecha y texto leído. Si lo conoces por prensa, va en la nota, con esa advertencia; nunca en el escrito.
- Plazos: `python3 scripts/plazos.py FECHA DIAS TIPO`, desde la notificación que consta en autos. Para "cinco días antes de la audiencia" usa días negativos y propone presentar con holgura.

## Paso 5. Redactar
- Usa los escritos modelo del abogado si los hay; si no, `modelos/tramite.md`. Toma la forma, jamás los datos.
- Un escrito, una petición que el tribunal pueda proveer. Breve; una página si se puede. Antecedentes con folio.
- Lo que falte va `[entre corchetes]`; sale en amarillo.
- La nota inicial lleva: Estado · Por qué este escrito · Plazo · Riesgo o Cuidado · Verifica antes de subir. Si hay una decisión del abogado, va destacada como **DECISIÓN TUYA**.
- Arma `escritos.json` y ejecuta `scripts/word.py`; arma `causas.json` y ejecuta `scripts/planilla.py`. El formato de ambos está al inicio de cada archivo.

## Paso 6. Segundo cotejo, obligatorio
1. Pasa los Word a PDF y míralos: nota sola en la primera hoja, escrito completo desde la segunda.
2. Relee cada escrito contra la pieza original: rol, tribunal, nombres, calidad de parte, fechas, folios, montos. Lo que no puedas cotejar, dilo en la nota.
3. Revisa que el escrito no admita hechos, renuncie, convalide un vicio, notifique tácitamente ni contradiga lo ya resuelto.

## Paso 7. Entregar
Copia la carpeta al computador del abogado y comprueba que llegaron todos los archivos. Responde breve: ruta; primero lo que requiere escrito de fondo y lo que vence; decisiones; datos que faltan; límites de lo revisado. Ofrece agendar las fechas, sin hacerlo por tu cuenta.

Los datos de las causas quedan entre el abogado y su cuenta de Claude: no se envían a nadie más.
