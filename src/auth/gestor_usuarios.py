"""Gestión de usuarios, hash seguro PBKDF2 y control de acceso al panel FinSight."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import hmac
import json
from pathlib import Path
import secrets
from typing import Any


RUTA_USUARIOS_DEFECTO = Path("data/usuarios.json")
ITERACIONES_PBKDF2 = 120_000

CUENTAS_DEMO: tuple[dict[str, str], ...] = (
    {
        "usuario": "admin",
        "contrasena": "FinSight2026!",
        "nombre_completo": "Administrador FinSight",
        "correo": "admin@finsight.edu",
        "rol": "Administrador",
    },
    {
        "usuario": "estudiante",
        "contrasena": "Ahorro2026!",
        "nombre_completo": "Estudiante Demo",
        "correo": "estudiante@finsight.edu",
        "rol": "Estudiante",
    },
    {
        "usuario": "docente",
        "contrasena": "Evaluacion2026!",
        "nombre_completo": "Docente Evaluador",
        "correo": "docente@finsight.edu",
        "rol": "Evaluador",
    },
)


@dataclass(frozen=True)
class UsuarioSesion:
    """Representa al usuario autenticado dentro de la sesión del panel."""

    usuario: str
    nombre_completo: str
    rol: str
    correo: str


def _hashear_contrasena(contrasena: str, salt_hex: str | None = None) -> tuple[str, str]:
    """Genera un hash PBKDF2-HMAC-SHA256 con salt aleatorio."""
    salt = bytes.fromhex(salt_hex) if salt_hex else secrets.token_bytes(16)
    derivado = hashlib.pbkdf2_hmac(
        "sha256",
        contrasena.encode("utf-8"),
        salt,
        ITERACIONES_PBKDF2,
    )
    return salt.hex(), derivado.hex()


def _verificar_contrasena(contrasena: str, salt_hex: str, hash_guardado: str) -> bool:
    """Verifica una contraseña en tiempo constante."""
    try:
        _, hash_calculado = _hashear_contrasena(contrasena, salt_hex=salt_hex)
    except ValueError:
        return False
    return hmac.compare_digest(hash_calculado, hash_guardado)


class GestorUsuarios:
    """Administra registro, persistencia JSON y autenticación de usuarios."""

    def __init__(self, ruta_archivo: str | Path = RUTA_USUARIOS_DEFECTO) -> None:
        self.ruta_archivo = Path(ruta_archivo)
        self._asegurar_almacen()

    def _asegurar_almacen(self) -> None:
        """Crea el almacén de usuarios con cuentas demo si aún no existe."""
        self.ruta_archivo.parent.mkdir(parents=True, exist_ok=True)
        if self.ruta_archivo.exists():
            return

        registros: dict[str, dict[str, Any]] = {}
        for cuenta in CUENTAS_DEMO:
            salt_hex, hash_hex = _hashear_contrasena(cuenta["contrasena"])
            registros[cuenta["usuario"]] = {
                "usuario": cuenta["usuario"],
                "nombre_completo": cuenta["nombre_completo"],
                "correo": cuenta["correo"],
                "rol": cuenta["rol"],
                "salt": salt_hex,
                "hash": hash_hex,
            }
        self._guardar(registros)

    def _cargar(self) -> dict[str, dict[str, Any]]:
        """Lee los usuarios registrados desde disco de forma segura."""
        self._asegurar_almacen()
        try:
            contenido = self.ruta_archivo.read_text(encoding="utf-8")
            datos = json.loads(contenido)
            return datos if isinstance(datos, dict) else {}
        except (OSError, json.JSONDecodeError):
            return {}

    def _guardar(self, usuarios: dict[str, dict[str, Any]]) -> None:
        """Persiste el diccionario de usuarios en formato JSON."""
        self.ruta_archivo.parent.mkdir(parents=True, exist_ok=True)
        self.ruta_archivo.write_text(
            json.dumps(usuarios, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

    def autenticar(self, usuario: str, contrasena: str) -> UsuarioSesion | None:
        """Valida credenciales y devuelve un UsuarioSesion o None si fallan."""
        clave = usuario.strip().lower()
        if not clave or not contrasena:
            return None

        usuarios = self._cargar()
        registro = usuarios.get(clave)
        if not registro:
            return None

        if not _verificar_contrasena(contrasena, registro.get("salt", ""), registro.get("hash", "")):
            return None

        return UsuarioSesion(
            usuario=registro["usuario"],
            nombre_completo=registro.get("nombre_completo", registro["usuario"]),
            rol=registro.get("rol", "Estudiante"),
            correo=registro.get("correo", ""),
        )

    def registrar(
        self,
        usuario: str,
        nombre_completo: str,
        correo: str,
        contrasena: str,
        rol: str = "Estudiante",
    ) -> tuple[bool, str]:
        """Registra un nuevo usuario validando formato, duplicados y contraseña."""
        clave = usuario.strip().lower()
        nombre = nombre_completo.strip()
        correo_limpio = correo.strip()

        if len(clave) < 3 or not clave.replace("_", "").replace(".", "").isalnum():
            return False, "El usuario debe tener al menos 3 caracteres alfanuméricos (o '_' / '.')."
        if not nombre:
            return False, "Ingresa tu nombre completo."
        if len(contrasena) < 6:
            return False, "La contraseña debe tener al menos 6 caracteres."

        usuarios = self._cargar()
        if clave in usuarios:
            return False, f"El usuario '{clave}' ya se encuentra registrado."

        salt_hex, hash_hex = _hashear_contrasena(contrasena)
        usuarios[clave] = {
            "usuario": clave,
            "nombre_completo": nombre,
            "correo": correo_limpio or f"{clave}@finsight.edu",
            "rol": rol,
            "salt": salt_hex,
            "hash": hash_hex,
        }
        self._guardar(usuarios)
        return True, f"Cuenta '{clave}' creada correctamente. Ya puedes iniciar sesión."

    @staticmethod
    def obtener_cuentas_demo() -> list[dict[str, str]]:
        """Devuelve credenciales públicas de demostración para pruebas rápidas."""
        return [
            {
                "usuario": c["usuario"],
                "contrasena": c["contrasena"],
                "rol": c["rol"],
                "nombre_completo": c["nombre_completo"],
            }
            for c in CUENTAS_DEMO
        ]
