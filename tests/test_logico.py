"""Pruebas unitarias para el motor de inferencia del Paradigma Lógico."""

from src.modelos.estudiante import CATEGORIAS_GASTO, Estudiante
from src.paradigmas.logico import MotorInferenciaFinanciera


def _crear_perfil(
    ingreso: float,
    housing: float = 300.0,
    entertainment: float = 50.0,
    metodo: str = "Debit Card",
) -> Estudiante:
    gastos = {cat: 0.0 for cat in CATEGORIAS_GASTO}
    gastos["housing"] = housing
    gastos["entertainment"] = entertainment
    return Estudiante(
        id_estudiante=1,
        edad=21,
        genero="Female",
        anio_estudio="Senior",
        carrera="Economics",
        ingreso_mensual=ingreso,
        ayuda_financiera=0.0,
        matricula=3500.0,
        gastos=gastos,
        metodo_pago=metodo,
    )


def test_diagnostico_critico_con_deficit_y_tarjeta_credito() -> None:
    motor = MotorInferenciaFinanciera()
    est = _crear_perfil(ingreso=1000.0, housing=900.0, entertainment=250.0, metodo="Credit Card")
    diag = motor.diagnosticar(est)

    codigos = {rec.codigo for rec in diag.recomendaciones}
    assert diag.estado_salud == "CRÍTICO"
    assert {"R02", "R03", "R05", "R06"}.issubset(codigos)


def test_diagnostico_saludable() -> None:
    motor = MotorInferenciaFinanciera()
    est = _crear_perfil(ingreso=2000.0, housing=600.0, entertainment=80.0, metodo="Debit Card")
    diag = motor.diagnosticar(est)

    codigos = {rec.codigo for rec in diag.recomendaciones}
    assert diag.estado_salud == "SALUDABLE"
    assert "R08" in codigos


def test_caso_borde_sin_ingresos() -> None:
    motor = MotorInferenciaFinanciera()
    est = _crear_perfil(ingreso=0.0, housing=400.0, entertainment=0.0)
    diag = motor.diagnosticar(est)

    codigos = {rec.codigo for rec in diag.recomendaciones}
    assert diag.estado_salud == "CRÍTICO"
    assert "R01" in codigos
