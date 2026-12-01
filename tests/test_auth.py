"""Pruebas unitarias para el módulo de autenticación y gestión de usuarios."""

from pathlib import Path

from src.auth.gestor_usuarios import GestorUsuarios


def test_cuentas_demo_precargadas_y_autenticacion(tmp_path: Path) -> None:
    ruta_usuarios = tmp_path / "usuarios.json"
    gestor = GestorUsuarios(ruta_usuarios)

    assert ruta_usuarios.exists()
    sesion_admin = gestor.autenticar("admin", "FinSight2026!")
    assert sesion_admin is not None
    assert sesion_admin.rol == "Administrador"

    assert gestor.autenticar("admin", "clave_incorrecta") is None
    assert gestor.autenticar("no_existe", "FinSight2026!") is None


def test_registro_y_login_nuevo_usuario(tmp_path: Path) -> None:
    gestor = GestorUsuarios(tmp_path / "usuarios.json")

    ok, msg = gestor.registrar("ana.lopez", "Ana López", "ana@uni.edu", "Segura123")
    assert ok is True
    assert "creada" in msg.lower()

    sesion = gestor.autenticar("ANA.LOPEZ", "Segura123")
    assert sesion is not None
    assert sesion.nombre_completo == "Ana López"

    # Usuario duplicado o contraseña corta deben rechazarse
    dup_ok, _ = gestor.registrar("ana.lopez", "Otra Ana", "", "Segura123")
    assert dup_ok is False

    corta_ok, _ = gestor.registrar("carlos", "Carlos Ruiz", "", "123")
    assert corta_ok is False
