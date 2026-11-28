"""Procesamiento tabular, transformación de columnas y filtros con Pandas."""

from __future__ import annotations

import pandas as pd

from src.modelos.estudiante import (
    CATEGORIAS_DISCRECIONALES,
    CATEGORIAS_ESENCIALES,
    CATEGORIAS_GASTO,
    NOMBRES_CATEGORIAS_ES,
)


def enriquecer_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Agrega columnas derivadas mediante transformaciones vectorizadas y lambdas."""
    if df.empty:
        return df.copy()

    res = df.copy()
    res["ingreso_total"] = (res["monthly_income"] + res["financial_aid"]).round(2)
    res["gasto_mensual"] = res[list(CATEGORIAS_GASTO)].sum(axis=1).round(2)
    res["gasto_esencial"] = res[list(CATEGORIAS_ESENCIALES)].sum(axis=1).round(2)
    res["gasto_discrecional"] = res[list(CATEGORIAS_DISCRECIONALES)].sum(axis=1).round(2)
    res["ahorro_neto"] = (res["ingreso_total"] - res["gasto_mensual"]).round(2)

    # Transformación con función lambda manejando ingreso_total == 0
    res["tasa_ahorro_pct"] = res.apply(
        lambda fila: (
            0.0
            if fila["ingreso_total"] <= 0 and fila["gasto_mensual"] == 0
            else (-100.0 if fila["ingreso_total"] <= 0 else round((fila["ahorro_neto"] / fila["ingreso_total"]) * 100.0, 2))
        ),
        axis=1,
    )

    res["pct_esenciales"] = res.apply(
        lambda fila: round((fila["gasto_esencial"] / fila["ingreso_total"]) * 100.0, 2)
        if fila["ingreso_total"] > 0
        else 0.0,
        axis=1,
    )

    res["pct_discrecionales"] = res.apply(
        lambda fila: round((fila["gasto_discrecional"] / fila["ingreso_total"]) * 100.0, 2)
        if fila["ingreso_total"] > 0
        else 0.0,
        axis=1,
    )

    res["categoria_top"] = res[list(CATEGORIAS_GASTO)].apply(
        lambda fila: NOMBRES_CATEGORIAS_ES.get(str(fila.idxmax()), str(fila.idxmax())),
        axis=1,
    )

    res["estado_financiero"] = res["tasa_ahorro_pct"].apply(
        lambda tasa: (
            "CRÍTICO"
            if tasa < 0
            else ("EN RIESGO" if tasa < 10 else ("ESTABLE" if tasa < 20 else "SALUDABLE"))
        )
    )

    res["en_deficit"] = res["ahorro_neto"].apply(lambda ahorro: ahorro < 0)
    return res


def filtrar_dataframe(
    df: pd.DataFrame,
    carrera: str | None = None,
    anio: str | None = None,
    metodo_pago: str | None = None,
    solo_deficit: bool = False,
) -> pd.DataFrame:
    """Aplica filtros combinables sobre un DataFrame enriquecido."""
    filtrado = df.copy()
    if carrera:
        filtrado = filtrado[filtrado["major"].str.lower() == carrera.strip().lower()]
    if anio:
        filtrado = filtrado[filtrado["year_in_school"].str.lower() == anio.strip().lower()]
    if metodo_pago:
        filtrado = filtrado[
            filtrado["preferred_payment_method"].str.lower() == metodo_pago.strip().lower()
        ]
    if solo_deficit and "ahorro_neto" in filtrado.columns:
        filtrado = filtrado[filtrado["ahorro_neto"] < 0]
    return filtrado.reset_index(drop=True)


def _resumen_agrupado(df: pd.DataFrame, columna_grupo: str) -> pd.DataFrame:
    """Helper reutilizable para resumir métricas financieras por una columna categórica."""
    if df.empty:
        return pd.DataFrame()

    resumen = (
        df.groupby(columna_grupo, as_index=False)
        .agg(
            estudiantes=("ingreso_total", "count"),
            ingreso_promedio=("ingreso_total", "mean"),
            gasto_promedio=("gasto_mensual", "mean"),
            ahorro_promedio=("ahorro_neto", "mean"),
            tasa_ahorro_prom_pct=("tasa_ahorro_pct", "mean"),
            en_deficit=("en_deficit", "sum"),
        )
        .sort_values(by="tasa_ahorro_prom_pct", ascending=False)
        .reset_index(drop=True)
    )
    for col in ("ingreso_promedio", "gasto_promedio", "ahorro_promedio", "tasa_ahorro_prom_pct"):
        resumen[col] = resumen[col].round(2)
    return resumen


def resumen_por_carrera(df: pd.DataFrame) -> pd.DataFrame:
    """Agrupa métricas financieras por carrera universitaria."""
    return _resumen_agrupado(df, "major")


def resumen_por_anio(df: pd.DataFrame) -> pd.DataFrame:
    """Agrupa métricas financieras por año académico."""
    return _resumen_agrupado(df, "year_in_school")


def resumen_por_metodo_pago(df: pd.DataFrame) -> pd.DataFrame:
    """Agrupa métricas financieras por método de pago preferido."""
    return _resumen_agrupado(df, "preferred_payment_method")


def tabla_gastos_por_categoria(df: pd.DataFrame) -> pd.DataFrame:
    """Calcula promedio, total y porcentaje de participación de cada categoría de gasto."""
    if df.empty:
        return pd.DataFrame(columns=["categoria", "promedio_usd", "total_usd", "participacion_pct"])

    totales = {cat: float(df[cat].sum()) for cat in CATEGORIAS_GASTO}
    gran_total = sum(totales.values())

    filas = [
        {
            "categoria": NOMBRES_CATEGORIAS_ES[cat],
            "clave": cat,
            "promedio_usd": round(float(df[cat].mean()), 2),
            "total_usd": round(totales[cat], 2),
            "participacion_pct": round((totales[cat] / gran_total) * 100.0, 2) if gran_total > 0 else 0.0,
        }
        for cat in CATEGORIAS_GASTO
    ]
    return pd.DataFrame(filas).sort_values(by="total_usd", ascending=False).reset_index(drop=True)
