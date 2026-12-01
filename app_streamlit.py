"""Plataforma web inteligente FinSight con Login conectado al Panel Analítico.

Ejecutar desde Visual Studio Code:
    .\\.venv\\Scripts\\python.exe -m streamlit run app_streamlit.py

Integra autenticación segura (Login y Registro), carga dinámica de CSV,
panel analítico multiparadigma (POO, Funcional y Lógico), Pandas, NumPy,
Altair/Matplotlib, evaluador personal en vivo y apartado explicativo
"¿Qué significa?".
"""

from __future__ import annotations

from html import escape
import json
from pathlib import Path
import tempfile

import altair as alt
import pandas as pd
import streamlit as st
from streamlit.components.v1 import html as componente_html

from main import RUTA_DATASET_DEFECTO, inicializar_datos
from src.analisis.asistente import construir_contexto, resumen_plataforma, responder, sugerencias
from src.analisis.estadisticas_np import calcular_metricas_numpy, proyectar_ahorro_compuesto
from src.analisis.procesador_pd import (
    filtrar_dataframe,
    resumen_por_anio,
    resumen_por_carrera,
    resumen_por_metodo_pago,
    tabla_gastos_por_categoria,
)
from src.analisis.recomendador_inteligente import (
    InformeCohorte,
    PerfilRiesgo,
    evaluar_cohorte,
    evaluar_estudiante,
)
from src.auth.gestor_usuarios import GestorUsuarios, UsuarioSesion
from src.datos.cargador import generar_dataset_ejemplo
from src.modelos.estudiante import CATEGORIAS_GASTO, NOMBRES_CATEGORIAS_ES, Estudiante
from src.paradigmas.funcional import calcular_resumen_reduce
from src.paradigmas.logico import MotorInferenciaFinanciera
from src.utils.logging_config import configurar_logging
from src.visualizacion.graficos import generar_todos_los_graficos
from src.visualizacion.guia_significado import (
    ESTADOS_SALUD_GUIA,
    GLOSARIO_INDICADORES,
    PARADIGMAS_GUIA,
    REGLAS_LOGICAS_GUIA,
)
from src.visualizacion.tablas_consola import formatear_diagnostico


configurar_logging()
st.set_page_config(
    page_title="FinSight · Plataforma Inteligente de Gastos Estudiantiles",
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
.block-container {{ padding: 1.4rem 2.2rem 3rem; max-width: 1560px; }}

.hero {{
  background: linear-gradient(120deg, #0F172A 0%, #1D4ED8 62%, #0891B2 100%);
  color: white; padding: 1.85rem 2.2rem; border-radius: 20px; position: relative;
  overflow: hidden; box-shadow: 0 22px 45px -24px rgba(29,78,216,.75);
}}
.hero::after {{
  content:""; position:absolute; right:-70px; top:-110px; width:280px; height:280px;
  border-radius:50%; background: rgba(255,255,255,.07); border:1px solid rgba(255,255,255,.10);
}}
.hero-badge {{
  display:inline-block; background:rgba(255,255,255,.13); border:1px solid rgba(255,255,255,.25);
  padding:.32rem .85rem; border-radius:99px; font-size:.7rem; font-weight:700;
  letter-spacing:.14em; text-transform:uppercase;
}}
.hero h1 {{ font-size:2.05rem; font-weight:760; letter-spacing:-.035em; margin:.65rem 0 .35rem; }}
.hero h1 span {{ color:#93C5FD; }}
.hero p {{ color:#DBEAFE; max-width:820px; line-height:1.6; margin:.2rem 0 .9rem; }}
.hero-tags span {{
  display:inline-block; background:rgba(255,255,255,.10); border:1px solid rgba(255,255,255,.18);
  padding:.26rem .68rem; border-radius:8px; font-size:.72rem; margin-right:.4rem; color:#EFF6FF;
}}

.hero-login {{
  background:linear-gradient(120deg,#2563EB 0%,#0891B2 55%,#16A34A 100%);
  padding:1.55rem 2rem;
}}
.hero-login p {{ font-size:.98rem; color:#EFF6FF; }}
.hero-emoji {{ position:absolute; right:2.2rem; top:1.1rem; display:flex; gap:.5rem; }}
.hero-emoji span {{
  font-size:1.8rem; display:inline-block; animation:flotar 3.5s ease-in-out infinite;
  filter:drop-shadow(0 6px 10px rgba(0,0,0,.18));
}}
.hero-emoji span:nth-child(2) {{ animation-delay:.4s; }}
.hero-emoji span:nth-child(3) {{ animation-delay:.8s; }}
.hero-emoji span:nth-child(4) {{ animation-delay:1.2s; }}
@keyframes flotar {{ 0%,100% {{ transform:translateY(0) rotate(-3deg); }} 50% {{ transform:translateY(-9px) rotate(3deg); }} }}

.demo-grid {{ display:grid; gap:.65rem; }}
.demo-card {{
  background:white; border:1px solid var(--c); border-left:5px solid var(--c);
  border-radius:13px; padding:.7rem .9rem; display:flex; align-items:center; gap:.85rem;
  box-shadow:0 8px 20px -16px rgba(15,23,42,.5); transition:transform .2s ease, box-shadow .2s ease;
  animation:flotar-demo 4s ease-in-out infinite;
}}
.demo-card:nth-child(2) {{ animation-delay:.6s; }}
.demo-card:nth-child(3) {{ animation-delay:1.2s; }}
.demo-card:hover {{ transform:translateY(-4px) scale(1.02); box-shadow:0 14px 26px -14px rgba(15,23,42,.45); }}
@keyframes flotar-demo {{ 0%,100% {{ transform:translateY(0); }} 50% {{ transform:translateY(-3px); }} }}
.demo-icon {{
  width:38px; height:38px; flex:none; border-radius:11px; background:var(--c); color:white;
  display:flex; align-items:center; justify-content:center; font-size:1.2rem;
}}
.demo-info strong {{ display:block; color:{NAVY}; font-size:.92rem; }}
.demo-info span {{ display:block; color:{SLATE}; font-size:.78rem; margin-top:.1rem; }}
.demo-info code {{ background:#EFF6FF; color:{AZUL}; padding:.05rem .35rem; border-radius:5px; font-size:.78rem; }}

.brand {{ display:flex; align-items:center; gap:.7rem; padding:.5rem .2rem .9rem; }}
.brand-mark {{
  width:38px; height:38px; border-radius:11px; background:linear-gradient(135deg,{AZUL},{CIAN});
  color:white; display:flex; align-items:center; justify-content:center; font-weight:800; font-size:1.1rem;
  box-shadow:0 8px 18px -10px rgba(29,78,216,.8);
}}
.brand strong {{ display:block; font-size:1.05rem; color:{NAVY}; letter-spacing:-.02em; }}
.brand small {{ display:block; font-size:.68rem; color:{SLATE}; letter-spacing:.08em; text-transform:uppercase; }}

.user-card {{
  background:white; border:1px solid {BORDE}; border-left:4px solid {VERDE};
  border-radius:12px; padding:.75rem .9rem; margin-bottom:.8rem;
}}
.user-card strong {{ display:block; color:{NAVY}; font-size:.92rem; }}
.user-card span {{ font-size:.76rem; color:{SLATE}; }}

.login-card {{
  background:white; border:1px solid {BORDE}; border-radius:18px; padding:1.5rem;
  box-shadow:0 16px 36px -24px rgba(15,23,42,.35);
}}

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
.kpi-value {{ font-size:1.7rem; font-weight:760; color:{NAVY}; margin-top:.45rem; letter-spacing:-.03em; }}
.kpi-note {{ font-size:.74rem; color:{SLATE}; margin-top:.15rem; }}

.seccion {{ margin:.4rem 0 1rem; }}
.seccion h2 {{ font-size:1.15rem; font-weight:730; color:{NAVY}; margin:0 0 .2rem; letter-spacing:-.02em; }}
.seccion p {{ font-size:.85rem; color:{SLATE}; margin:0; }}

.insight {{
  background:#F8FAFC; border:1px solid {BORDE}; border-left:4px solid var(--accent);
  border-radius:10px; padding:.75rem .95rem; margin-bottom:.55rem; font-size:.88rem; color:#334155;
}}
.glosario-card {{
  background:white; border:1px solid {BORDE}; border-radius:13px; padding:1rem 1.1rem;
  margin-bottom:.75rem; box-shadow:0 6px 18px -14px rgba(15,23,42,.25);
}}
.glosario-card h4 {{ margin:0 0 .25rem; color:{NAVY}; font-size:.98rem; }}
.glosario-formula {{
  display:inline-block; background:#EFF6FF; color:{AZUL}; padding:.18rem .55rem;
  border-radius:6px; font-size:.75rem; font-weight:650; margin-bottom:.45rem;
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
.chat-bubble {{
  background:white; border:1px solid {BORDE}; border-radius:13px;
  padding:.75rem 1rem; margin-bottom:.6rem; font-size:.88rem; line-height:1.55; color:#334155;
}}
.chat-bubble.usuario {{
  background:#EFF6FF; border-color:#BFDBFE; color:#1E3A8A; margin-left:12%;
}}
.chat-bubble.asistente {{ margin-right:12%; border-left:4px solid {CIAN}; }}
.voz-card {{
  background:linear-gradient(120deg,#0F172A,#1D4ED8); color:white; border-radius:14px;
  padding:1rem 1.1rem; margin-top:.8rem;
}}
.footer {{ text-align:center; color:{SLATE}; font-size:.75rem; padding:1.6rem 0 .4rem; }}

[data-testid="stMetric"] {{ background:white; border:1px solid {BORDE}; border-radius:12px; padding:.7rem .9rem; }}
.stTabs [data-baseweb="tab-list"] {{ gap:.35rem; background:#EEF2FF; padding:.4rem; border-radius:13px; }}
.stTabs [data-baseweb="tab"] {{ border-radius:9px; padding:.48rem .85rem; font-weight:650; color:#475569; }}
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


def _cargar_en_sesion(ruta: str | Path, regenerar: bool = False) -> None:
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


def _inicializar_sesion() -> None:
    """Carga inicial de datos solo la primera vez que se abre la aplicación."""
    if "df" not in st.session_state:
        _cargar_en_sesion(RUTA_DATASET_DEFECTO, regenerar=False)


def _hero(titulo_extra: str = "", subtitulo_extra: str = "", modo_login: bool = False) -> None:
    """Encabezado corporativo de la plataforma.

    En la pantalla de acceso se usa una versión más ligera y alegre: sin
    insignia técnica ni etiquetas, con una animación decorativa de emojis.
    """
    if modo_login:
        contenido = """
        <div class="hero hero-login">
          <h1>FinSight <span>|</span> Plataforma Inteligente de Gastos Estudiantiles</h1>
          <p>✨ Entra y descubre en segundos cuánto puedes ahorrar este mes.</p>
          <div class="hero-emoji"><span>🎓</span><span>💡</span><span>📊</span><span>✨</span></div>
        </div>
        """
    else:
        contenido = f"""
        <div class="hero">
          <span class="hero-badge">Proyecto final · Lenguaje de programación {titulo_extra}</span>
          <h1>FinSight <span>|</span> Plataforma Inteligente de Gastos Estudiantiles</h1>
          <p>Analiza hábitos de gasto universitario, detecta déficit y consumos atípicos,
             calcula riesgo financiero y genera planes de ahorro personalizados con Python multiparadigma.</p>
          <div class="hero-tags">
            <span>Login + Panel</span><span>POO + Funcional + Lógico</span><span>Pandas &amp; NumPy</span>
            <span>Motor Inteligente</span><span>Streamlit</span>
          </div>
        </div>
        """
    st.html(contenido + subtitulo_extra)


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


def _renderizar_apartado_significado() -> None:
    """Renderiza el apartado pedagógico '¿Qué significa?' dentro del panel."""
    _seccion(
        "¿Qué significa cada indicador y regla de FinSight?",
        "Guía rápida para entender métricas, estados financieros, reglas lógicas y paradigmas aplicados.",
    )

    col_izq, col_der = st.columns([1.15, 0.85])
    with col_izq:
        st.subheader("Glosario de métricas")
        for item in GLOSARIO_INDICADORES:
            st.html(
                f'<div class="glosario-card">'
                f'<h4>{item["termino"]}</h4>'
                f'<span class="glosario-formula">{item["formula"]}</span>'
                f'<p style="margin:.2rem 0; color:#334155; font-size:.86rem;">{item["significado"]}</p>'
                f'<small style="color:{SLATE};"><strong>Ejemplo:</strong> {item["ejemplo"]}</small>'
                f'</div>'
            )

    with col_der:
        st.subheader("Estados de salud financiera")
        for est in ESTADOS_SALUD_GUIA:
            color = est["color"]
            st.html(
                f'<div class="insight" style="--accent:{color};">'
                f'{_pill(est["estado"], color, color + "1A")} &nbsp; '
                f'<strong>{est["criterio"]}</strong><br/>'
                f'<span style="font-size:.83rem; color:#475569;">{est["significado"]}</span>'
                f'</div>'
            )

        st.subheader("Regla práctica 50 / 30 / 20")
        st.html(
            f'<div class="glosario-card">'
            f'<h4>Cómo distribuir tu ingreso mensual</h4>'
            f'<p style="margin:.25rem 0; font-size:.86rem; color:#334155;">'
            f'<strong>50% Esenciales:</strong> vivienda, alimentación, transporte, salud y útiles.<br/>'
            f'<strong>30% Discrecionales:</strong> entretenimiento, tecnología, cuidado personal y varios.<br/>'
            f'<strong>20% Ahorro:</strong> fondo de emergencia y metas personales.</p>'
            f'</div>'
        )

    st.divider()
    _seccion("Reglas Lógicas (R01–R08) y Paradigmas de Programación", "Cómo razona el sistema por dentro")
    col_r, col_p = st.columns(2)
    with col_r:
        st.dataframe(pd.DataFrame(REGLAS_LOGICAS_GUIA), width="stretch", hide_index=True)
    with col_p:
        st.dataframe(pd.DataFrame(PARADIGMAS_GUIA), width="stretch", hide_index=True)


def _tarjetas_demo(cuentas: list[dict[str, str]]) -> None:
    """Muestra las cuentas demo como tarjetas animadas en lugar de una tabla."""
    estilos = {
        "Administrador": ("🛡️", AZUL),
        "Estudiante": ("🎓", VERDE),
        "Evaluador": ("📝", AMARILLO),
        "Invitado": ("👋", CIAN),
    }
    tarjetas = []
    for cuenta in cuentas:
        emoji, color = estilos.get(cuenta["rol"], ("👤", AZUL))
        tarjetas.append(
            f"""
            <div class="demo-card" style="--c:{color};">
              <div class="demo-icon">{emoji}</div>
              <div class="demo-info">
                <strong>{escape(cuenta['rol'])}</strong>
                <span>@{escape(cuenta['usuario'])} · <code>{escape(cuenta['contrasena'])}</code></span>
              </div>
            </div>
            """
        )
    st.html(f'<div class="demo-grid">{"".join(tarjetas)}</div>')


def _pantalla_login(gestor: GestorUsuarios) -> None:
    """Pantalla de inicio de sesión y registro conectada al panel principal."""
    _hero(modo_login=True)
    st.write("")

    col_form, col_demo = st.columns([1.15, 0.85], gap="large")
    with col_form:
        tab_login, tab_registro = st.tabs(["Iniciar sesión", "Crear cuenta nueva"])

        with tab_login:
            st.subheader("Conecta con tu Panel Inteligente")
            with st.form("form_login", clear_on_submit=False):
                usuario = st.text_input("Usuario", placeholder="ej. admin o estudiante")
                contrasena = st.text_input("Contraseña", type="password", placeholder="Ingresa tu contraseña")
                entrar = st.form_submit_button("Ingresar al Panel", type="primary", width="stretch")

            if entrar:
                sesion = gestor.autenticar(usuario, contrasena)
                if sesion:
                    st.session_state["usuario_sesion"] = sesion
                    st.success(f"Bienvenido, {sesion.nombre_completo}. Conectando al panel...")
                    st.rerun()
                else:
                    st.error("Usuario o contraseña incorrectos. Verifica o usa una cuenta demo.")

        with tab_registro:
            st.subheader("Registra tu cuenta de estudiante o equipo")
            with st.form("form_registro"):
                nuevo_user = st.text_input("Nombre de usuario", placeholder="ej. maria.perez")
                nuevo_nombre = st.text_input("Nombre completo", placeholder="ej. María Pérez")
                nuevo_correo = st.text_input("Correo (opcional)", placeholder="maria@universidad.edu")
                nuevo_rol = st.selectbox("Rol", ["Estudiante", "Evaluador", "Invitado"])
                nueva_pass = st.text_input("Contraseña (mín. 6 caracteres)", type="password")
                crear = st.form_submit_button("Registrarme", width="stretch")

            if crear:
                ok, mensaje = gestor.registrar(
                    usuario=nuevo_user,
                    nombre_completo=nuevo_nombre,
                    correo=nuevo_correo,
                    contrasena=nueva_pass,
                    rol=nuevo_rol,
                )
                if ok:
                    st.success(mensaje)
                else:
                    st.warning(mensaje)

    with col_demo:
        st.subheader("Acceso rápido para pruebas y amigos")
        st.caption("Elige una cuenta y entra con un clic, o inicia sesión arriba:")
        cuentas = gestor.obtener_cuentas_demo()
        _tarjetas_demo(cuentas)

        c1, c2 = st.columns(2)
        with c1:
            if st.button("Entrar como Admin", width="stretch"):
                sesion = gestor.autenticar("admin", "FinSight2026!")
                if sesion:
                    st.session_state["usuario_sesion"] = sesion
                    st.rerun()
        with c2:
            if st.button("Entrar como Estudiante", width="stretch"):
                sesion = gestor.autenticar("estudiante", "Ahorro2026!")
                if sesion:
                    st.session_state["usuario_sesion"] = sesion
                    st.rerun()

        with st.expander("¿Qué es FinSight y qué verás al entrar?"):
            st.markdown(
                """
                - **Panel conectado**: al iniciar sesión accedes a indicadores KPI, filtros en vivo,
                  tablas comparativas, diagnóstico lógico (`R01`–`R08`) y puntaje de riesgo `0–100`.
                - **Evaluador personal**: ingresa tus propios gastos del mes para recibir recomendaciones.
                - **Apartado "¿Qué significa?"**: guía clara dentro del panel para entender cada métrica y paradigma.
                """
            )

    st.html('<div class="footer">FinSight · Acceso autenticado conectado al Panel Analítico</div>')


def _reproductor_voz(texto: str) -> None:
    """Muestra un reproductor que narra el texto con la voz del navegador."""
    seguro = json.dumps(texto, ensure_ascii=False)
    componente_html(
        f"""
        <div style="font-family:'Segoe UI',sans-serif; background:linear-gradient(120deg,#0F172A,#1D4ED8);
                    color:#fff; padding:14px 16px; border-radius:14px;">
          <div style="display:flex; justify-content:space-between; align-items:center; gap:10px; flex-wrap:wrap;">
            <strong style="font-size:14px;">🔊 Voz inteligente FinSight</strong>
            <button id="hablar" style="background:#fff; color:#1D4ED8; border:0; border-radius:8px;
                    padding:7px 12px; font-weight:700; cursor:pointer;">Reproducir explicación</button>
          </div>
          <p style="font-size:12px; line-height:1.5; margin:10px 0 0; color:#DBEAFE;">{escape(texto)}</p>
        </div>
        <script>
          const textoVoz = {seguro};
          document.getElementById('hablar').addEventListener('click', function () {{
            if (!('speechSynthesis' in window)) {{
              alert('Tu navegador no soporta síntesis de voz.');
              return;
            }}
            speechSynthesis.cancel();
            const utterance = new SpeechSynthesisUtterance(textoVoz);
            utterance.lang = 'es-ES';
            utterance.rate = 1.02;
            utterance.pitch = 1;
            const voces = speechSynthesis.getVoices();
            const vozEspanola = voces.find(v => v.lang.toLowerCase().startsWith('es'));
            if (vozEspanola) utterance.voice = vozEspanola;
            speechSynthesis.speak(utterance);
          }});
        </script>
        """,
        height=180,
    )


def _renderizar_asistente(ctx: dict) -> None:
    """Panel del asistente inteligente con chat y narración por voz."""
    _seccion(
        "Asistente con voz inteligente",
        "Haz preguntas sobre el panel: el asistente 've' los indicadores y te los explica también en voz alta.",
    )

    if "chat_asistente" not in st.session_state or not st.session_state["chat_asistente"]:
        st.session_state["chat_asistente"] = [
            {"rol": "asistente", "texto": resumen_plataforma(ctx)}
        ]

    for mensaje in st.session_state["chat_asistente"][-8:]:
        clase = "usuario" if mensaje["rol"] == "usuario" else "asistente"
        quien = "Tú" if clase == "usuario" else "Asistente FinSight"
        st.html(
            f'<div class="chat-bubble {clase}"><strong>{quien}:</strong> '
            f'{escape(mensaje["texto"])}</div>'
        )

    pregunta = st.text_input(
        "Pregunta al asistente",
        key="pregunta_asistente",
        placeholder="Ej. ¿Cuál es el riesgo del grupo?",
    )
    if st.button("Enviar pregunta", type="primary", width="stretch"):
        if pregunta.strip():
            respuesta = responder(pregunta, ctx)
            st.session_state["chat_asistente"].extend(
                [
                    {"rol": "usuario", "texto": pregunta.strip()},
                    {"rol": "asistente", "texto": respuesta},
                ]
            )
            st.rerun()

    st.caption("Preguntas rápidas:")
    columnas = st.columns(4)
    for indice, texto in enumerate(sugerencias()):
        with columnas[indice % 4]:
            if st.button(texto, width="stretch"):
                st.session_state["pregunta_asistente"] = texto
                respuesta = responder(texto, ctx)
                st.session_state["chat_asistente"].extend(
                    [
                        {"rol": "usuario", "texto": texto},
                        {"rol": "asistente", "texto": respuesta},
                    ]
                )
                st.rerun()

    _reproductor_voz(st.session_state["chat_asistente"][-1]["texto"])


def _renderizar_panel(usuario: UsuarioSesion) -> None:
    """Renderiza el panel analítico completo para el usuario autenticado."""
    _inicializar_sesion()

    df: pd.DataFrame = st.session_state["df"]
    portafolio = st.session_state["portafolio"]
    motor: MotorInferenciaFinanciera = st.session_state["motor"]
    informe: InformeCohorte = st.session_state["informe"]
    reporte = st.session_state["reporte_carga"]

    with st.sidebar:
        st.html(
            '<div class="brand"><div class="brand-mark">F</div>'
            '<div><strong>FinSight</strong><small>Panel Inteligente</small></div></div>'
        )
        st.html(
            f'<div class="user-card"><strong>{usuario.nombre_completo}</strong>'
            f'<span>@{usuario.usuario} · {usuario.rol}</span></div>'
        )
        if st.button("Cerrar sesión", width="stretch"):
            st.session_state.pop("usuario_sesion", None)
            st.rerun()

        st.divider()
        st.subheader("Fuente de datos")
        archivo_subido = st.file_uploader("Subir CSV propio (Kaggle)", type=["csv"])
        if archivo_subido is not None:
            if st.button("Analizar CSV subido", type="primary", width="stretch"):
                ruta_tmp = Path(tempfile.gettempdir()) / f"finsight_{archivo_subido.name}"
                ruta_tmp.write_bytes(archivo_subido.getvalue())
                _cargar_en_sesion(ruta_tmp, regenerar=False)
                st.success(f"CSV cargado: {archivo_subido.name}")
                st.rerun()

        ruta = st.text_input("Ruta local del CSV", value=st.session_state.get("ruta_activa", str(RUTA_DATASET_DEFECTO)))
        if st.button("Cargar / actualizar datos", width="stretch"):
            _cargar_en_sesion(ruta, regenerar=False)
            st.success(f"Dataset cargado: {ruta}")
            st.rerun()
        if st.button("Regenerar dataset de ejemplo", width="stretch"):
            _cargar_en_sesion(RUTA_DATASET_DEFECTO, regenerar=True)
            st.success("Dataset de ejemplo regenerado.")
            st.rerun()

        st.divider()
        st.subheader("Filtros dinámicos")
        carreras = sorted(df["major"].unique().tolist()) if not df.empty else []
        anios = sorted(df["year_in_school"].unique().tolist()) if not df.empty else []
        carreras_sel = st.multiselect("Carrera", carreras, default=carreras)
        anios_sel = st.multiselect("Año académico", anios, default=anios)
        estados_sel = st.multiselect(
            "Estado financiero", list(COLORES_ESTADO), default=list(COLORES_ESTADO)
        )
        solo_deficit = st.checkbox("Solo estudiantes en déficit", value=False)
        st.caption("Python · POO · Funcional · Lógico · Pandas · NumPy")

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

    subtitulo = (
        f'<div style="margin-top:.55rem; font-size:.78rem; color:{SLATE};">'
        f'Sesión activa: <strong>{usuario.nombre_completo} ({usuario.rol})</strong> · '
        f'Fuente: <strong>{reporte.ruta_archivo}</strong> · {reporte.registros_validos} registros · '
        f'{reporte.valores_nulos_corregidos} nulos corregidos · '
        f'{reporte.valores_negativos_corregidos} negativos ajustados</div>'
    )
    _hero(subtitulo_extra=subtitulo)

    metricas = calcular_metricas_numpy(df_filtrado)
    resumen_funcional = calcular_resumen_reduce(portafolio.estudiantes)
    contexto_asistente = construir_contexto(df_filtrado, informe, metricas)
    kpis = st.columns(5)
    contenidos = [
        ("Estudiantes", str(metricas["n"]), "Registros filtrados", "usuarios", AZUL, "#EFF6FF"),
        ("Ingreso promedio", f"${metricas['ingreso_media']:,.0f}", "Incluye beca/ayuda", "ingreso", VERDE, "#DCFCE7"),
        ("Ahorro promedio", f"${metricas['ahorro_media']:,.0f}", "Saldo mensual neto", "ahorro", CIAN, "#ECFEFF"),
        ("% en déficit", f"{metricas['pct_deficit']:.1f}%", "Gastan más que su ingreso", "alerta", ROJO, "#FEE2E2"),
        ("Riesgo promedio", f"{informe.riesgo_promedio:.1f}/100", "Índice inteligente", "objetivo", AMARILLO, "#FEF3C7"),
    ]
    for columna, (label, valor, nota, icono, acento, suave) in zip(kpis, contenidos):
        with columna:
            st.html(_kpi(label, valor, nota, icono, acento, suave))

    tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8 = st.tabs(
        [
            "Resumen ejecutivo",
            "Datos y filtros",
            "Diagnósticos lógicos",
            "Analítica inteligente",
            "Evaluador personal",
            "Simulador y Gráficos",
            "¿Qué significa?",
            "Asistente de voz",
        ]
    )

    with tab1:
        _seccion("Indicadores generales", "Panorama financiero de la cohorte seleccionada")
        st.html(
            f'<div class="insight" style="--accent:{AZUL}">'
            f'<strong>Ingreso total acumulado:</strong> ${resumen_funcional["ingresos_totales"]:,.2f} &nbsp;·&nbsp; '
            f'<strong>Gasto total:</strong> ${resumen_funcional["gastos_totales"]:,.2f} &nbsp;·&nbsp; '
            f'<strong>Ahorro neto global:</strong> ${resumen_funcional["ahorro_neto_total"]:,.2f} &nbsp;·&nbsp; '
            f'<strong>Correlación ingreso-ahorro:</strong> {metricas["correlacion_ingreso_ahorro"]:.3f}</div>'
        )
        col_a, col_b = st.columns(2)
        with col_a:
            st.altair_chart(_grafico_donut(df_filtrado), width="stretch")
        with col_b:
            st.altair_chart(_grafico_riesgo(informe), width="stretch")

        col_c, col_d = st.columns(2)
        tabla_cat = tabla_gastos_por_categoria(df_filtrado)
        with col_c:
            st.altair_chart(_grafico_categorias(tabla_cat), width="stretch")
        with col_d:
            st.altair_chart(_grafico_dispersion(df_filtrado), width="stretch")

        _seccion("Conclusiones automáticas del sistema", "Hallazgos generados por el motor inteligente")
        for indice, conclusion in enumerate(informe.recomendaciones_globales()):
            acento = [AZUL, CIAN, VERDE, AMARILLO][indice % 4]
            st.html(f'<div class="insight" style="--accent:{acento}">{conclusion}</div>')

    with tab2:
        _seccion("Dataset enriquecido", "Registros procesados con todas las variables derivadas")
        st.dataframe(df_filtrado, width="stretch", height=400)
        st.download_button(
            "Descargar vista filtrada (CSV)",
            data=df_filtrado.to_csv(index=False).encode("utf-8"),
            file_name="finsight_filtro_actual.csv",
            mime="text/csv",
        )
        c_car, c_anio = st.columns(2)
        with c_car:
            _seccion("Resumen por carrera", "Ordenado por tasa de ahorro")
            st.dataframe(resumen_por_carrera(df_filtrado), width="stretch", hide_index=True)
        with c_anio:
            _seccion("Resumen por año y método de pago", "Segmentación con Pandas groupby")
            st.dataframe(resumen_por_anio(df_filtrado), width="stretch", hide_index=True)
            st.dataframe(resumen_por_metodo_pago(df_filtrado), width="stretch", hide_index=True)

    with tab3:
        _seccion("Diagnóstico basado en reglas", "Motor lógico R01–R08 sobre la regla 50/30/20")
        ids = sorted(int(i) for i in df["id_estudiante"].unique()) if not df.empty else []
        if ids:
            id_sel = st.selectbox("Seleccione un estudiante por ID", ids)
            est = portafolio.buscar_por_id(id_sel)
            if est:
                diagnostico = motor.diagnosticar(est)
                color = COLORES_ESTADO.get(diagnostico.estado_salud, SLATE)
                st.html(
                    f'<div class="insight" style="--accent:{color}">'
                    f'{_pill(diagnostico.estado_salud, color, color + "1A")} &nbsp; '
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
        _seccion("Perfiles de riesgo", "Puntaje 0–100, anomalías IQR y planes de acción priorizados")
        perfiles = sorted(informe.perfiles, key=lambda p: p.puntaje_riesgo, reverse=True)
        perfiles = [p for p in perfiles if p.id_estudiante in ids_visibles]
        if perfiles:
            perfil_sel = st.selectbox(
                "Estudiante (ordenado por riesgo)", perfiles, format_func=lambda p: p.resumen()
            )
            st.html(_gauge(perfil_sel))
            col_x, col_y, col_z = st.columns(3)
            with col_x:
                st.metric("Puntaje de riesgo", f"{perfil_sel.puntaje_riesgo:.1f}/100")
            with col_y:
                st.metric("Meta de ahorro", f"${perfil_sel.meta_ahorro_mensual:,.2f}/mes")
            with col_z:
                st.metric("Fondo de emergencia", f"${perfil_sel.fondo_emergencia_objetivo:,.2f}")
            st.caption(f"Tiempo estimado para conformar el fondo: **{perfil_sel.meses_para_fondo or 'N/A'} meses**")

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
                    hide_index=True,
                )
            else:
                st.info("No se detectaron gastos atípicos para este estudiante.")
        else:
            st.info("No hay perfiles que coincidan con los filtros actuales.")

    with tab5:
        _seccion(
            "Evaluador personal en vivo",
            "Ingresa tus ingresos y gastos mensuales para recibir diagnóstico lógico, puntaje de riesgo y plan de ahorro.",
        )
        with st.form("form_evaluador_personal"):
            c1, c2, c3, c4 = st.columns(4)
            with c1:
                p_carrera = st.text_input("Carrera", value="Computer Science")
            with c2:
                p_anio = st.selectbox("Año académico", ["Freshman", "Sophomore", "Junior", "Senior"])
            with c3:
                p_metodo = st.selectbox("Método de pago", ["Debit Card", "Credit Card", "Mobile Payment App", "Cash"])
            with c4:
                p_edad = st.number_input("Edad", min_value=16, max_value=70, value=20)

            i1, i2 = st.columns(2)
            with i1:
                p_ingreso = st.number_input("Ingreso mensual (USD)", min_value=0.0, value=950.0, step=50.0)
            with i2:
                p_ayuda = st.number_input("Beca o ayuda financiera (USD)", min_value=0.0, value=250.0, step=50.0)

            st.caption("Gastos mensuales por categoría (USD):")
            cols_g = st.columns(3)
            valores_gasto: dict[str, float] = {}
            defecto_g = {
                "housing": 420.0,
                "food": 230.0,
                "transportation": 80.0,
                "books_supplies": 60.0,
                "entertainment": 120.0,
                "personal_care": 50.0,
                "technology": 75.0,
                "health_wellness": 55.0,
                "miscellaneous": 40.0,
            }
            for idx, cat in enumerate(CATEGORIAS_GASTO):
                with cols_g[idx % 3]:
                    valores_gasto[cat] = st.number_input(
                        NOMBRES_CATEGORIAS_ES[cat],
                        min_value=0.0,
                        value=defecto_g[cat],
                        step=10.0,
                        key=f"eval_{cat}",
                    )
            evaluar_btn = st.form_submit_button("Evaluar mis finanzas ahora", type="primary", width="stretch")

        if evaluar_btn:
            personal = Estudiante(
                id_estudiante=999,
                edad=int(p_edad),
                genero="No especificado",
                anio_estudio=p_anio,
                carrera=p_carrera.strip() or "General",
                ingreso_mensual=float(p_ingreso),
                ayuda_financiera=float(p_ayuda),
                matricula=0.0,
                gastos=valores_gasto,
                metodo_pago=p_metodo,
            )
            diag_p = motor.diagnosticar(personal)
            perfil_p = evaluar_estudiante(personal, df)
            st.session_state["ultimo_personal"] = (personal, diag_p, perfil_p)

        if "ultimo_personal" in st.session_state:
            personal, diag_p, perfil_p = st.session_state["ultimo_personal"]
            st.html(_gauge(perfil_p))
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Ingreso total", f"${personal.ingreso_total:,.2f}")
            m2.metric("Gasto mensual", f"${personal.gasto_mensual:,.2f}")
            m3.metric("Ahorro neto", f"${personal.ahorro_neto:,.2f}", f"{diag_p.tasa_ahorro_pct:.1f}%")
            m4.metric("Estado", diag_p.estado_salud)

            st.code(formatear_diagnostico(personal, diag_p), language="text")
            for accion in perfil_p.plan_accion:
                esfuerzo_color = {"BAJO": VERDE, "MEDIO": AMARILLO, "ALTO": ROJO}[accion.esfuerzo]
                st.html(
                    f'<div class="accion">'
                    f'<div class="accion-head"><span class="accion-titulo">'
                    f'{accion.orden}. {accion.titulo}</span>'
                    f'<span class="accion-impacto">${accion.impacto_usd_mensual:,.2f}/mes &nbsp; '
                    f'{_pill(accion.esfuerzo, esfuerzo_color, esfuerzo_color + "1A")}</span></div>'
                    f'<div class="accion-desc">{accion.descripcion}</div></div>'
                )

    with tab6:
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
            c1.metric("Acumulado final", f"${proy['con_interes'][-1]:,.2f}")
            c2.metric("Ganancia por intereses", f"${proy['ganancia_intereses']:,.2f}")
        else:
            st.info("Ingrese un aporte mensual mayor a cero.")

        st.divider()
        _seccion("Gráficos estadísticos (Matplotlib)", "Reportes gráficos listos para descarga o presentación")
        rutas = generar_todos_los_graficos(
            df, tabla_gastos_por_categoria(df), resumen_por_carrera(df)
        )
        if not rutas:
            st.info("No hay datos para generar gráficos.")
        for indice, ruta_grafico in enumerate(rutas):
            with st.container(border=True):
                st.image(
                    str(ruta_grafico),
                    caption=f"{indice + 1:02d} · {ruta_grafico.stem.replace('_', ' ').title()}",
                    width="stretch",
                )

    with tab7:
        _renderizar_apartado_significado()

    with tab8:
        _renderizar_asistente(contexto_asistente)

    st.html('<div class="footer">FinSight · Plataforma Inteligente de Finanzas Estudiantiles · Python Multiparadigma</div>')


def main() -> None:
    """Controla el flujo entre la pantalla de Login y el Panel conectado."""
    st.html(ESTILO)
    gestor = GestorUsuarios()
    usuario_sesion: UsuarioSesion | None = st.session_state.get("usuario_sesion")

    if usuario_sesion is None:
        _pantalla_login(gestor)
    else:
        _renderizar_panel(usuario_sesion)


if __name__ == "__main__":
    main()
