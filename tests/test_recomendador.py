"""Pruebas unitarias del motor de recomendaciones inteligente."""

from pathlib import Path

import pandas as pd
import pytest

from src.analisis.recomendador_inteligente import (
    calcular_metas_ahorro,
    calcular_puntaje_riesgo,
    detectar_anomalias,
    evaluar_cohorte,
    evaluar_estudiante,
    generar_plan_accion,
    perfiles_a_dataframe,
)
from src.datos.cargador import cargar_csv_estudiantes, generar_dataset_ejemplo
from src.modelos.estudiante import CATEGORIAS_GASTO, Estudiante


def _estudiante(
    id_est: int = 1,
    ingreso: float = 1000.0,
    housing: float = 400.0,
    entertainment: float = 50.0,
    metodo: str = "Debit Card",
) -> Estudiante:
    gastos = {cat: 0.0 for cat in CATEGORIAS_GASTO}
    gastos["housing"] = housing
    gastos["entertainment"] = entertainment
    return Estudiante(
        id_estudiante=id_est,
        edad=21,
        genero="Female",
        anio_estudio="Junior",
        carrera="Economics",
        ingreso_mensual=ingreso,
        ayuda_financiera=0.0,
        matricula=3000.0,
        gastos=gastos,
        metodo_pago=metodo,
    )


def test_puntaje_riesgo_estudiable_saludable() -> None:
    est = _estudiante(ingreso=2000.0, housing=500.0, entertainment=60.0)
    puntaje, factores = calcular_puntaje_riesgo(est)
    assert puntaje == pytest.approx(0.0)
    assert all(valor == 0.0 for valor in factores.values())


def test_puntaje_riesgo_critico_acumula_factores() -> None:
    est = _estudiante(ingreso=1000.0, housing=900.0, entertainment=400.0, metodo="Credit Card")
    puntaje, factores = calcular_puntaje_riesgo(est)
    assert puntaje >= 75.0
    assert factores["deficit"] > 0.0
    assert factores["riesgo_crediticio"] == 10.0
    assert factores["gastos_discrecionales"] > 0.0


def test_puntaje_riesgo_sin_ingresos() -> None:
    est = _estudiante(ingreso=0.0, housing=300.0)
    puntaje, factores = calcular_puntaje_riesgo(est)
    assert factores["sin_ingresos"] == 25.0
    assert puntaje > 0.0


def test_deteccion_anomalias_con_cohorte(tmp_path: Path) -> None:
    ruta = tmp_path / "cohorte.csv"
    generar_dataset_ejemplo(ruta, cantidad=40, semilla=3)
    df, portafolio, _ = cargar_csv_estudiantes(ruta)

    atipico = _estudiante(housing=5000.0)
    anomalias = detectar_anomalias(atipico, df)
    assert any(a.categoria == "housing" and a.tipo == "atípico_alto" for a in anomalias)
    assert anomalias == sorted(anomalias, key=lambda a: abs(a.desviacion_pct), reverse=True)

    normal = portafolio.estudiantes[0]
    assert isinstance(detectar_anomalias(normal, df), list)
    assert detectar_anomalias(normal, None) == []


def test_metas_y_plan_de_accion() -> None:
    est = _estudiante(
        ingreso=1000.0, housing=1000.0, entertainment=400.0, metodo="Credit Card"
    )
    metas = calcular_metas_ahorro(est)
    assert metas["fondo_emergencia"] == pytest.approx(est.gasto_mensual * 4)
    assert metas["meta_mensual"] >= 0.0
    assert metas["meses_para_fondo"] is None or metas["meses_para_fondo"] > 0

    perfil = evaluar_estudiante(est)
    assert perfil.nivel_riesgo == "CRÍTICO"
    assert any(a.codigo == "A01" for a in perfil.plan_accion)
    assert [a.orden for a in perfil.plan_accion] == list(range(1, len(perfil.plan_accion) + 1))
    impactos = [a.impacto_usd_mensual for a in perfil.plan_accion]
    assert impactos == sorted(impactos, reverse=True)
    assert "Riesgo" in perfil.resumen()


def test_plan_accion_caso_saludable() -> None:
    est = _estudiante(ingreso=3000.0, housing=400.0, entertainment=50.0)
    perfil = evaluar_estudiante(est)
    assert perfil.nivel_riesgo == "BAJO"
    assert any(a.codigo == "A00" for a in perfil.plan_accion)
    assert perfil.factores["deficit"] == 0.0


def test_evaluar_cohorte_y_exportacion_dataframe() -> None:
    estudiantes = [
        _estudiante(1, 2000.0, 500.0, 60.0),
        _estudiante(2, 1000.0, 1000.0, 200.0, "Credit Card"),
    ]
    informe = evaluar_cohorte(estudiantes)
    assert informe.total_estudiantes == 2
    assert 0.0 <= informe.riesgo_promedio <= 100.0
    assert sum(informe.distribucion_riesgo.values()) == 2
    assert informe.ahorro_potencial_total >= 0.0
    assert len(informe.recomendaciones_globales()) >= 3

    vacio = evaluar_cohorte([])
    assert vacio.total_estudiantes == 0
    assert vacio.recomendaciones_globales() == ["No hay estudiantes para analizar."]

    df = perfiles_a_dataframe(informe.perfiles)
    assert len(df) == 2
    assert {"puntaje_riesgo", "nivel_riesgo", "meta_ahorro_mensual"}.issubset(df.columns)


def test_generar_plan_accion_coleccion_vacia() -> None:
    est = _estudiante(ingreso=2000.0, housing=500.0)
    plan = generar_plan_accion(est, {}, [], 0.0)
    assert len(plan) == 1
    assert plan[0].codigo == "A00"
