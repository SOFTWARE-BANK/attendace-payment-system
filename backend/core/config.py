import logging
import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url

logger = logging.getLogger(__name__)

# Load environment variables from the backend .env file so that dynamic
# attributes (read via __getattr__ from os.environ) are populated during
# normal uvicorn startup (the bash launcher used to export these manually).
load_dotenv(Path(__file__).resolve().parent.parent / ".env")


def validate_database_url(url: str | None) -> str:
    """Valida ``DATABASE_URL`` y la devuelve con el controlador async ``asyncpg`` (ATT-3, R2).

    Solo se admite PostgreSQL: el registro inalterable depende de permisos y disparadores que
    otros motores no tienen (ADR-0008).
    """
    if url is None or not str(url).strip():
        raise ValueError(
            "Falta DATABASE_URL. Copia backend/.env.example a backend/.env y define la conexión "
            "a PostgreSQL."
        )
    parsed = make_url(str(url).strip())
    backend_name, _, driver = parsed.drivername.partition("+")
    if backend_name not in ("postgresql", "postgres"):
        raise ValueError(
            f"Solo se admite PostgreSQL en DATABASE_URL (se recibió '{backend_name}'). "
            "Ver ADR-0008."
        )
    if driver not in ("", "asyncpg", "psycopg2", "psycopg"):
        raise ValueError(f"Controlador de PostgreSQL no admitido: {parsed.drivername}")
    parsed = parsed.set(drivername="postgresql+asyncpg")
    # Algunos proveedores agregan parámetros que asyncpg no entiende
    if "channel_binding" in parsed.query:
        parsed = parsed.set(query={k: v for k, v in parsed.query.items() if k != "channel_binding"})
    return parsed.render_as_string(hide_password=False)


class Settings(BaseSettings):
    # Application
    app_name: str = "TimeLedger"
    debug: bool = False
    version: str = "1.0.0"

    # Server
    host: str = "0.0.0.0"  # noqa: S104 - HOST en .env; en desarrollo usar 127.0.0.1
    port: int = 8000

    # Base de datos (ATT-3): campo declarado, se valida con validate_database_url
    database_url: str | None = None

    @property
    def backend_url(self) -> str:
        """URL local del backend (host y puerto configurados)."""
        display_host = "127.0.0.1" if self.host == "0.0.0.0" else self.host  # noqa: S104
        return os.environ.get("PYTHON_BACKEND_URL", f"http://{display_host}:{self.port}")

    # MODULE_CONFIG_START
    # MODULE_CONFIG_END

    model_config = SettingsConfigDict(case_sensitive=False, extra="ignore")

    def __getattr__(self, name: str) -> Any:
        """
        Dynamically read attributes from environment variables.
        For example: settings.opapi_key reads from OPAPI_KEY environment variable.

        Args:
            name: Attribute name (e.g., 'opapi_key')

        Returns:
            Value from environment variable

        Raises:
            AttributeError: If attribute doesn't exist and not found in environment variables
        """
        # Convert attribute name to environment variable name (snake_case -> UPPER_CASE)
        env_var_name = name.upper()

        # Check if environment variable exists
        if env_var_name in os.environ:
            value = os.environ[env_var_name]
            # Cache the value in instance dict to avoid repeated lookups
            self.__dict__[name] = value
            logger.debug(f"Read dynamic attribute {name} from environment variable {env_var_name}")
            return value

        # If not found, raise AttributeError to maintain normal Python behavior
        raise AttributeError(f"'{self.__class__.__name__}' object has no attribute '{name}'")


# Global settings instance
settings = Settings()
