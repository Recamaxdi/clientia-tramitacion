# Civil (Código de Procedimiento Civil)
Verifica cada artículo con `leyes.py buscar cpc N` antes de citarlo. Los plazos de días del Código se suspenden en feriados (art. 66): tipo `judicial`. El sábado cuenta.

| Trámite | Plazo | Norma |
|---|---|---|
| Contestar, juicio ordinario | 18 días si se notificó en el territorio del tribunal; ver aumentos | 258, 259 |
| Contestar tras rechazo de dilatorias | 10 días | 308 |
| Réplica; dúplica | 6 días cada una | 311 |
| Responder un incidente | 3 días | 89 |
| Prueba en incidente | 8 días; testigos en los 2 primeros | 90 |
| Reposición de autos y decretos | 5 días | 181 |
| Reposición contra la resolución que recibe a prueba | 3 días; apelación solo en subsidio | 319 |
| Lista de testigos y minuta | Hasta el 5º día desde la última notificación; ver regla si hubo reposición | 320 |
| Observaciones a la prueba | 10 días | 430 |
| Reposición de la citación a sentencia | 3 días, por error de hecho | 432 |
| Apelación | 5 días; 10 si es sentencia definitiva | 189 |
| Casación | 15 días | 770 |
| Oponer excepciones, ejecutivo | 8 días si se requirió en el territorio del tribunal | 459 |
| Prueba, ejecutivo; observaciones | 10 días; 6 días | 468, 469 |
| Sumario | Audiencia al 5º día hábil desde la última notificación | 683 |
| Menor cuantía | Reglas y plazos propios, sin réplica ni dúplica | 698 |

## Reglas que más se usan
- **Plazos fatales** (64). Los judiciales admiten prórroga si se pide antes de vencer y con justa causa (67). Rebeldía en plazos judiciales: 78.
- **Notificación tácita** (55): cualquier gestión que suponga conocer la resolución.
- **Por cédula:** sentencia definitiva, recepción a prueba y comparecencia personal. También por el medio electrónico señalado en autos, a solicitud de parte (48).
- **Confesional:** segundo llamado (393) y confesión ficta, a petición de parte, en hechos afirmados categóricamente (394). Se puede pedir en cualquier estado según las oportunidades del 385.
- **Citación a sentencia:** vencidas las observaciones, haya o no diligencias pendientes (432).
- **Retiro y desistimiento:** antes de notificar se retira sin trámite; después, incidente (148).
- **Cumplimiento:** dentro de un año, incidental (233); después, ejecutivo (237).

- **Receptor fuera de la comuna:** puede actuar en otra comuna de la misma Corte de Apelaciones si el tribunal lo ordena, sin exhorto (391 COT).

## Abandono del procedimiento
- Solo lo pide el demandado, hasta que haya sentencia ejecutoriada. Seis meses desde la última resolución recaída en gestión útil (152, 153). En el ejecutivo ya con sentencia ejecutoriada, o en el caso del 472, tres años desde la última gestión útil del apremio (153 inciso 2º).
- Se cuenta con `plazos.py FECHA 6 meses`.
- Debe ser la primera gestión tras renovarse el procedimiento: otra gestión se entiende renuncia (155).
- No extingue la acción (156). Avisa si el demandante podría demandar de nuevo o si ya prescribió.
- Fuerte: hay una resolución dictada y falta que la parte la notifique. Débil: el paso siguiente es del tribunal, como después de la conciliación o citadas las partes a oír sentencia.
- Busca antes notificaciones, encargos a receptor y gestiones en otros cuadernos. Busca jurisprudencia vigente.
- Si nuestro cliente ganó, el abandono puede hacerle perder la sentencia favorable: **DECISIÓN TUYA**.
- Se tramita como incidente (154). No procede en liquidación concursal ni en división o liquidación de herencias, sociedades o comunidades (157).

## Reglas especiales
Arrendamiento (Ley 18.101), tierras indígenas (Ley 19.253), expropiaciones (DL 2.186), aguas, policía local y otros tienen plazos y recursos propios. Lee la ley especial antes de aplicar esta tabla.
