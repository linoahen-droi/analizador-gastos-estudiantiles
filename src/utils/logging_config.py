"""Configuración centralizada de logging para toda la aplicación.

Los módulos obtienen un logger con ``logging.getLogger(__name__)``. La
configuración por defecto escribe a consola desde `main.py`, `app_streamlit.py`
y `app_tkinter.py` para evitar duplicar mensajes al importar módulos.
"""

from __future__ import annotations

import logging
from pathlib import Path

FORMATO = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
FECHA = "%Y-%m-%d %H:%M:%S"


def configurar_logging(nivel: int = logging.INFO, archivo: str | Path | None = None) -> None:
    """Configura el logger raíz de forma idempotente.

    Args:
        nivel: Nivel mínimo de severidad (por defecto ``INFO``).
        archivo: Ruta opcional para guardar los eventos en disco.
    """
    raiz = logging.getLogger()
    if raiz.handlers:
        for handler in list(raiz.handlers):
            raiz.removeHandler(handler)

    raiz.setLevel(nivel)
    formateador = logging.Formatter(FORMATO, datefmt=FECHA)

    consola = logging.StreamHandler()
    consola.setFormatter(formateador)
    consola.setLevel(nivel)
    raiz.addHandler(consola)

    if archivo is not None:
        ruta = Path(archivo)
        ruta.parent.mkdir(parents=True, exist_ok=True)
        manejador_archivo = logging.FileHandler(ruta, encoding="utf-8")
        manejador_archivo.setFormatter(formateador)
        manejador_archivo.setLevel(nivel)
        raiz.addHandler(manejador_archivo)


def obtener_logger(nombre: str) -> logging.Logger:
    """Devuelve un logger nombrado, útil para módulos individuales."""
    return logging.getLogger(nombre)
