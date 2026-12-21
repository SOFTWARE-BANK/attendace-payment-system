# Cómo contribuir

Todo el flujo de trabajo está en [docs/FLUJO_DE_DESARROLLO.md](docs/FLUJO_DE_DESARROLLO.md). Léelo antes de tu primer cambio.

Resumen de una línea: tarea `ATT-n` → spec → pruebas primero (TDD) → rama `tipo/ATT-n-resumen` → commits convencionales → PR con la plantilla → CI en verde → revisión según la clase (Menor, Bajo, Alto) → squash merge.

Configuración inicial:

```bash
pip install pre-commit
pre-commit install --install-hooks
pre-commit install --hook-type commit-msg
git config commit.template .gitmessage
```

Entorno local: ver [README.md](README.md#arranque-local).

## Base de datos para las pruebas

`pytest` completo necesita PostgreSQL 16 local (`docker compose up -d db`) y `TEST_DATABASE_URL` en `backend/.env` (copiarlo de `backend/.env.example`). Las pruebas crean y borran bases `timeledger_test_*`; nunca tocan la de desarrollo. Sin servidor, las pruebas puras pasan y las de integración fallan con un mensaje que lo explica.
