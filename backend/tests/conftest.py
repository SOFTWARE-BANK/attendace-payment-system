"""Configuración común de pruebas.

Cada sesión de pruebas usa una base SQLite temporal y nunca la base de desarrollo.
Las variables se fijan antes de importar la aplicación.
"""

import os
import sys
import tempfile
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

_TMP_DIR = tempfile.mkdtemp(prefix="timeledger-tests-")
os.environ["DATABASE_URL"] = f"sqlite:///{_TMP_DIR}/test.db"
os.environ["ENVIRONMENT"] = "test"
os.environ.setdefault("JWT_SECRET_KEY", "clave-solo-para-pruebas")
os.environ["MGX_IGNORE_INIT_DATA"] = "1"  # sin datos de ejemplo: cada prueba crea los suyos
os.environ["MGX_IGNORE_INIT_ADMIN"] = "1"
