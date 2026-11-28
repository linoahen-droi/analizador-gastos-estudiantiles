"""Generación de gráficos estadísticos con un sistema visual profesional.

Define una paleta corporativa consistente (azul/índigo + acentos semánticos),
tipografía, rejillas suaves y fondos limpios. Las mismas guías se usan en
Matplotlib y en la plataforma web para que el producto se vea unificado.
"""

from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from src.analisis.estadisticas_np import proyectar_ahorro_compuesto


# Paleta corporativa del proyecto
AZUL = "#1D4ED8"
AZUL_CLARO = "#60A5FA"
CIAN = "#0891B2"
VERDE = "#16A34A"
AMARILLO = "#F59E0B"
ROJO = "#DC2626"
GRIS_TEXTO = "#0F172A"
GRIS_SUAVE = "#E2E8F0"
FONDO = "#F8FAFC"

plt.rcParams.update(
    {
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
        "text.color": GRIS_TEXTO,
        "axes.labelcolor": GRIS_TEXTO,
        "xtick.color": "#475569",
        "ytick.color": "#475569",
        "axes.edgecolor": GRIS_SUAVE,
        "axes.titleweight": "bold",
        "axes.titlesize": 13,
        "axes.labelsize": 10,
        "font.family": "DejaVu Sans",
        "font.size": 9,
        "grid.color": GRIS_SUAVE,
        "grid.linestyle": "--",
        "grid.alpha": 0.7,
    }
)

COLORES_ESTADO: dict[str, str] = {
    "SALUDABLE": VERDE,
    "ESTABLE": AZUL,
    "EN RIESGO": AMARILLO,
    "CRÍTICO": ROJO,
}


def _estilizar_ejes(ax: plt.Axes, horizontal: bool = False) -> None:
    """Aplica el acabado visual profesional a un eje (sin espinas superiores)."""
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(GRIS_SUAVE)
    ax.spines["bottom"].set_color(GRIS_SUAVE)
    if horizontal:
        ax.grid(axis="x", linestyle="--", alpha=0.5, color=GRIS_SUAVE)
    else:
        ax.grid(axis="y", linestyle="--", alpha=0.5, color=GRIS_SUAVE)


def generar_todos_los_graficos(
    df_enriquecido: pd.DataFrame,
    tabla_categorias: pd.DataFrame,
    resumen_carrera: pd.DataFrame,
    carpeta_salida: str | Path = "output/graficos",
) -> list[Path]:
    """Genera los 4 gráficos profesionales del proyecto y devuelve sus rutas."""
    if df_enriquecido.empty:
        return []

    destino = Path(carpeta_salida)
    destino.mkdir(parents=True, exist_ok=True)
    rutas: list[Path] = []

    # 1. Gasto promedio por categoría
    fig, ax = plt.subplots(figsize=(9, 5.2))
    datos_cat = tabla_categorias.sort_values(by="promedio_usd", ascending=True)
    barras = ax.barh(
        datos_cat["categoria"],
        datos_cat["promedio_usd"],
        color=AZUL,
        height=0.62,
        edgecolor="none",
    )
    ax.set_title("Gasto mensual promedio por categoría", pad=14)
    ax.set_xlabel("Promedio mensual (USD)")
    ax.set_facecolor(FONDO)
    for barra in barras:
        ancho = barra.get_width()
        ax.text(
            ancho + max(ancho * 0.01, 2),
            barra.get_y() + barra.get_height() / 2,
            f"${ancho:,.0f}",
            va="center",
            fontsize=8,
            color="#334155",
        )
    _estilizar_ejes(ax, horizontal=True)
    fig.tight_layout()
    ruta_1 = destino / "01_gasto_promedio_categoria.png"
    fig.savefig(ruta_1, dpi=170, bbox_inches="tight")
    plt.close(fig)
    rutas.append(ruta_1)

    # 2. Ingreso vs Gasto vs Ahorro promedio por carrera
    if not resumen_carrera.empty:
        fig, ax = plt.subplots(figsize=(10, 5.2))
        x = range(len(resumen_carrera))
        ancho_barra = 0.26
        ax.bar([i - ancho_barra for i in x], resumen_carrera["ingreso_promedio"], width=ancho_barra, label="Ingreso promedio", color=VERDE, edgecolor="none")
        ax.bar(list(x), resumen_carrera["gasto_promedio"], width=ancho_barra, label="Gasto promedio", color=AMARILLO, edgecolor="none")
        ax.bar([i + ancho_barra for i in x], resumen_carrera["ahorro_promedio"], width=ancho_barra, label="Ahorro neto", color=AZUL, edgecolor="none")
        ax.set_xticks(list(x))
        ax.set_xticklabels(resumen_carrera["major"], rotation=18, ha="right")
        ax.set_ylabel("Monto mensual (USD)")
        ax.set_title("Comparativa financiera promedio por carrera", pad=14)
        ax.axhline(0, color="#94A3B8", linewidth=1)
        ax.set_facecolor(FONDO)
        ax.legend(frameon=False, ncol=3, loc="upper right")
        _estilizar_ejes(ax)
        fig.tight_layout()
        ruta_2 = destino / "02_comparativa_por_carrera.png"
        fig.savefig(ruta_2, dpi=170, bbox_inches="tight")
        plt.close(fig)
        rutas.append(ruta_2)

    # 3. Dispersión Ingreso vs Gasto por estado financiero
    fig, ax = plt.subplots(figsize=(8.5, 6))
    for estado, color in COLORES_ESTADO.items():
        sub = df_enriquecido[df_enriquecido["estado_financiero"] == estado]
        if not sub.empty:
            ax.scatter(
                sub["ingreso_total"],
                sub["gasto_mensual"],
                label=f"{estado} ({len(sub)})",
                color=color,
                alpha=0.85,
                edgecolors="white",
                linewidths=0.6,
                s=62,
            )
    max_val = float(max(df_enriquecido["ingreso_total"].max(), df_enriquecido["gasto_mensual"].max(), 100.0))
    ax.plot([0, max_val], [0, max_val], linestyle="--", color="#64748B", linewidth=1.4, label="Equilibrio (gasto = ingreso)")
    ax.set_xlabel("Ingreso total mensual (USD)")
    ax.set_ylabel("Gasto operativo mensual (USD)")
    ax.set_title("Relación ingreso vs gasto por salud financiera", pad=14)
    ax.set_facecolor(FONDO)
    ax.legend(frameon=False, loc="upper left")
    _estilizar_ejes(ax)
    fig.tight_layout()
    ruta_3 = destino / "03_ingreso_vs_gasto_salud.png"
    fig.savefig(ruta_3, dpi=170, bbox_inches="tight")
    plt.close(fig)
    rutas.append(ruta_3)

    # 4. Distribución de salud + Proyección de ahorro
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5.2))
    conteo = df_enriquecido["estado_financiero"].value_counts()
    colores = [COLORES_ESTADO.get(est, "#64748B") for est in conteo.index]
    ax1.pie(
        conteo.values,
        labels=conteo.index,
        autopct="%1.1f%%",
        colors=colores,
        startangle=140,
        wedgeprops={"edgecolor": "white", "linewidth": 2},
        textprops={"fontsize": 9},
    )
    ax1.set_title("Distribución de salud financiera", pad=14)

    ahorro_prom = float(df_enriquecido["ahorro_neto"].mean())
    cuota_base = ahorro_prom if ahorro_prom > 0 else 150.0
    etiqueta_base = "Ahorro prom. mensual" if ahorro_prom > 0 else "Meta sugerida ($150/mes)"
    proy = proyectar_ahorro_compuesto(cuota_base, meses=12, tasa_anual=0.05)
    ax2.plot(proy["meses"], proy["sin_interes"], marker="o", markersize=4, linewidth=2, color=AZUL_CLARO, linestyle="--", label=f"Sin interés ({etiqueta_base})")
    ax2.plot(proy["meses"], proy["con_interes"], marker="s", markersize=4, linewidth=2.5, color=VERDE, label="Con interés 5% anual")
    ax2.fill_between(proy["meses"], proy["sin_interes"], proy["con_interes"], color=VERDE, alpha=0.10)
    ax2.set_title("Proyección de ahorro acumulado (12 meses)", pad=14)
    ax2.set_xlabel("Mes")
    ax2.set_ylabel("Acumulado (USD)")
    ax2.set_facecolor(FONDO)
    ax2.legend(frameon=False)
    _estilizar_ejes(ax2)
    fig.tight_layout()
    ruta_4 = destino / "04_salud_y_proyeccion_ahorro.png"
    fig.savefig(ruta_4, dpi=170, bbox_inches="tight")
    plt.close(fig)
    rutas.append(ruta_4)

    return rutas
