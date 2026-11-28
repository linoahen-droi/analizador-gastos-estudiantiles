"""Generación de gráficos estadísticos con Matplotlib para interpretar el problema."""

from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from src.analisis.estadisticas_np import proyectar_ahorro_compuesto


COLORES_ESTADO: dict[str, str] = {
    "SALUDABLE": "#2e7d32",
    "ESTABLE": "#1976d2",
    "EN RIESGO": "#f57c00",
    "CRÍTICO": "#c62828",
}


def generar_todos_los_graficos(
    df_enriquecido: pd.DataFrame,
    tabla_categorias: pd.DataFrame,
    resumen_carrera: pd.DataFrame,
    carpeta_salida: str | Path = "output/graficos",
) -> list[Path]:
    """Genera los 4 gráficos principales del proyecto y devuelve sus rutas."""
    if df_enriquecido.empty:
        return []

    destino = Path(carpeta_salida)
    destino.mkdir(parents=True, exist_ok=True)
    rutas: list[Path] = []

    # 1. Gasto promedio por categoría
    fig, ax = plt.subplots(figsize=(9, 5))
    datos_cat = tabla_categorias.sort_values(by="promedio_usd", ascending=True)
    barras = ax.barh(datos_cat["categoria"], datos_cat["promedio_usd"], color="#2b6cb0")
    ax.set_title("Gasto Mensual Promedio por Categoría (USD)")
    ax.set_xlabel("Promedio mensual (USD)")
    for barra in barras:
        ancho = barra.get_width()
        ax.text(ancho + 4, barra.get_y() + barra.get_height() / 2, f"${ancho:.1f}", va="center", fontsize=8)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    fig.tight_layout()
    ruta_1 = destino / "01_gasto_promedio_categoria.png"
    fig.savefig(ruta_1, dpi=150)
    plt.close(fig)
    rutas.append(ruta_1)

    # 2. Ingreso vs Gasto vs Ahorro promedio por carrera
    if not resumen_carrera.empty:
        fig, ax = plt.subplots(figsize=(10, 5))
        x = range(len(resumen_carrera))
        ancho_barra = 0.27
        ax.bar([i - ancho_barra for i in x], resumen_carrera["ingreso_promedio"], width=ancho_barra, label="Ingreso Promedio", color="#2e7d32")
        ax.bar(list(x), resumen_carrera["gasto_promedio"], width=ancho_barra, label="Gasto Promedio", color="#e65100")
        ax.bar([i + ancho_barra for i in x], resumen_carrera["ahorro_promedio"], width=ancho_barra, label="Ahorro Neto", color="#1565c0")
        ax.set_xticks(list(x))
        ax.set_xticklabels(resumen_carrera["major"], rotation=15, ha="right")
        ax.set_ylabel("Monto mensual (USD)")
        ax.set_title("Comparativa Financiera Promedio por Carrera")
        ax.axhline(0, color="black", linewidth=0.8)
        ax.legend()
        ax.grid(axis="y", linestyle="--", alpha=0.4)
        fig.tight_layout()
        ruta_2 = destino / "02_comparativa_por_carrera.png"
        fig.savefig(ruta_2, dpi=150)
        plt.close(fig)
        rutas.append(ruta_2)

    # 3. Dispersión Ingreso total vs Gasto mensual con línea de equilibrio
    fig, ax = plt.subplots(figsize=(8, 6))
    for estado, color in COLORES_ESTADO.items():
        sub = df_enriquecido[df_enriquecido["estado_financiero"] == estado]
        if not sub.empty:
            ax.scatter(
                sub["ingreso_total"],
                sub["gasto_mensual"],
                label=f"{estado} ({len(sub)})",
                color=color,
                alpha=0.8,
                edgecolors="white",
                s=55,
            )
    max_val = float(max(df_enriquecido["ingreso_total"].max(), df_enriquecido["gasto_mensual"].max(), 100.0))
    ax.plot([0, max_val], [0, max_val], linestyle="--", color="#424242", label="Punto de equilibrio (Gasto = Ingreso)")
    ax.set_xlabel("Ingreso total mensual (USD)")
    ax.set_ylabel("Gasto operativo mensual (USD)")
    ax.set_title("Relación Ingreso vs Gasto por Estado Financiero")
    ax.legend()
    ax.grid(True, linestyle="--", alpha=0.35)
    fig.tight_layout()
    ruta_3 = destino / "03_ingreso_vs_gasto_salud.png"
    fig.savefig(ruta_3, dpi=150)
    plt.close(fig)
    rutas.append(ruta_3)

    # 4. Panel de Distribución de Salud + Proyección de Ahorro a 12 meses
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    conteo = df_enriquecido["estado_financiero"].value_counts()
    colores = [COLORES_ESTADO.get(est, "#607d8b") for est in conteo.index]
    ax1.pie(conteo.values, labels=conteo.index, autopct="%1.1f%%", colors=colores, startangle=140)
    ax1.set_title("Distribución de Salud Financiera")

    ahorro_prom = float(df_enriquecido["ahorro_neto"].mean())
    cuota_base = ahorro_prom if ahorro_prom > 0 else 150.0
    etiqueta_base = "Ahorro prom. mensual" if ahorro_prom > 0 else "Meta sugerida ($150/mes)"
    proy = proyectar_ahorro_compuesto(cuota_base, meses=12, tasa_anual=0.05)
    ax2.plot(proy["meses"], proy["sin_interes"], marker="o", linestyle="--", label=f"Sin interés ({etiqueta_base})")
    ax2.plot(proy["meses"], proy["con_interes"], marker="s", color="#2e7d32", label="Con interés 5% anual")
    ax2.set_title("Proyección de Ahorro Acumulado (12 meses)")
    ax2.set_xlabel("Mes")
    ax2.set_ylabel("Acumulado (USD)")
    ax2.legend()
    ax2.grid(True, linestyle="--", alpha=0.4)

    fig.tight_layout()
    ruta_4 = destino / "04_salud_y_proyeccion_ahorro.png"
    fig.savefig(ruta_4, dpi=150)
    plt.close(fig)
    rutas.append(ruta_4)

    return rutas
