"""Pruebas unitarias para el módulo del Paradigma Funcional."""

from src.modelos.estudiante import CATEGORIAS_GASTO, Estudiante
from src.paradigmas.funcional import (
    calcular_resumen_reduce,
    componer,
    crear_filtro_carrera,
    es_ahorro_saludable,
    es_deficit,
    extraer_top_ahorradores,
    filtrar_estudiantes,
    ordenar_por_metrica,
    totales_por_categoria_funcional,
)


def _est(id_est: int, carrera: str, ingreso: float, housing: float, entertainment: float = 50.0) -> Estudiante:
    gastos = {cat: 0.0 for cat in CATEGORIAS_GASTO}
    gastos["housing"] = housing
    gastos["entertainment"] = entertainment
    return Estudiante(
        id_estudiante=id_est,
        edad=20,
        genero="Male",
        anio_estudio="Sophomore",
        carrera=carrera,
        ingreso_mensual=ingreso,
        ayuda_financiera=0.0,
        matricula=3000.0,
        gastos=gastos,
        metodo_pago="Debit Card",
    )


def test_filtros_lambda_y_ordenamiento() -> None:
    estudiantes = [
        _est(1, "Engineering", 1000.0, 1100.0),  # deficit -150
        _est(2, "Computer Science", 1500.0, 600.0),  # ahorro 850 (56.67%)
        _est(3, "Computer Science", 1000.0, 850.0),  # ahorro 100 (10%)
    ]
    deficitarios = filtrar_estudiantes(estudiantes, es_deficit)
    assert [e.id_estudiante for e in deficitarios] == [1]

    saludables = filtrar_estudiantes(estudiantes, es_ahorro_saludable)
    assert [e.id_estudiante for e in saludables] == [2]

    cs = filtrar_estudiantes(estudiantes, crear_filtro_carrera("computer science"))
    assert [e.id_estudiante for e in cs] == [2, 3]

    ordenados = ordenar_por_metrica(estudiantes, lambda e: e.ahorro_neto, descendente=True)
    assert [e.id_estudiante for e in ordenados] == [2, 3, 1]


def test_reduce_y_composicion() -> None:
    estudiantes = [
        _est(1, "Biology", 1000.0, 1200.0, 0.0),
        _est(2, "Biology", 1000.0, 500.0, 100.0),
    ]
    resumen = calcular_resumen_reduce(estudiantes)
    assert resumen["cantidad"] == 2
    assert resumen["ingresos_totales"] == 2000.0
    assert resumen["gastos_totales"] == 1800.0
    assert resumen["ahorro_neto_total"] == 200.0
    assert resumen["estudiantes_en_deficit"] == 1

    totales_cat = totales_por_categoria_funcional(estudiantes)
    assert totales_cat["housing"] == 1700.0
    assert totales_cat["entertainment"] == 100.0

    pipeline = componer(lambda x: x + 10, lambda x: x * 2)
    assert pipeline(5) == 30


def test_casos_borde_coleccion_vacia() -> None:
    assert calcular_resumen_reduce([])["cantidad"] == 0
    assert extraer_top_ahorradores([], n=5) == []
    assert extraer_top_ahorradores([_est(1, "Art", 1000.0, 200.0)], n=0) == []
