r"""Plataforma web profesional del Analizador de Gastos Estudiantiles y Ahorro.

Ejecutar desde Visual Studio Code:
    .\.venv\Scripts\python.exe -m streamlit run app_streamlit.py

Diseño: sistema visual corporativo (hero, KPI cards, gráficos interactivos
con Altair, tableros de riesgo y planes de acción) sobre el mismo núcleo
analítico de la consola y la aplicación de escritorio.
"""

from __future__ import annotations

from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from main import RUTA_DATASET_DEFECTO, inicializar_datos
from src.analisis.estadisticas_np import calcular_metricas_numpy, proyectar_ahorro_compuesto
from src.analisis.procesador_pd import filtrar_dataframe, resumen_por_carrera, tabla_gastos_por_categoria
from src.analisis.recomendador_inteligente import InformeCohorte, PerfilRiesgo
from src.datos.cargador import generar_dataset_ejemplo
from src.paradigmas.funcional import calcular_resumen_reduce
from src.paradigmas.logico import MotorInferenciaFinanciera
from src.visualizacion.graficos import generar_todos_los_graficos
from src.visualizacion.tablas_consola import formatear_diagnostico
from src.utils.logging_config import configurar_logging


configurar_logging()
st.set_page_config(
    page_title="FinSight · Analítica de Gastos Estudiantiles",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------------------------------------------------ paleta
AZUL = "#1D4ED8"
AZUL_CLARO = "#60A5FA"
CIAN = "#0891B2"
VERDE = "#16A34A"
AMARILLO = "#F59E0B"
ROJO = "#DC2626"
NAVY = "#0F172A"
SLATE = "#64748B"
BORDE = "#E2E8F0"

COLORES_ESTADO: dict[str, str] = {
    "SALUDABLE": VERDE,
    "ESTABLE": AZUL,
    "EN RIESGO": AMARILLO,
    "CRÍTICO": ROJO,
}
ESCALA_ESTADO = alt.Scale(
    domain=list(COLORES_ESTADO), range=[COLORES_ESTADO[k] for k in COLORES_ESTADO]
)
COLOR_RIESGO = {
    "BAJO": VERDE,
    "MODERADO": AZUL,
    "ALTO": AMARILLO,
    "CRÍTICO": ROJO,
}
ESCALA_RIESGO = alt.Scale(
    domain=["BAJO", "MODERADO", "ALTO", "CRÍTICO"],
    range=[COLOR_RIESGO[k] for k in ("BAJO", "MODERADO", "ALTO", "CRÍTICO")],
)

ESTILO = f"""
<style>
.stApp {{ background: linear-gradient(180deg, #F8FAFC 0%, #EEF2FF 100%); }}
.block-container {{ padding: 1.4rem 2.4rem 3rem; max-width: 1560px; }}

.hero {{
  background: linear-gradient(120deg, #0F172A 0%, #1D4ED8 62%, #0891B2 100%);
  color: white; padding: 2rem 2.4rem; border-radius: 20px; position: relative;
  overflow: hidden; box-shadow: 0 22px 45px -24px rgba(29,78,216,.75);
}}
.hero::after {{
  content:""; position:absolute; right:-70px; top:-110px; width:300px; height:300px;
  border-radius:50%; background: rgba(255,255,255,.07); border:1px solid rgba(255,255,255,.10);
}}
.hero-badge {{
  display:inline-block; background:rgba(255,255,255,.13); border:1px solid rgba(255,255,255,.25);
  padding:.32rem .85rem; border-radius:99px; font-size:.7rem; font-weight:700;
  letter-spacing:.14em; text-transform:uppercase;
}}
.hero h1 {{ font-size:2.15rem; font-weight:760; letter-spacing:-.035em; margin:.7rem 0 .35rem; }}
.hero h1 span {{ color:#93C5FD; }}
.hero p {{ color:#DBEAFE; max-width:800px; line-height:1.65; margin:.2rem 0 1rem; }}
.hero-tags span {{
  display:inline-block; background:rgba(255,255,255,.10); border:1px solid rgba(255,255,255,.18);
  padding:.28rem .7rem; border-radius:8px; font-size:.72rem; margin-right:.4rem; color:#EFF6FF;
}}

.brand {{ display:flex; align-items:center; gap:.7rem; padding:.6rem .2rem 1rem; }}
.brand-mark {{
  width:38px; height:38px; border-radius:11px; background:linear-gradient(135deg,{AZUL},{CIAN});
  color:white; display:flex; align-items:center; justify-content:center; font-weight:800; font-size:1.1rem;
  box-shadow:0 8px 18px -10px rgba(29,78,216,.8);
}}
.brand strong {{ display:block; font-size:1.05rem; color:{NAVY}; letter-spacing:-.02em; }}
.brand small {{ display:block; font-size:.68rem; color:{SLATE}; letter-spacing:.08em; text-transform:uppercase; }}

.kpi {{
  background:white; border:1px solid {BORDE}; border-left:4px solid var(--accent);
  border-radius:14px; padding:1rem 1.05rem; box-shadow:0 10px 24px -18px rgba(15,23,42,.45);
  height:100%;
}}
.kpi-top {{ display:flex; align-items:center; justify-content:space-between; }}
.kpi-label {{ font-size:.69rem; font-weight:750; letter-spacing:.09em; text-transform:uppercase; color:{SLATE}; }}
.kpi-icon {{
  width:32px; height:32px; border-radius:9px; background:var(--soft); color:var(--accent);
  display:flex; align-items:center; justify-content:center;
}}
.kpi-icon svg {{ width:17px; height:17px; stroke:currentColor; fill:none; stroke-width:2; stroke-linecap:round; stroke-linejoin:round; }}
.kpi-value {{ font-size:1.75rem; font-weight:760; color:{NAVY}; margin-top:.45rem; letter-spacing:-.03em; }}
.kpi-note {{ font-size:.74rem; color:{SLATE}; margin-top:.15rem; }}

.seccion {{ margin:.4rem 0 1rem; }}
.seccion h2 {{ font-size:1.15rem; font-weight:730; color:{NAVY}; margin:0 0 .2rem; letter-spacing:-.02em; }}
.seccion p {{ font-size:.85rem; color:{SLATE}; margin:0; }}

.insight {{
  background:#F8FAFC; border:1px solid {BORDE}; border-left:4px solid var(--accent);
  border-radius:10px; padding:.75rem .95rem; margin-bottom:.55rem; font-size:.88rem; color:#334155;
}}
.pill {{
  display:inline-block; padding:.22rem .6rem; border-radius:99px; font-size:.7rem;
  font-weight:700; letter-spacing:.05em; background:var(--pill-soft); color:var(--pill);
}}
.gauge {{ background:white; border:1px solid {BORDE}; border-radius:14px; padding:1.05rem 1.2rem; }}
.gauge-top {{ display:flex; justify-content:space-between; font-size:.82rem; color:{SLATE}; }}
.gauge-top strong {{ color:{NAVY}; }}
.gauge-track {{ height:9px; background:#E2E8F0; border-radius:99px; margin-top:.7rem; overflow:hidden; }}
.gauge-fill {{ height:100%; border-radius:99px; transition:width .4s ease; }}
.accion {{ background:white; border:1px solid {BORDE}; border-radius:12px; padding:.9rem 1rem; margin-bottom:.6rem; }}
.accion-head {{ display:flex; justify-content:space-between; align-items:center; gap:1rem; }}
.accion-titulo {{ font-weight:700; color:{NAVY}; font-size:.92rem; }}
.accion-impacto {{ font-size:.8rem; font-weight:750; color:{VERDE}; white-space:nowrap; }}
.accion-desc {{ font-size:.82rem; color:{SLATE}; margin-top:.4rem; line-height:1.5; }}
.footer {{ text-align:center; color:{SLATE}; font-size:.75rem; padding:1.6rem 0 .4rem; }}

[data-testid="stMetric"] {{ background:white; border:1px solid {BORDE}; border-radius:12px; padding:.7rem .9rem; }}
.stTabs [data-baseweb="tab-list"] {{ gap:.35rem; background:#EEF2FF; padding:.4rem; border-radius:13px; }}
.stTabs [data-baseweb="tab"] {{ border-radius:9px; padding:.5rem .9rem; font-weight:650; color:#475569; }}
.stTabs [aria-selected="true"] {{ background:white !important; color:{AZUL} !important; box-shadow:0 2px 10px rgba(15,23,42,.08); }}
section[data-testid="stSidebar"] {{ background:linear-gradient(180deg,#F1F5F9,#FFFFFF); border-right:1px solid {BORDE}; }}
</style>
"""

ICONOS = {
    "usuarios": '<svg viewBox="0 0 24 24"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/></svg>',
    "ingreso": '<svg viewBox="0 0 24 24"><line x1="12" y1="1" x2="12" y2="23"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg>',
    "ahorro": '<svg viewBox="0 0 24 24"><polyline points="23 18 13.5 8.5 8.5 13.5 1 6"/><polyline points="17 18 23 18 23 12"/></svg>',
    "alerta": '<svg viewBox="0 0 24 24"><path d="M10.29 3.86 1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>',
    "objetivo": '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/></svg>',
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


def _hero(reporte) -> None:
    """Encabezado corporativo de la plataforma."""
    st.html(
        f"""
        <div class="hero">
          <span class="hero-badge">Proyecto final · Lenguaje de programación</span>
          <h1>FinSight <span>|</span> Analítica de Gastos Estudiantiles</h1>
          <p>Plataforma de inteligencia financiera para detectar déficit, medir el riesgo,
             encontrar gastos atípicos y diseñar planes de ahorro personalizados.</p>
          <div class="hero-tags">
            <span>POO + Funcional + Lógico</span><span>Pandas</span><span>NumPy</span>
            <span>Matplotlib</span><span>Streamlit</span>
          </div>
        </div>
        <div style="margin-top:.55rem; font-size:.78rem; color:{SLATE};">
          Fuente: <strong>{reporte.ruta_archivo}</strong> · {reporte.registros_validos} registros ·
          {reporte.valores_nulos_corregidos} nulos corregidos ·
          {reporte.valores_negativos_corregidos} negativos ajustados
        </div>
        """
    )


def _kpi(label: str, valor: str, nota: str, icono: str, acento: str, suave: str) -> str:
    """Construye una tarjeta KPI con icono SVG y color semántico."""
    return f"""
    <div class="kpi" style="--accent:{acento}; --soft:{suave};">
      <div class="kpi-top">
        <span class="kpi-label">{label}</span>
        <span class="kpi-icon">{ICONOS[icono]}</span>
      </div>
      <div class="kpi-value">{valor}</div>
      <div class="kpi-note">{nota}</div>
    </div>
    """


def _seccion(titulo: str, descripcion: str = "") -> None:
    """Encabezado de sección consistente dentro de cada pestaña."""
    st.html(f'<div class="seccion"><h2>{titulo}</h2><p>{descripcion}</p></div>')


def _pill(texto: str, color: str, suave: str) -> str:
    """Etiqueta de estado con color semántico."""
    return f'<span class="pill" style="--pill:{color}; --pill-soft:{suave}">{texto}</span>'


def _gauge(perfil: PerfilRiesgo) -> str:
    """Barra de riesgo visual para un perfil."""
    color = COLOR_RIESGO[perfil.nivel_riesgo]
    return f"""
    <div class="gauge">
      <div class="gauge-top"><span>Puntaje de riesgo financiero</span>
        <strong>{perfil.puntaje_riesgo:.1f} / 100 · {perfil.nivel_riesgo}</strong></div>
      <div class="gauge-track"><div class="gauge-fill" style="width:{perfil.puntaje_riesgo}%; background:{color};"></div></div>
    </div>
    """


def _grafico_donut(df: pd.DataFrame) -> alt.Chart:
    """Donut interactivo de distribución de salud financiera."""
    conteo = df["estado_financiero"].value_counts().reset_index()
    conteo.columns = ["estado", "cantidad"]
    return (
        alt.Chart(conteo)
        .mark_arc(innerRadius=62, outerRadius=104, stroke="white", strokeWidth=3)
        .encode(
            theta=alt.Theta("cantidad:Q", title=None),
            color=alt.Color("estado:N", scale=ESCALA_ESTADO, legend=alt.Legend(title=None, orient="bottom")),
            tooltip=[
                alt.Tooltip("estado:N", title="Estado"),
                alt.Tooltip("cantidad:Q", title="Estudiantes"),
            ],
        )
        .properties(height=250, title="Salud financiera de la cohorte")
    )


def _grafico_riesgo(informe: InformeCohorte) -> alt.Chart:
    """Barras de estudiantes por nivel de riesgo."""
    niveles = ["BAJO", "MODERADO", "ALTO", "CRÍTICO"]
    datos = pd.DataFrame(
        {"nivel": niveles, "cantidad": [informe.distribucion_riesgo.get(n, 0) for n in niveles]}
    )
    barras = (
        alt.Chart(datos)
        .mark_bar(cornerRadiusTopLeft=5, cornerRadiusTopRight=5)
        .encode(
            x=alt.X("nivel:N", sort=niveles, title=None),
            y=alt.Y("cantidad:Q", title="Estudiantes"),
            color=alt.Color("nivel:N", scale=ESCALA_RIESGO, legend=None),
            tooltip=[
                alt.Tooltip("nivel:N", title="Nivel"),
                alt.Tooltip("cantidad:Q", title="Estudiantes"),
            ],
        )
        .properties(height=250, title="Estudiantes por nivel de riesgo")
    )
    etiquetas = barras.mark_text(align="center", dy=-8, color="#334155").encode(
        text=alt.Text("cantidad:Q")
    )
    return alt.layer(barras, etiquetas)


def _grafico_categorias(tabla: pd.DataFrame) -> alt.LayerChart:
    """Barras horizontales de gasto promedio con etiquetas de valor."""
    base = alt.Chart(tabla).encode(
        x=alt.X("promedio_usd:Q", title="USD / mes"),
        y=alt.Y("categoria:N", sort="-x", title=None),
        tooltip=[
            alt.Tooltip("categoria:N", title="Categoría"),
            alt.Tooltip("promedio_usd:Q", title="Promedio USD", format="$,.2f"),
            alt.Tooltip("participacion_pct:Q", title="Participación %", format=".1f"),
        ],
    )
    barras = base.mark_bar(color=AZUL, cornerRadiusEnd=4, height=18).properties(height=290)
    textos = base.mark_text(align="left", dx=5, color="#475569", fontSize=10).encode(
        text=alt.Text("promedio_usd:Q", format="$,.0f")
    )
    return alt.layer(barras, textos).properties(title="Gasto promedio por categoría")


def _grafico_proyeccion(proy: dict) -> alt.Chart:
    """Curva interactiva de ahorro compuesto."""
    datos = pd.DataFrame(
        {
            "mes": proy["meses"] * 2,
            "serie": ["Sin interés"] * len(proy["meses"]) + ["Con interés 5%"] * len(proy["meses"]),
            "monto": proy["sin_interes"] + proy["con_interes"],
        }
    )
    return (
        alt.Chart(datos)
        .mark_line(point=True, strokeWidth=2.5)
        .encode(
            x=alt.X("mes:O", title="Mes"),
            y=alt.Y("monto:Q", title="Acumulado (USD)", axis=alt.Axis(format="$,.0f")),
            color=alt.Color(
                "serie:N",
                scale=alt.Scale(domain=["Sin interés", "Con interés 5%"], range=[AZUL_CLARO, VERDE]),
                legend=alt.Legend(title=None, orient="bottom"),
            ),
            strokeDash=alt.StrokeDash(
                "serie:N",
                scale=alt.Scale(domain=["Sin interés", "Con interés 5%"], range=[[4, 3], [0, 0]]),
                legend=None,
            ),
            tooltip=[
                alt.Tooltip("mes:O", title="Mes"),
                alt.Tooltip("serie:N", title="Escenario"),
                alt.Tooltip("monto:Q", title="Acumulado", format="$,.2f"),
            ],
        )
        .properties(height=320, title="Proyección de ahorro acumulado")
    )


def _grafico_dispersion(df: pd.DataFrame) -> alt.Chart:
    """Dispersión ingreso vs gasto coloreada por estado financiero."""
    return (
        alt.Chart(df)
        .mark_circle(size=75, opacity=0.82, stroke="white", strokeWidth=0.7)
        .encode(
            x=alt.X("ingreso_total:Q", title="Ingreso total (USD)", axis=alt.Axis(format="$,.0f")),
            y=alt.Y("gasto_mensual:Q", title="Gasto mensual (USD)", axis=alt.Axis(format="$,.0f")),
            color=alt.Color("estado_financiero:N", scale=ESCALA_ESTADO, legend=alt.Legend(title="Estado", orient="bottom")),
            tooltip=[
                alt.Tooltip("id_estudiante:Q", title="ID"),
                alt.Tooltip("major:N", title="Carrera"),
                alt.Tooltip("ingreso_total:Q", title="Ingreso", format="$,.2f"),
                alt.Tooltip("gasto_mensual:Q", title="Gasto", format="$,.2f"),
                alt.Tooltip("estado_financiero:N", title="Estado"),
            ],
        )
        .properties(height=320, title="Ingreso vs gasto por salud financiera")
    )


def main() -> None:
    """Punto de entrada de la plataforma web."""
    _inicializar_sesion()
    st.html(ESTILO)

    df: pd.DataFrame = st.session_state["df"]
    portafolio = st.session_state["portafolio"]
    motor: MotorInferenciaFinanciera = st.session_state["motor"]
    informe: InformeCohorte = st.session_state["informe"]
    reporte = st.session_state["reporte_carga"]

    with st.sidebar:
        st.html(
            '<div class="brand"><div class="brand-mark">F</div>'
            '<div><strong>FinSight</strong><small>Student Finance Analytics</small></div></div>'
        )
        st.subheader("Configuración")
        ruta = st.text_input("Ruta del CSV", value=st.session_state.get("ruta_activa", str(RUTA_DATASET_DEFECTO)))
        if st.button("Cargar / actualizar datos", width="stretch"):
            _cargar_en_sesion(ruta, regenerar=False)
            st.rerun()
        if st.button("Generar dataset de ejemplo", width="stretch"):
            _cargar_en_sesion(ruta, regenerar=True)
            st.rerun()

        st.divider()
        st.subheader("Filtros")
        carreras = sorted(df["major"].unique().tolist()) if not df.empty else []
        anios = sorted(df["year_in_school"].unique().tolist()) if not df.empty else []
        carreras_sel = st.multiselect("Carrera", carreras, default=carreras)
        anios_sel = st.multiselect("Año académico", anios, default=anios)
        estados_sel = st.multiselect(
            "Estado financiero", list(COLORES_ESTADO), default=list(COLORES_ESTADO)
        )
        solo_deficit = st.checkbox("Solo estudiantes en déficit", value=False)
        st.caption("Los filtros impactan todas las pestañas analíticas.")
        st.divider()
        st.caption("Python · Pandas · NumPy · Matplotlib · Streamlit")

    df_filtrado = filtrar_dataframe(df)
    if carreras_sel:
        df_filtrado = df_filtrado[df_filtrado["major"].isin(carreras_sel)]
    if anios_sel:
        df_filtrado = df_filtrado[df_filtrado["year_in_school"].isin(anios_sel)]
    if estados_sel:
        df_filtrado = df_filtrado[df_filtrado["estado_financiero"].isin(estados_sel)]
    if solo_deficit:
        df_filtrado = df_filtrado[df_filtrado["ahorro_neto"] < 0]
    ids_visibles = set(df_filtrado["id_estudiante"]) if not df_filtrado.empty else set()

    _hero(reporte)

    metricas = calcular_metricas_numpy(df_filtrado)
    resumen_funcional = calcular_resumen_reduce(portafolio.estudiantes)
    kpis = st.columns(5)
    contenidos = [
        ("Estudiantes", str(metricas["n"]), "Registros analizados", "usuarios", AZUL, "#EFF6FF"),
        ("Ingreso promedio", f"${metricas['ingreso_media']:,.0f}", "Incluye ayuda financiera", "ingreso", VERDE, "#DCFCE7"),
        ("Ahorro promedio", f"${metricas['ahorro_media']:,.0f}", "Saldo mensual neto", "ahorro", CIAN, "#ECFEFF"),
        ("% en déficit", f"{metricas['pct_deficit']:.1f}%", "Gastan más de lo que ingresan", "alerta", ROJO, "#FEE2E2"),
        ("Riesgo promedio", f"{informe.riesgo_promedio:.1f}/100", "Índice inteligente", "objetivo", AMARILLO, "#FEF3C7"),
    ]
    for columna, (label, valor, nota, icono, acento, suave) in zip(kpis, contenidos):
        with columna:
            st.html(_kpi(label, valor, nota, icono, acento, suave))

    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(
        [
            " Resumen ejecutivo",
            " Datos y filtros",
            " Diagnósticos lógicos",
            " Analítica inteligente",
            " Simulador de ahorro",
            " Gráficos",
        ]
    )

    with tab1:
        _seccion("Indicadores generales", "Panorama financiero de la cohorte seleccionada")
        st.html(
            f'<div class="insight" style="--accent:{AZUL}">'
            f'<strong>Ingreso total acumulado:</strong> ${resumen_funcional["ingresos_totales"]:,.2f} &nbsp;·&nbsp; '
            f'<strong>Gasto total:</strong> ${resumen_funcional["gastos_totales"]:,.2f} &nbsp;·&nbsp; '
            f'<strong>Ahorro neto global:</strong> ${resumen_funcional["ahorro_neto_total"]:,.2f}</div>'
        )
        col_a, col_b = st.columns(2)
        with col_a:
            st.altair_chart(_grafico_donut(df_filtrado), width="stretch")
        with col_b:
            st.altair_chart(_grafico_riesgo(informe), width="stretch")

        _seccion("Distribución del gasto", "Promedio mensual y participación por categoría")
        tabla_cat = tabla_gastos_por_categoria(df_filtrado)
        st.altair_chart(_grafico_categorias(tabla_cat), width="stretch")

        _seccion("Conclusiones del sistema", "Hallazgos automáticos generados por el motor inteligente")
        for indice, conclusion in enumerate(informe.recomendaciones_globales()):
            acento = [AZUL, CIAN, VERDE, AMARILLO][indice % 4]
            st.html(f'<div class="insight" style="--accent:{acento}">{conclusion}</div>')

    with tab2:
        _seccion("Dataset enriquecido", "Registros procesados con todas las variables derivadas")
        st.dataframe(df_filtrado, width="stretch", height=430)
        st.download_button(
            "Descargar filtro actual (CSV)",
            data=df_filtrado.to_csv(index=False).encode("utf-8"),
            file_name="filtro_actual.csv",
            mime="text/csv",
        )
        _seccion("Resumen por carrera", "Métricas agregadas ordenadas por tasa de ahorro")
        st.dataframe(resumen_por_carrera(df_filtrado), width="stretch")

    with tab3:
        _seccion("Diagnóstico basado en reglas", "Motor lógico R01–R08 sobre la regla 50/30/20")
        ids = sorted(int(i) for i in df["id_estudiante"].unique()) if not df.empty else []
        if ids:
            id_sel = st.selectbox("Seleccione un estudiante por ID", ids)
            est = portafolio.buscar_por_id(id_sel)
            if est:
                diagnostico = motor.diagnosticar(est)
                color = COLORES_ESTADO.get(diagnostico.estado_salud, SLATE)
                suave = color + "1A"
                st.html(
                    f'<div class="insight" style="--accent:{color}">'
                    f'{_pill(diagnostico.estado_salud, color, suave)} &nbsp; '
                    f'<strong>Estudiante #{est.id_estudiante}</strong> · {est.carrera} ({est.anio_estudio})'
                    f'</div>'
                )
                st.code(formatear_diagnostico(est, diagnostico), language="text")
                _seccion("Recomendaciones inferidas", "Reglas activadas para este perfil")
                for rec in diagnostico.recomendaciones:
                    prioridad_color = {"ALTA": ROJO, "MEDIA": AMARILLO, "BAJA": VERDE}.get(rec.prioridad, SLATE)
                    with st.expander(f"{rec.codigo} · {rec.regla}"):
                        st.html(_pill(rec.prioridad, prioridad_color, prioridad_color + "1A"))
                        st.write(rec.mensaje)
                        if rec.ahorro_potencial > 0:
                            st.metric("Ahorro potencial estimado", f"${rec.ahorro_potencial:,.2f}/mes")
        else:
            st.info("No hay estudiantes cargados.")

    with tab4:
        _seccion("Perfiles de riesgo", "Puntaje 0–100, anomalías y planes de acción priorizados")
        perfiles = sorted(informe.perfiles, key=lambda p: p.puntaje_riesgo, reverse=True)
        perfiles = [p for p in perfiles if p.id_estudiante in ids_visibles]
        if perfiles:
            perfil_sel = st.selectbox(
                "Estudiante (ordenado por riesgo)", perfiles, format_func=lambda p: p.resumen()
            )
            st.html(_gauge(perfil_sel))
            color = COLOR_RIESGO[perfil_sel.nivel_riesgo]
            col_x, col_y, col_z = st.columns(3)
            with col_x:
                st.metric("Puntaje de riesgo", f"{perfil_sel.puntaje_riesgo:.1f}/100")
            with col_y:
                st.metric("Meta de ahorro", f"${perfil_sel.meta_ahorro_mensual:,.2f}/mes")
            with col_z:
                st.metric("Fondo de emergencia", f"${perfil_sel.fondo_emergencia_objetivo:,.2f}")
            st.caption(f"Tiempo estimado para conformar el fondo: **{perfil_sel.meses_para_fondo} meses**")
            st.write("**Factores de riesgo:**", perfil_sel.factores)

            _seccion("Plan de acción priorizado", "Ordenado por impacto mensual estimado")
            for accion in perfil_sel.plan_accion:
                esfuerzo_color = {"BAJO": VERDE, "MEDIO": AMARILLO, "ALTO": ROJO}[accion.esfuerzo]
                st.html(
                    f'<div class="accion">'
                    f'<div class="accion-head"><span class="accion-titulo">'
                    f'{accion.orden}. {accion.titulo}</span>'
                    f'<span class="accion-impacto">${accion.impacto_usd_mensual:,.2f}/mes &nbsp; '
                    f'{_pill(accion.esfuerzo, esfuerzo_color, esfuerzo_color + "1A")}</span></div>'
                    f'<div class="accion-desc">{accion.descripcion}</div></div>'
                )
            if perfil_sel.anomalias:
                _seccion("Anomalías detectadas", "Desviaciones atípicas frente a la cohorte")
                st.dataframe(
                    pd.DataFrame(
                        [
                            {
                                "Categoría": a.categoria_legible,
                                "Monto (USD)": a.monto,
                                "Esperado (USD)": a.esperado,
                                "Desviación (%)": a.desviacion_pct,
                                "Tipo": a.tipo,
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
        _seccion("Simulador de ahorro compuesto", "Proyección vectorizada con NumPy")
        col_i, col_j, col_k = st.columns(3)
        with col_i:
            cuota = st.number_input("Aporte mensual (USD)", min_value=0.0, value=150.0, step=25.0)
        with col_j:
            meses = st.slider("Meses", min_value=1, max_value=60, value=12)
        with col_k:
            tasa = st.slider("Tasa anual (%)", min_value=0.0, max_value=20.0, value=5.0, step=0.5) / 100.0
        proy = proyectar_ahorro_compuesto(cuota, meses=meses, tasa_anual=tasa)
        if proy["meses"]:
            st.altair_chart(_grafico_proyeccion(proy), width="stretch")
            c1, c2 = st.columns(2)
            with c1:
                st.metric("Acumulado final", f"${proy['con_interes'][-1]:,.2f}")
            with c2:
                st.metric("Ganancia por intereses", f"${proy['ganancia_intereses']:,.2f}")
        else:
            st.info("Ingrese un aporte mensual mayor a cero.")

    with tab6:
        _seccion("Visualizaciones", "Gráficos estadísticos generados con Matplotlib")
        rutas = generar_todos_los_graficos(
            df, tabla_gastos_por_categoria(df), resumen_por_carrera(df)
        )
        if not rutas:
            st.info("No hay datos para generar gráficos.")
        for indice, ruta_grafico in enumerate(rutas):
            with st.container(border=True):
                st.image(str(ruta_grafico), caption=f"{indice + 1:02d} · {ruta_grafico.stem.replace('_', ' ').title()}", width="stretch")

    st.html('<div class="footer">FinSight · Proyecto final de Lenguaje de Programación · Python multiparadigma</div>')


if __name__ == "__main__":
    main()
