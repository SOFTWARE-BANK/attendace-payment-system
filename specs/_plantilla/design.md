# Diseño de ATT-XXX (solo clase Alto)

## Cambios al contrato del API
| Método y ruta | Petición | Respuesta | Errores |
|---|---|---|---|
| `POST /api/v1/...` | `{...}` | `{...}` | 400, 403, 409 |

¿Rompe el contrato? Sí / No. Si sí: cómo se migra a quien lo consume.

## Modelos de Odoo
- Modelos nuevos o cambiados, campos, permisos (`ir.model.access`), migración necesaria.

## Flujo de datos
<Diagrama o pasos: POP/PDA → API → Odoo → base de datos.>

## Idempotencia y errores
- Qué `id_evento` se usa y qué pasa si llega dos veces.
- Qué pasa si Odoo no responde.

## Pantallas (POP/PDA)
<Descripción o boceto.>

## Plan de pruebas
- Unitarias:
- Integración:
- Contrato:
- Staging y equipo real:

## Plan de reversa
<Cómo se deshace el cambio si falla en producción.>

## Riesgos
- <Riesgo y mitigación.>
