"""Motor de recomendaciones inteligente y analítica de riesgos financieros.

Extiende el motor lógico basado en reglas con tres capacidades adicionales:

1. **Puntaje de riesgo** cuantificable (0-100) a partir de factores ponderados.
2. **Detección de anomalías** por categoría de gasto frente a una cohorte (IQR/MAD).
3. **Plan de acción personalizado** con metas de ahorro, fondo de emergencia,
   impacto estimado y nivel de esfuerzo.

Está diseñado con el mismo estilo que el resto del proyecto: `dataclasses`,
funciones puras, predicados `lambda`, `map`/`reduce` y arreglos NumPy.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from functools import reduce
import math
from typing import Iterable

import numpy as np
import pandas as pd

from src.modelos.estudiante import (
    CATEGORIAS_GASTO,
    NOMBRES_CATEGORIAS_ES,
    Estudiante,
)


NIVELES_RIESGO: tuple[str, ...] = ("BAJO", "MODERADO", "ALTO", "CRÍTICO")
MES_FONDO_EMERGENCIA = 4
TASA_AHORRO_OBJETIVO = 20.0


@dataclass(frozen=True)
class AccionPrioritaria:
    """Acción recomendada con impacto mensual estimado y esfuerzo requerido."""

    codigo: str
    titulo: str
    descripcion: str
    impacto_usd_mensual: float
    esfuerzo: str
    orden: int = 0


@dataclass(frozen=True)
class AnomaliaGasto:
    """Desviación atípica detectada en una categoría respecto de la cohorte."""

    categoria: str
    monto: float
    esperado: float
    desviacion_pct: float
    tipo: str

    @property
    def categoria_legible(self) -> str:
        """Nombre de la categoría en español para reportes e interfaces."""
        return NOMBRES_CATEGORIAS_ES.get(self.categoria, self.categoria)


@dataclass
class PerfilRiesgo:
    """Evaluación integral de riesgo y plan de acción de un estudiante."""

    id_estudiante: int
    puntaje_riesgo: float
    nivel_riesgo: str
    factores: dict[str, float] = field(default_factory=dict)
    anomalias: list[AnomaliaGasto] = field(default_factory=list)
    meta_ahorro_mensual: float = 0.0
    fondo_emergencia_objetivo: float = 0.0
    meses_para_fondo: int | None = None
    plan_accion: list[AccionPrioritaria] = field(default_factory=list)

    def resumen(self) -> str:
        """Devuelve una línea resumida del perfil para tablas y consola."""
        return (
            f"#{self.id_estudiante} | Riesgo {self.puntaje_riesgo:.1f}/100 [{self.nivel_riesgo}] | "
            f"Meta ${self.meta_ahorro_mensual:.2f}/mes | Fondo ${self.fondo_emergencia_objetivo:.2f}"
        )


@dataclass
class InformeCohorte:
    """Agregado de riesgo y hallazgos a nivel de grupo de estudiantes."""

    total_estudiantes: int
    riesgo_promedio: float
    distribucion_riesgo: dict[str, int]
    ahorro_potencial_total: float
    anomalias_detectadas: int
    perfiles: list[PerfilRiesgo] = field(default_factory=list)

    def recomendaciones_globales(self) -> list[str]:
        """Genera conclusiones accionables a partir del estado de la cohorte."""
        if not self.perfiles:
            return ["No hay estudiantes para analizar."]

        criticos = self.distribucion_riesgo.get("CRÍTICO", 0)
        altos = self.distribucion_riesgo.get("ALTO", 0)
        conformidad = round(100.0 * (criticos + altos) / self.total_estudiantes, 1)
        resultados = [
            f"Riesgo promedio del grupo: {self.riesgo_promedio:.1f}/100.",
            f"{criticos} estudiantes críticos y {altos} en riesgo alto ({conformidad}% del grupo).",
            f"Ahorro potencial mensual agregado: ${self.ahorro_potencial_total:.2f}.",
        ]
        if self.anomalias_detectadas:
            resultados.append(
                f"Se detectaron {self.anomalias_detectadas} gastos atípicos que requieren revisión."
            )
        if self.riesgo_promedio >= 45:
            resultados.append(
                "Priorice una intervención grupal: talleres de presupuesto 50/30/20 y revisión de vivienda."
            )
        else:
            resultados.append(
                "El grupo es estable; mantener seguimiento mensual y automatizar el ahorro."
            )
        return resultados


def _clasificar_riesgo(puntaje: float) -> str:
    """Convierte un puntaje numérico en nivel cualitativo de riesgo."""
    if puntaje >= 75:
        return "CRÍTICO"
    if puntaje >= 50:
        return "ALTO"
    if puntaje >= 25:
        return "MODERADO"
    return "BAJO"


def calcular_puntaje_riesgo(estudiante: Estudiante, anomalias: list[AnomaliaGasto] | None = None) -> tuple[float, dict[str, float]]:
    """Calcula un puntaje de riesgo 0-100 y desglosa los factores que lo componen.

    Cada factor aporta un máximo acotado para evitar que una sola variable
    domine el resultado. Los umbrales se derivan de la regla 50/30/20.
    """
    ingresso = estudiante.ingreso_total
    factores: dict[str, float] = {}

    if ingresso <= 0:
        factores["sin_ingresos"] = 25.0
    else:
        factores["sin_ingresos"] = 0.0

    if estudiante.ahorro_neto < 0:
        proporcion_deficit = abs(estudiante.ahorro_neto) / ingresso if ingresso > 0 else 1.0
        factores["deficit"] = round(min(35.0, 20.0 + proporcion_deficit * 30.0), 2)
    else:
        factores["deficit"] = 0.0

    tasa = estudiante.tasa_ahorro()
    if tasa < 0:
        factores["tasa_ahorro"] = 15.0
    elif tasa < 10:
        factores["tasa_ahorro"] = 12.0
    elif tasa < TASA_AHORRO_OBJETIVO:
        factores["tasa_ahorro"] = 6.0
    else:
        factores["tasa_ahorro"] = 0.0

    base = ingresso if ingresso > 0 else (estudiante.gasto_mensual if estudiante.gasto_mensual > 0 else 1.0)
    pct_esencial = round((estudiante.gasto_esencial / base) * 100.0, 2)
    pct_discrecional = round((estudiante.gasto_discrecional / base) * 100.0, 2)

    if pct_esencial > 70:
        factores["gastos_esenciales"] = 15.0
    elif pct_esencial > 55:
        factores["gastos_esenciales"] = 9.0
    else:
        factores["gastos_esenciales"] = 0.0

    if pct_discrecional > 45:
        factores["gastos_discrecionales"] = 15.0
    elif pct_discrecional > 30:
        factores["gastos_discrecionales"] = 9.0
    else:
        factores["gastos_discrecionales"] = 0.0

    usa_credito = estudiante.metodo_pago.strip().lower() == "credit card"
    factores["riesgo_crediticio"] = 10.0 if usa_credito and estudiante.ahorro_neto <= 0 else 0.0

    factores["anomalias"] = round(min(10.0, 5.0 * len(anomalias or [])), 2)

    puntaje = round(min(100.0, max(0.0, sum(factores.values()))), 2)
    return puntaje, factores


def detectar_anomalias(
    estudiante: Estudiante,
    df_cohorte: pd.DataFrame | None,
    factor_iqr: float = 1.5,
) -> list[AnomaliaGasto]:
    """Detecta gastos atípicos usando el rango intercuartílico de la cohorte.

    Si la cohorte es demasiado pequeña (<4 registros) o una categoría tiene
    rango cero, se usa la media y la desviación estándar como respaldo.
    """
    if df_cohorte is None or df_cohorte.empty:
        return []

    anomalias: list[AnomaliaGasto] = []
    for categoria in CATEGORIAS_GASTO:
        if categoria not in df_cohorte.columns:
            continue
        serie = pd.to_numeric(df_cohorte[categoria], errors="coerce").dropna().astype(float)
        if serie.empty:
            continue

        valor = float(estudiante.gastos[categoria])
        q1, q3 = (float(n) for n in np.percentile(serie.to_numpy(), [25, 75]))
        iqr = q3 - q1

        if len(serie) >= 4 and iqr > 0:
            limite_inferior = q1 - factor_iqr * iqr
            limite_superior = q3 + factor_iqr * iqr
            esperado = float(np.median(serie.to_numpy()))
            es_alto = valor > limite_superior
            es_bajo = valor < limite_inferior
        else:
            media = float(np.mean(serie.to_numpy()))
            std = float(np.std(serie.to_numpy()))
            if std == 0:
                continue
            esperado = media
            es_alto = valor > media + 2.0 * std
            es_bajo = valor < media - 2.0 * std

        if not (es_alto or es_bajo):
            continue

        desviacion = round(((valor - esperado) / esperado) * 100.0, 2) if esperado > 0 else 100.0
        anomalias.append(
            AnomaliaGasto(
                categoria=categoria,
                monto=round(valor, 2),
                esperado=round(esperado, 2),
                desviacion_pct=desviacion,
                tipo="atípico_alto" if es_alto else "atípico_bajo",
            )
        )

    return sorted(anomalias, key=lambda a: abs(a.desviacion_pct), reverse=True)


def calcular_metas_ahorro(estudiante: Estudiante, meses_fondo: int = MES_FONDO_EMERGENCIA) -> dict[str, float | int | None]:
    """Calcula la meta mensual, el fondo de emergencia y el tiempo estimado."""
    base = estudiante.ingreso_total
    objetivo = round(estudiante.gasto_mensual * meses_fondo, 2)
    meta = round(max(0.0, base * (TASA_AHORRO_OBJETIVO / 100.0) - estudiante.ahorro_neto), 2)
    meses: int | None = None
    if meta > 0 and objetivo > 0:
        meses = math.ceil(objetivo / meta)
    elif estudiante.ahorro_neto > 0 and objetivo > 0:
        meses = math.ceil(objetivo / estudiante.ahorro_neto)
    return {
        "meta_mensual": meta,
        "fondo_emergencia": objetivo,
        "meses_para_fondo": meses,
    }


def generar_plan_accion(
    estudiante: Estudiante,
    factores: dict[str, float],
    anomalias: list[AnomaliaGasto],
    meta: float,
) -> list[AccionPrioritaria]:
    """Construye un plan de acción ordenado por impacto mensual estimado."""
    acciones: list[AccionPrioritaria] = []
    ingreso = estudiante.ingreso_total
    gasto = estudiante.gasto_mensual

    if factores.get("deficit", 0.0) > 0:
        impacto = round(min(abs(estudiante.ahorro_neto), gasto * 0.30), 2)
        cat = estudiante.categoria_mayor_gasto()
        acciones.append(
            AccionPrioritaria(
                codigo="A01",
                titulo="Cerrar el déficit mensual",
                descripcion=(
                    f"Reduzca {NOMBRES_CATEGORIAS_ES.get(cat[0], cat[0])} (${cat[1]:.2f}) "
                    "y gasto discrecional hasta equilibrar el presupuesto."
                ),
                impacto_usd_mensual=impacto,
                esfuerzo="ALTO",
            )
        )

    if factores.get("gastos_discrecionales", 0.0) > 0:
        exceso = max(0.0, estudiante.gasto_discrecional - 0.30 * ingreso)
        acciones.append(
            AccionPrioritaria(
                codigo="A02",
                titulo="Tope de gastos discrecionales al 30%",
                descripcion=(
                    f"Gasto actual ${estudiante.gasto_discrecional:.2f}; límite sugerido "
                    f"${0.30 * ingreso:.2f}. Defina un presupuesto semanal."
                ),
                impacto_usd_mensual=round(exceso, 2),
                esfuerzo="MEDIO",
            )
        )

    if factores.get("gastos_esenciales", 0.0) > 0:
        ahorro = round(ingreso * 0.06, 2)
        acciones.append(
            AccionPrioritaria(
                codigo="A03",
                titulo="Optimizar gastos esenciales",
                descripcion=(
                    "Evalúe vivienda compartida, plan de comidas y transporte estudiantil "
                    "para bajar el peso de las necesidades básicas."
                ),
                impacto_usd_mensual=ahorro,
                esfuerzo="ALTO",
            )
        )

    if factores.get("riesgo_crediticio", 0.0) > 0:
        acciones.append(
            AccionPrioritaria(
                codigo="A04",
                titulo="Migrar pagos a débito o efectivo",
                descripcion="Evite financiar gastos corrientes con tarjeta de crédito para no pagar intereses.",
                impacto_usd_mensual=round(gasto * 0.05, 2),
                esfuerzo="BAJO",
            )
        )

    for indice, anomalia in enumerate(anomalias[:3], start=1):
        if anomalia.tipo != "atípico_alto":
            continue
        reduccion = round(max(0.0, anomalia.monto - anomalia.esperado) * 0.5, 2)
        if reduccion <= 0:
            continue
        acciones.append(
            AccionPrioritaria(
                codigo=f"A{4 + indice:02d}",
                titulo=f"Revisar gasto atípico en {anomalia.categoria_legible}",
                descripcion=(
                    f"Monto ${anomalia.monto:.2f} vs. esperado ${anomalia.esperado:.2f} "
                    f"({anomalia.desviacion_pct:+.1f}%)."
                ),
                impacto_usd_mensual=reduccion,
                esfuerzo="MEDIO",
            )
        )

    if meta > 0:
        acciones.append(
            AccionPrioritaria(
                codigo="A90",
                titulo="Automatizar el ahorro",
                descripcion=(
                    f"Programe una transferencia fija de ${meta:.2f} mensuales apenas "
                    "reciba sus ingresos."
                ),
                impacto_usd_mensual=meta,
                esfuerzo="BAJO",
            )
        )

    if not acciones:
        acciones.append(
            AccionPrioritaria(
                codigo="A00",
                titulo="Mantener el equilibrio",
                descripcion="Sus finanzas están equilibradas; continúe registrando gastos y diversifique su ahorro.",
                impacto_usd_mensual=0.0,
                esfuerzo="BAJO",
            )
        )

    ordenadas = sorted(acciones, key=lambda a: a.impacto_usd_mensual, reverse=True)
    return [
        AccionPrioritaria(
            codigo=a.codigo,
            titulo=a.titulo,
            descripcion=a.descripcion,
            impacto_usd_mensual=a.impacto_usd_mensual,
            esfuerzo=a.esfuerzo,
            orden=indice,
        )
        for indice, a in enumerate(ordenadas, start=1)
    ]


def evaluar_estudiante(
    estudiante: Estudiante,
    df_cohorte: pd.DataFrame | None = None,
) -> PerfilRiesgo:
    """Ejecuta el pipeline completo de analítica inteligente para un estudiante."""
    anomalias = detectar_anomalias(estudiante, df_cohorte)
    puntaje, factores = calcular_puntaje_riesgo(estudiante, anomalias)
    metas = calcular_metas_ahorro(estudiante)
    meta = float(metas["meta_mensual"])
    return PerfilRiesgo(
        id_estudiante=estudiante.id_estudiante,
        puntaje_riesgo=puntaje,
        nivel_riesgo=_clasificar_riesgo(puntaje),
        factores=factores,
        anomalias=anomalias,
        meta_ahorro_mensual=meta,
        fondo_emergencia_objetivo=float(metas["fondo_emergencia"]),
        meses_para_fondo=metas["meses_para_fondo"],
        plan_accion=generar_plan_accion(estudiante, factores, anomalias, meta),
    )


def evaluar_cohorte(
    estudiantes: Iterable[Estudiante],
    df_cohorte: pd.DataFrame | None = None,
) -> InformeCohorte:
    """Evalúa todos los estudiantes y agrega los hallazgos del grupo."""
    lista = list(estudiantes)
    perfiles = [evaluar_estudiante(est, df_cohorte) for est in lista]
    if not perfiles:
        return InformeCohorte(0, 0.0, {n: 0 for n in NIVELES_RIESGO}, 0.0, 0, [])

    puntajes = np.array([p.puntaje_riesgo for p in perfiles], dtype=float)
    distribucion = {
        nivel: sum(1 for p in perfiles if p.nivel_riesgo == nivel) for nivel in NIVELES_RIESGO
    }
    ahorro_potencial = round(
        reduce(
            lambda acc, p: acc + sum(a.impacto_usd_mensual for a in p.plan_accion),
            perfiles,
            0.0,
        ),
        2,
    )
    return InformeCohorte(
        total_estudiantes=len(perfiles),
        riesgo_promedio=round(float(np.mean(puntajes)), 2),
        distribucion_riesgo=distribucion,
        ahorro_potencial_total=ahorro_potencial,
        anomalias_detectadas=sum(len(p.anomalias) for p in perfiles),
        perfiles=perfiles,
    )


def perfiles_a_dataframe(perfiles: Iterable[PerfilRiesgo]) -> pd.DataFrame:
    """Convierte una colección de perfiles en un DataFrame exportable."""
    filas = [
        {
            "id_estudiante": p.id_estudiante,
            "puntaje_riesgo": p.puntaje_riesgo,
            "nivel_riesgo": p.nivel_riesgo,
            "meta_ahorro_mensual": p.meta_ahorro_mensual,
            "fondo_emergencia_objetivo": p.fondo_emergencia_objetivo,
            "meses_para_fondo": p.meses_para_fondo,
            "cantidad_anomalias": len(p.anomalias),
            "impacto_plan_usd": round(sum(a.impacto_usd_mensual for a in p.plan_accion), 2),
        }
        for p in perfiles
    ]
    return pd.DataFrame(filas)
