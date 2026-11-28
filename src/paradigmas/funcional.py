"""Módulo del Paradigma Funcional.

Aplica funciones puras, expresiones lambda, map, filter, functools.reduce,
sorted con claves funcionales y composición de funciones sin mutar entradas.
"""

from __future__ import annotations

from functools import reduce
from typing import Callable, Iterable, TypeVar

from src.modelos.estudiante import CATEGORIAS_GASTO, Estudiante

T = TypeVar("T")


# Predicados lambda reutilizables
es_deficit = lambda est: est.ahorro_neto < 0.0
es_ahorro_saludable = lambda est: est.tasa_ahorro() >= 20.0
usa_credito = lambda est: est.metodo_pago.strip().lower() == "credit card"
sin_ingresos = lambda est: est.ingreso_total <= 0.0


def crear_filtro_carrera(carrera: str) -> Callable[[Estudiante], bool]:
    """Genera un predicado lambda para filtrar por carrera universitaria."""
    objetivo = carrera.strip().lower()
    return lambda est: est.carrera.strip().lower() == objetivo


def crear_filtro_anio(anio: str) -> Callable[[Estudiante], bool]:
    """Genera un predicado lambda para filtrar por año académico."""
    objetivo = anio.strip().lower()
    return lambda est: est.anio_estudio.strip().lower() == objetivo


def crear_filtro_rango_edad(min_edad: int, max_edad: int) -> Callable[[Estudiante], bool]:
    """Genera un predicado lambda para filtrar por rango de edad inclusive."""
    return lambda est: min_edad <= est.edad <= max_edad


def filtrar_estudiantes(
    estudiantes: Iterable[Estudiante],
    predicado: Callable[[Estudiante], bool],
) -> list[Estudiante]:
    """Filtra una colección de estudiantes aplicando un predicado puro."""
    return list(filter(predicado, estudiantes))


def transformar_estudiantes(
    estudiantes: Iterable[Estudiante],
    transformador: Callable[[Estudiante], T],
) -> list[T]:
    """Proyecta cada estudiante a un nuevo valor mediante map."""
    return list(map(transformador, estudiantes))


def ordenar_por_metrica(
    estudiantes: Iterable[Estudiante],
    clave: Callable[[Estudiante], float],
    descendente: bool = True,
) -> list[Estudiante]:
    """Devuelve una nueva lista ordenada según una función clave lambda."""
    return sorted(estudiantes, key=clave, reverse=descendente)


def componer(*funciones: Callable[[T], T]) -> Callable[[T], T]:
    """Compone una secuencia de funciones puras de izquierda a derecha."""
    return reduce(
        lambda f, g: (lambda x: g(f(x))),
        funciones,
        lambda x: x,
    )


def calcular_resumen_reduce(estudiantes: Iterable[Estudiante]) -> dict[str, float]:
    """Acumula métricas globales usando map y functools.reduce con lambda."""
    lista = list(estudiantes)
    if not lista:
        return {
            "cantidad": 0,
            "ingresos_totales": 0.0,
            "gastos_totales": 0.0,
            "ahorro_neto_total": 0.0,
            "estudiantes_en_deficit": 0,
            "tasa_ahorro_promedio_pct": 0.0,
        }

    tuplas = list(
        map(
            lambda e: (
                e.ingreso_total,
                e.gasto_mensual,
                e.ahorro_neto,
                1 if e.ahorro_neto < 0 else 0,
                e.tasa_ahorro(),
            ),
            lista,
        )
    )

    acumulado = reduce(
        lambda acc, item: (
            acc[0] + item[0],
            acc[1] + item[1],
            acc[2] + item[2],
            acc[3] + item[3],
            acc[4] + item[4],
        ),
        tuplas,
        (0.0, 0.0, 0.0, 0, 0.0),
    )

    n = len(lista)
    return {
        "cantidad": n,
        "ingresos_totales": round(acumulado[0], 2),
        "gastos_totales": round(acumulado[1], 2),
        "ahorro_neto_total": round(acumulado[2], 2),
        "estudiantes_en_deficit": int(acumulado[3]),
        "tasa_ahorro_promedio_pct": round(acumulado[4] / n, 2),
    }


def totales_por_categoria_funcional(estudiantes: Iterable[Estudiante]) -> dict[str, float]:
    """Calcula el total gastado por categoría de manera funcional pura."""
    lista = list(estudiantes)
    if not lista:
        return {cat: 0.0 for cat in CATEGORIAS_GASTO}

    return {
        cat: round(
            reduce(lambda acc, est: acc + est.gastos[cat], lista, 0.0),
            2,
        )
        for cat in CATEGORIAS_GASTO
    }


def extraer_top_ahorradores(estudiantes: Iterable[Estudiante], n: int = 5) -> list[dict[str, object]]:
    """Combina filter, sorted con lambda y map para obtener el top N de ahorro."""
    if n <= 0:
        return []
    con_superavit = filtrar_estudiantes(estudiantes, lambda e: e.ahorro_neto > 0)
    ordenados = ordenar_por_metrica(con_superavit, lambda e: e.tasa_ahorro(), descendente=True)
    return transformar_estudiantes(
        ordenados[:n],
        lambda e: {
            "id_estudiante": e.id_estudiante,
            "carrera": e.carrera,
            "anio": e.anio_estudio,
            "ingreso_total": e.ingreso_total,
            "gasto_mensual": e.gasto_mensual,
            "ahorro_neto": e.ahorro_neto,
            "tasa_ahorro_pct": e.tasa_ahorro(),
        },
    )
