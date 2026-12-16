# ADR-0005: Retirar la dependencia de la plataforma donde se generó el proyecto

- **Estado:** Propuesta (no se ejecuta en ATT-1; ver motivo)
- **Fecha:** 2026-12-16

## Contexto
El proyecto fue generado en una plataforma de generación de código (Atoms/MGX). Quedan dos acoplamientos que no son del dominio:

1. **Cliente del frontend.** `frontend/src/lib/api.ts` usa `@metagptx/web-sdk` (`client.entities`, `client.apiCall`, `client.auth`) y `vite.config.ts` usa su plugin `atoms()`.
2. **Inicio de sesión.** `backend/routers/auth.py` hace OIDC contra un proveedor externo (`OIDC_ISSUER_URL`) y lee cabeceras propias de la plataforma (`mgx-external-domain`). Banderas de arranque con prefijo `MGX_IGNORE_*`.

Además, los endpoints de dominio no exigen autenticación y el "actor" lo elige la interfaz.

## Decisión propuesta
Sustituir el SDK por un cliente HTTP propio y delgado, y rediseñar la autenticación y la autorización por rol con una spec propia (clase Alto). Hasta entonces el código se mantiene como está.

## Por qué no se hizo en ATT-1
Reemplazar el SDK y la autenticación cambia el comportamiento en tiempo de ejecución y no existen pruebas que lo respalden. Además, en la máquina de ATT-1 no se pudo ejecutar el backend. Se hará con TDD en una tarea propia (backlog B-01 y B-05).
