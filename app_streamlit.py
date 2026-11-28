r"""Plataforma web interactiva del Analizador de Gastos Estudiantiles y Ahorro.

Ejecutar desde Visual Studio Code:
    .\.venv\Scripts\python.exe -m streamlit run app_streamlit.py

La aplicación reutiliza todo el núcleo del proyecto (POO, paradigma funcional,
motor lógico, Pandas, NumPy y el motor de recomendaciones inteligente) y lo
expone como un dashboard con filtros, diagnósticos y simulación en tiempo real.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from main import RUTA_DATASET_DEFECTO, inicializar_datos
from src.analisis.estadisticas_np import calcular_metricas_numpy, proyectar_ahorro_compuesto
from src.analisis.procesador_pd import filtrar_dataframe, resumen_por_carrera, tabla_gastos_por_categoria
from src.datos.cargador import generar_dataset_ejemplo
from src.paradigmas.funcional import calcular_resumen_reduce
from src.paradigmas.logico import MotorInferenciaFinanciera
from src.visualizacion.graficos import generar_todos_los_graficos
from src.visualizacion.tablas_consola import formatear_diagnostico
from src.utils.logging_config import configurar_logging


configurar_logging()
st.set_page_config(
    page_title="Analizador de Gastos Estudiantiles",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

COLORES_ESTADO = {
    "SALUDABLE": "#2e7d32",
    "ESTABLE": "#1976d2",
    "EN RIESGO": "#f57c00",
    "CRÍTICO": "#c62828",
}


def _cargar_en_sesion(ruta: str, regenerar: bool) -> None:
    """Carga (o regenera) el dataset y guarda los objetos en session_state."""
    ruta_csv = Path(ruta)
    if regenerar or not ruta_csv.exists():
        generar_dataset_ejemplo(ruta_csv, cantidad=120, semilla=42)
    datos = inicializar_datos(ruta_csv)
    (
        st.session_state["df"],
        st.session_state["portafolio"],
        st.session_state["reporte_carga"],
        st.session_state["motor"],
        st.session_state["diagnosticos"],
        st.session_state["informe"],
    ) = datos
    st.session_state["ruta_activa"] = str(ruta_csv)
    st.success(f"Dataset cargado correctamente: {ruta_csv}")


def _inicializar_sesion() -> None:
    """Carga inicial solo la primera vez que se abre la aplicación."""
    if "df" not in st.session_state:
        _cargar_en_sesion(str(RUTA_DATASET_DEFECTO), regenerar=False)


def _grafico_distribucion(df: pd.DataFrame) -> plt.Figure:
    """Construye un gráfico de pastel de salud financiera."""
    conteo = df["estado_financiero"].value_counts()
    colores = [COLORES_ESTADO.get(estado, "#607d8b") for estado in conteo.index]
    fig, ax = plt.subplots(figsize=(5, 4))
    ax.pie(conteo.values, labels=conteo.index, autopct="%1.1f%%", colors=colores, startangle=140)
    ax.set_title("Distribución de salud financiera")
    fig.tight_layout()
    return fig


def _grafico_riesgo(informe) -> plt.Figure:
    """Construye un gráfico de barras del puntaje de riesgo por nivel."""
    niveles = ["BAJO", "MODERADO", "ALTO", "CRÍTICO"]
    valores = [informe.distribucion_riesgo.get(n, 0) for n in niveles]
    colores = ["#2e7d32", "#1976d2", "#f57c00", "#c62828"]
    fig, ax = plt.subplots(figsize=(5, 4))
    ax.bar(niveles, valores, color=colores)
    ax.set_title("Estudiantes por nivel de riesgo")
    ax.set_ylabel("Cantidad")
    for indice, valor in enumerate(valores):
        ax.text(indice, valor + 0.4, str(valor), ha="center", fontsize=9)
    fig.tight_layout()
    return fig


def main() -> None:
    """Punto de entrada de la aplicación Streamlit."""
    _inicializar_sesion()

    df: pd.DataFrame = st.session_state["df"]
    portafolio = st.session_state["portafolio"]
    motor: MotorInferenciaFinanciera = st.session_state["motor"]
    informe = st.session_state["informe"]

    st.sidebar.title("⚙️ Configuración")
    ruta = st.sidebar.text_input("Ruta del CSV", value=st.session_state.get("ruta_activa", str(RUTA_DATASET_DEFECTO)))
    if st.sidebar.button("🔄 Cargar / actualizar datos", width="stretch"):
        _cargar_en_sesion(ruta, regenerar=False)
        st.rerun()
    if st.sidebar.button("🎲 Generar dataset de ejemplo", width="stretch"):
        _cargar_en_sesion(ruta, regenerar=True)
        st.rerun()

    st.sidebar.markdown("---")
    st.sidebar.subheader("Filtros")
    carreras = sorted(df["major"].unique().tolist()) if not df.empty else []
    anios = sorted(df["year_in_school"].unique().tolist()) if not df.empty else []
    carreras_sel = st.sidebar.multiselect("Carrera", carreras, default=carreras)
    anios_sel = st.sidebar.multiselect("Año académico", anios, default=anios)
    estados_sel = st.sidebar.multiselect(
        "Estado financiero",
        list(COLORES_ESTADO.keys()),
        default=list(COLORES_ESTADO.keys()),
    )
    solo_deficit = st.sidebar.checkbox("Solo estudiantes en déficit", value=False)

    df_filtrado = filtrar_dataframe(df)
    if carreras_sel:
        df_filtrado = df_filtrado[df_filtrado["major"].isin(carreras_sel)]
    if anios_sel:
        df_filtrado = df_filtrado[df_filtrado["year_in_school"].isin(anios_sel)]
    if estados_sel:
        df_filtrado = df_filtrado[df_filtrado["estado_financiero"].isin(estados_sel)]
    if solo_deficit:
        df_filtrado = df_filtrado[df_filtrado["ahorro_neto"] < 0]
    ids_visibles = set(df_filtrado["id_estudiante"]) if "id_estudiante" in df_filtrado else None

    st.title("🎓 Analizador de Gastos Estudiantiles y Ahorro")
    reporte = st.session_state["reporte_carga"]
    st.caption(
        f"Fuente: {reporte.ruta_archivo} | Registros: {reporte.registros_validos} | "
        f"Nulos corregidos: {reporte.valores_nulos_corregidos} | "
        f"Negativos ajustados: {reporte.valores_negativos_corregidos}"
    )

    metricas = calcular_metricas_numpy(df_filtrado)
    resumen_funcional = calcular_resumen_reduce(portafolio.estudiantes)
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Estudiantes", metricas["n"])
    col2.metric("Ingreso promedio", f"${metricas['ingreso_media']:.2f}")
    col3.metric("Ahorro promedio", f"${metricas['ahorro_media']:.2f}")
    col4.metric("% en déficit", f"{metricas['pct_deficit']:.1f}%")
    col5.metric("Riesgo promedio", f"{informe.riesgo_promedio:.1f}/100")

    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(
        [
            "📊 Resumen ejecutivo",
            "📋 Datos y filtros",
            "🧠 Diagnósticos lógicos",
            "💡 Analítica inteligente",
            "📈 Simulador de ahorro",
            "🖼️ Gráficos",
        ]
    )

    with tab1:
        st.subheader("Indicadores generales")
        st.write(
            f"**Ingreso total acumulado:** ${resumen_funcional['ingresos_totales']:.2f} | "
            f"**Gasto total:** ${resumen_funcional['gastos_totales']:.2f} | "
            f"**Ahorro neto global:** ${resumen_funcional['ahorro_neto_total']:.2f}"
        )
        col_a, col_b = st.columns(2)
        with col_a:
            st.pyplot(_grafico_distribucion(df_filtrado))
        with col_b:
            st.pyplot(_grafico_riesgo(informe))
        st.subheader("Gasto promedio por categoría")
        tabla_cat = tabla_gastos_por_categoria(df_filtrado)
        st.bar_chart(tabla_cat.set_index("categoria")["promedio_usd"])
        st.subheader("Conclusiones del sistema")
        for conclusion in informe.recomendaciones_globales():
            st.write(f"- {conclusion}")

    with tab2:
        st.subheader("Dataset enriquecido (filtrado)")
        st.dataframe(df_filtrado, width="stretch", height=420)
        st.download_button(
            "⬇️ Descargar filtro actual (CSV)",
            data=df_filtrado.to_csv(index=False).encode("utf-8"),
            file_name="filtro_actual.csv",
            mime="text/csv",
        )
        st.subheader("Resumen por carrera")
        st.dataframe(resumen_por_carrera(df_filtrado), width="stretch")

    with tab3:
        st.subheader("Diagnóstico basado en reglas lógicas (R01–R08)")
        ids = sorted([int(i) for i in df["id_estudiante"].unique()]) if not df.empty else []
        if ids:
            id_sel = st.selectbox("Seleccione un estudiante por ID", ids)
            est = portafolio.buscar_por_id(id_sel)
            if est:
                diagnostico = motor.diagnosticar(est)
                st.text(formatear_diagnostico(est, diagnostico))
                st.subheader("Recomendaciones")
                for rec in diagnostico.recomendaciones:
                    with st.expander(f"[{rec.prioridad}] {rec.codigo} — {rec.regla}"):
                        st.write(rec.mensaje)
                        if rec.ahorro_potencial > 0:
                            st.metric("Ahorro potencial estimado", f"${rec.ahorro_potencial:.2f}/mes")
        else:
            st.info("No hay estudiantes cargados.")

    with tab4:
        st.subheader("Perfiles de riesgo y planes de acción")
        perfiles_ordenados = sorted(informe.perfiles, key=lambda p: p.puntaje_riesgo, reverse=True)
        if ids_visibles is not None:
            perfiles_ordenados = [p for p in perfiles_ordenados if p.id_estudiante in ids_visibles]
        if perfiles_ordenados:
            perfil_sel = st.selectbox(
                "Estudiante (ordenado por riesgo)",
                perfiles_ordenados,
                format_func=lambda p: p.resumen(),
            )
            col_x, col_y, col_z = st.columns(3)
            col_x.metric("Puntaje de riesgo", f"{perfil_sel.puntaje_riesgo:.1f}/100")
            col_y.metric("Meta de ahorro", f"${perfil_sel.meta_ahorro_mensual:.2f}/mes")
            col_z.metric("Fondo de emergencia", f"${perfil_sel.fondo_emergencia_objetivo:.2f}")
            st.caption(f"Tiempo estimado para el fondo: {perfil_sel.meses_para_fondo} meses")
            st.write("**Factores de riesgo:**", perfil_sel.factores)
            st.subheader("Plan de acción priorizado")
            for accion in perfil_sel.plan_accion:
                with st.expander(
                    f"{accion.orden}. {accion.titulo} — ${accion.impacto_usd_mensual:.2f}/mes "
                    f"(esfuerzo {accion.esfuerzo})"
                ):
                    st.write(accion.descripcion)
            if perfil_sel.anomalias:
                st.subheader("Anomalías detectadas")
                st.dataframe(
                    pd.DataFrame(
                        [
                            {
                                "categoría": a.categoria_legible,
                                "monto": a.monto,
                                "esperado": a.esperado,
                                "desviación (%)": a.desviacion_pct,
                                "tipo": a.tipo,
                            }
                            for a in perfil_sel.anomalias
                        ]
                    ),
                    width="stretch",
                )
            else:
                st.info("No se detectaron gastos atípicos para este estudiante.")
        else:
            st.info("No hay perfiles que coincidan con los filtros actuales.")

    with tab5:
        st.subheader("Simulador de ahorro compuesto (NumPy)")
        col_i, col_j, col_k = st.columns(3)
        cuota = col_i.number_input("Aporte mensual (USD)", min_value=0.0, value=150.0, step=25.0)
        meses = col_j.slider("Meses", min_value=1, max_value=60, value=12)
        tasa = col_k.slider("Tasa anual (%)", min_value=0.0, max_value=20.0, value=5.0, step=0.5) / 100.0
        proy = proyectar_ahorro_compuesto(cuota, meses=meses, tasa_anual=tasa)
        if proy["meses"]:
            serie = pd.DataFrame(
                {"Sin interés": proy["sin_interes"], "Con interés": proy["con_interes"]},
                index=proy["meses"],
            )
            st.line_chart(serie)
            st.metric("Acumulado final con interés", f"${proy['con_interes'][-1]:.2f}")
            st.metric("Ganancia por intereses", f"${proy['ganancia_intereses']:.2f}")
        else:
            st.info("Ingrese un aporte mensual mayor a cero.")

    with tab6:
        st.subheader("Visualizaciones generadas con Matplotlib")
        tabla_cat_global = tabla_gastos_por_categoria(df)
        res_carrera_global = resumen_por_carrera(df)
        rutas = generar_todos_los_graficos(df, tabla_cat_global, res_carrera_global)
        if not rutas:
            st.info("No hay datos para generar gráficos.")
        for ruta_grafico in rutas:
            st.image(str(ruta_grafico), caption=ruta_grafico.name, width="stretch")

    st.sidebar.markdown("---")
    st.sidebar.caption("Proyecto final — Python multiparadigma · Pandas · NumPy · Matplotlib · Streamlit")


if __name__ == "__main__":
    main()
