"""Cálculos vectorizados, estadística descriptiva y proyecciones con NumPy."""

from __future__ import annotations

import numpy as np
import pandas as pd


def calcular_metricas_numpy(df: pd.DataFrame) -> dict[str, float]:
    """Calcula métricas estadísticas clave usando arreglos de NumPy."""
    if df.empty:
        return {
            "n": 0,
            "ingreso_media": 0.0,
            "ingreso_mediana": 0.0,
            "gasto_media": 0.0,
            "gasto_std": 0.0,
            "ahorro_media": 0.0,
            "ahorro_mediana": 0.0,
            "ahorro_p25": 0.0,
            "ahorro_p75": 0.0,
            "ahorro_p90": 0.0,
            "pct_deficit": 0.0,
            "correlacion_ingreso_ahorro": 0.0,
        }

    ingresos = df["ingreso_total"].to_numpy(dtype=float)
    gastos = df["gasto_mensual"].to_numpy(dtype=float)
    ahorros = df["ahorro_neto"].to_numpy(dtype=float)

    # Manejo seguro de correlación ante desviación estándar nula
    if len(ingresos) > 1 and np.std(ingresos) > 0 and np.std(ahorros) > 0:
        correlacion = float(np.corrcoef(ingresos, ahorros)[0, 1])
    else:
        correlacion = 0.0

    percentiles = np.percentile(ahorros, [25, 75, 90])

    return {
        "n": int(len(ingresos)),
        "ingreso_media": round(float(np.mean(ingresos)), 2),
        "ingreso_mediana": round(float(np.median(ingresos)), 2),
        "gasto_media": round(float(np.mean(gastos)), 2),
        "gasto_std": round(float(np.std(gastos)), 2),
        "ahorro_media": round(float(np.mean(ahorros)), 2),
        "ahorro_mediana": round(float(np.median(ahorros)), 2),
        "ahorro_p25": round(float(percentiles[0]), 2),
        "ahorro_p75": round(float(percentiles[1]), 2),
        "ahorro_p90": round(float(percentiles[2]), 2),
        "pct_deficit": round(float(np.mean(ahorros < 0.0) * 100.0), 2),
        "correlacion_ingreso_ahorro": round(correlacion, 3),
    }


def proyectar_ahorro_compuesto(
    ahorro_mensual: float,
    meses: int = 12,
    tasa_anual: float = 0.05,
) -> dict[str, list[float] | list[int] | float]:
    """Proyecta el crecimiento del ahorro mes a mes usando operaciones NumPy."""
    if meses <= 0 or ahorro_mensual <= 0:
        return {
            "meses": [],
            "sin_interes": [],
            "con_interes": [],
            "ganancia_intereses": 0.0,
        }

    indice_meses = np.arange(1, meses + 1, dtype=int)
    sin_interes = np.round(indice_meses * ahorro_mensual, 2)

    tasa_mensual = tasa_anual / 12.0
    if tasa_mensual > 0:
        # Valor futuro de una anualidad vencida para cada mes t
        factores = ((1.0 + tasa_mensual) ** indice_meses - 1.0) / tasa_mensual
        con_interes = np.round(ahorro_mensual * factores, 2)
    else:
        con_interes = sin_interes.copy()

    ganancia = round(float(con_interes[-1] - sin_interes[-1]), 2)
    return {
        "meses": indice_meses.tolist(),
        "sin_interes": sin_interes.tolist(),
        "con_interes": con_interes.tolist(),
        "ganancia_intereses": ganancia,
    }
