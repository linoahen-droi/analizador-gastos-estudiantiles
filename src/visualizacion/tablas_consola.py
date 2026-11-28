"""Presentación de tablas, métricas y exportación de reportes textuales."""

from __future__ import annotations

from pathlib import Path
import pandas as pd

from src.analisis.recomendador_inteligente import InformeCohorte, perfiles_a_dataframe
from src.datos.cargador import ReporteCarga
from src.modelos.estudiante import DiagnosticoFinanciero, Estudiante


def imprimir_titulo(texto: str) -> None:
    """Imprime un encabezado legible en consola."""
    linea = "=" * 78
    print(f"\n{linea}\n{texto}\n{linea}")


def formatear_reporte_carga(reporte: ReporteCarga) -> str:
    """Construye el texto resumen de validación y limpieza del dataset."""
    lineas = [
        f"Archivo analizado          : {reporte.ruta_archivo}",
        f"Registros leídos / válidos : {reporte.registros_totales} / {reporte.registros_validos}",
        f"Valores nulos corregidos   : {reporte.valores_nulos_corregidos}",
        f"Valores negativos ajustados: {reporte.valores_negativos_corregidos}",
    ]
    if reporte.columnas_faltantes_agregadas:
        lineas.append(
            f"Columnas completadas       : {', '.join(reporte.columnas_faltantes_agregadas)}"
        )
    return "\n".join(lineas)


def formatear_metricas_numpy(metricas: dict[str, float]) -> str:
    """Formatea métricas estadísticas calculadas con NumPy."""
    return (
        f"Estudiantes evaluados      : {int(metricas['n'])}\n"
        f"Ingreso mensual (media/med): ${metricas['ingreso_media']:.2f} / ${metricas['ingreso_mediana']:.2f}\n"
        f"Gasto mensual (media ± std): ${metricas['gasto_media']:.2f} ± ${metricas['gasto_std']:.2f}\n"
        f"Ahorro neto (media / med)  : ${metricas['ahorro_media']:.2f} / ${metricas['ahorro_mediana']:.2f}\n"
        f"Percentiles ahorro (P25/75/90): ${metricas['ahorro_p25']:.2f} | "
        f"${metricas['ahorro_p75']:.2f} | ${metricas['ahorro_p90']:.2f}\n"
        f"Estudiantes en déficit     : {metricas['pct_deficit']:.2f}%\n"
        f"Correlación ingreso-ahorro : {metricas['correlacion_ingreso_ahorro']:.3f}"
    )


def formatear_diagnostico(estudiante: Estudiante, diagnostico: DiagnosticoFinanciero) -> str:
    """Formatea la ficha financiera y recomendaciones lógicas de un estudiante."""
    cat_top, monto_top = estudiante.categoria_mayor_gasto()
    encabezado = [
        f"Estudiante #{estudiante.id_estudiante} | {estudiante.carrera} ({estudiante.anio_estudio}) | Edad: {estudiante.edad}",
        f"Método de pago: {estudiante.metodo_pago} | Estado de salud: [{diagnostico.estado_salud}]",
        f"Ingreso total: ${estudiante.ingreso_total:.2f} | Gasto mensual: ${estudiante.gasto_mensual:.2f} | "
        f"Ahorro neto: ${estudiante.ahorro_neto:.2f} ({diagnostico.tasa_ahorro_pct:.2f}%)",
        f"Distribución -> Esenciales: {diagnostico.pct_esenciales:.1f}% | "
        f"Discrecionales: {diagnostico.pct_discrecionales:.1f}% | Mayor gasto: {cat_top} (${monto_top:.2f})",
        "Recomendaciones inferidas:",
    ]
    for rec in diagnostico.recomendaciones:
        ahorro_txt = f" (Ahorro est.: ${rec.ahorro_potencial:.2f}/mes)" if rec.ahorro_potencial > 0 else ""
        encabezado.append(f"  - [{rec.prioridad}][{rec.codigo}] {rec.regla}: {rec.mensaje}{ahorro_txt}")
    return "\n".join(encabezado)


def exportar_reportes(
    df_enriquecido: pd.DataFrame,
    resumen_carrera: pd.DataFrame,
    tabla_categorias: pd.DataFrame,
    diagnosticos: list[DiagnosticoFinanciero],
    metricas_np: dict[str, float],
    resumen_funcional: dict[str, float],
    carpeta_salida: str | Path = "output/reportes",
    informe_riesgo: InformeCohorte | None = None,
) -> list[Path]:
    """Exporta tablas procesadas, diagnósticos y resumen ejecutivo a disco."""
    destino = Path(carpeta_salida)
    destino.mkdir(parents=True, exist_ok=True)

    ruta_df = destino / "dataset_enriquecido.csv"
    df_enriquecido.to_csv(ruta_df, index=False, encoding="utf-8")

    filas_diag = [
        {
            "id_estudiante": d.id_estudiante,
            "estado_salud": d.estado_salud,
            "tasa_ahorro_pct": d.tasa_ahorro_pct,
            "pct_esenciales": d.pct_esenciales,
            "pct_discrecionales": d.pct_discrecionales,
            "codigo_regla": rec.codigo,
            "prioridad": rec.prioridad,
            "regla": rec.regla,
            "recomendacion": rec.mensaje,
            "ahorro_potencial_usd": rec.ahorro_potencial,
        }
        for d in diagnosticos
        for rec in d.recomendaciones
    ]
    ruta_diag = destino / "diagnosticos_recomendaciones.csv"
    pd.DataFrame(filas_diag).to_csv(ruta_diag, index=False, encoding="utf-8")

    rutas: list[Path] = [ruta_df, ruta_diag]
    if informe_riesgo is not None:
        ruta_riesgo = destino / "perfiles_riesgo.csv"
        perfiles_a_dataframe(informe_riesgo.perfiles).to_csv(ruta_riesgo, index=False, encoding="utf-8")
        rutas.append(ruta_riesgo)

    ruta_txt = destino / "resumen_ejecutivo.txt"
    contenido = [
        "REPORTE EJECUTIVO - ANALIZADOR DE GASTOS ESTUDIANTILES Y AHORRO",
        "=" * 70,
        "",
        "1. MÉTRICAS ESTADÍSTICAS (NUMPY)",
        formatear_metricas_numpy(metricas_np),
        "",
        "2. ACUMULADOS GLOBALES (PARADIGMA FUNCIONAL - REDUCE)",
        f"Ingresos totales : ${resumen_funcional['ingresos_totales']:.2f}",
        f"Gastos totales   : ${resumen_funcional['gastos_totales']:.2f}",
        f"Ahorro neto total: ${resumen_funcional['ahorro_neto_total']:.2f}",
        f"Casos en déficit : {resumen_funcional['estudiantes_en_deficit']}",
        "",
        "3. GASTO PROMEDIO POR CATEGORÍA (PANDAS)",
        tabla_categorias.to_string(index=False),
        "",
        "4. RESUMEN POR CARRERA UNIVERSITARIA (PANDAS)",
        resumen_carrera.to_string(index=False),
    ]
    if informe_riesgo is not None:
        contenido += [
            "",
            "5. ANALÍTICA INTELIGENTE DE RIESGO",
            f"Riesgo promedio: {informe_riesgo.riesgo_promedio:.1f}/100",
            f"Distribución: {informe_riesgo.distribucion_riesgo}",
            f"Ahorro potencial mensual: ${informe_riesgo.ahorro_potencial_total:.2f}",
            "",
            *informe_riesgo.recomendaciones_globales(),
        ]
    ruta_txt.write_text("\n".join(contenido), encoding="utf-8")
    rutas.append(ruta_txt)

    return rutas
