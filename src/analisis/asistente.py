"""Asistente inteligente de la plataforma FinSight.

Interpreta preguntas en lenguaje natural sobre el estado del análisis y
devuelve respuestas describiendo lo que "ve" en el panel: métricas, riesgo,
anomalías, comandos de arranque y credenciales. Las respuestas se pueden
reproducir con voz en la interfaz web mediante la API de síntesis de voz
del navegador.
"""

from __future__ import annotations

from typing import Any

import pandas as pd

from src.analisis.recomendador_inteligente import InformeCohorte
from src.auth.gestor_usuarios import CUENTAS_DEMO


def construir_contexto(
    df: pd.DataFrame,
    informe: InformeCohorte,
    metricas: dict[str, float],
) -> dict[str, Any]:
    """Extrae del panel la información que el asistente puede comentar."""
    contexto: dict[str, Any] = {
        "estudiantes": int(metricas.get("n", len(df))),
        "ingreso": float(metricas.get("ingreso_media", 0.0)),
        "ahorro": float(metricas.get("ahorro_media", 0.0)),
        "deficit": float(metricas.get("pct_deficit", 0.0)),
        "riesgo": float(informe.riesgo_promedio),
        "distribucion": informe.distribucion_riesgo,
        "potencial": float(informe.ahorro_potencial_total),
        "anomalias": int(informe.anomalias_detectadas),
    }
    if not df.empty:
        if "categoria_top" in df.columns:
            contexto["categoria_top"] = str(df["categoria_top"].mode().iloc[0])
        if "major" in df.columns:
            contexto["carrera_top"] = str(df["major"].mode().iloc[0])
        if "estado_financiero" in df.columns:
            conteo = df["estado_financiero"].value_counts()
            contexto["estados"] = {str(k): int(v) for k, v in conteo.items()}
    return contexto


def resumen_plataforma(ctx: dict[str, Any]) -> str:
    """Genera una explicación hablada de todo el panel."""
    return (
        "Estás viendo FinSight, una plataforma inteligente de análisis financiero "
        f"para {ctx['estudiantes']} estudiantes. El ingreso promedio es de "
        f"{ctx['ingreso']:,.0f} dólares y el ahorro promedio de {ctx['ahorro']:,.0f} dólares. "
        f"El {ctx['deficit']:.1f} por ciento está en déficit. El nivel de riesgo promedio "
        f"es {ctx['riesgo']:.1f} sobre 100. El sistema detectó {ctx['anomalias']} gastos "
        f"atípicos y un potencial de ahorro mensual de {ctx['potencial']:,.0f} dólares. "
        "Puedes preguntarme por el riesgo, el déficit, las categorías de gasto, las "
        "anomalías o los comandos para compartir la plataforma."
    )


def sugerencias() -> list[str]:
    """Preguntas rápidas para ayudar al usuario a empezar."""
    return [
        "¿Qué muestra esta plataforma?",
        "¿Cuál es el riesgo del grupo?",
        "¿Cuántos están en déficit?",
        "¿Qué categoría gasta más?",
        "¿Hay anomalías?",
        "¿Cómo la arranco con mis amigos?",
        "¿Cuáles son las credenciales?",
    ]


def responder(pregunta: str, ctx: dict[str, Any]) -> str:
    """Responde una pregunta en español usando solo el contexto del panel."""
    texto = pregunta.strip().lower()
    if not texto:
        return "Escribe una pregunta para que pueda ayudarte."

    if any(p in texto for p in ("hola", "ayuda", "qué puedes", "que puedes", "ayudame", "ayúdame")):
        return (
            "Hola, soy el asistente de FinSight. Puedo explicarte el panel, el riesgo, "
            "el déficit, las categorías de gasto, las anomalías y los comandos para "
            "compartir el proyecto. Pregúntame lo que quieras."
        )

    if any(p in texto for p in ("credencial", "contraseña", "password", "login", "usuario", "acceso")):
        cuentas = "; ".join(
            f"{c['usuario']} / {c['contrasena']} ({c['rol']})" for c in CUENTAS_DEMO
        )
        return f"Las cuentas demo para entrar al panel son: {cuentas}."

    if any(p in texto for p in ("arranc", "comando", "ejecutar", "amigo", "compartir", "instalar", "link", "enlace")):
        return (
            "Para verlo en la misma red abre http://192.168.1.2:8501. Para levantarlo en otra "
            "computadora: git clone de https://github.com/linoahen-droi/analizador-gastos-estudiantiles.git, "
            "luego python -m venv .venv, instala requirements.txt y ejecuta "
            "python -m streamlit run app_streamlit.py."
        )

    if any(p in texto for p in ("riesgo", "peligro", "critico", "crítico")):
        dist = ctx["distribucion"]
        return (
            f"El riesgo promedio del grupo es {ctx['riesgo']:.1f} sobre 100. Hay "
            f"{dist.get('CRÍTICO', 0)} estudiantes críticos, {dist.get('ALTO', 0)} en riesgo alto, "
            f"{dist.get('MODERADO', 0)} moderados y {dist.get('BAJO', 0)} en riesgo bajo."
        )

    if any(p in texto for p in ("déficit", "deficit", "pierde", "negativo")):
        return (
            f"El {ctx['deficit']:.1f} por ciento de los estudiantes presenta déficit mensual, "
            f"es decir, gasta más de lo que ingresa. El ahorro promedio del grupo es "
            f"de {ctx['ahorro']:,.0f} dólares."
        )

    if any(p in texto for p in ("anomal", "atípico", "atipico", "raro", "gastos raros")):
        return (
            f"El sistema detectó {ctx['anomalias']} anomalías o gastos atípicos comparando cada categoría "
            "con la mediana de la cohorte mediante rango intercuartílico. Están marcados en "
            "la pestaña Analítica inteligente."
        )

    if any(p in texto for p in ("categoría", "categoria", "gasta más", "gasta mas", "vivienda", "comida")):
        categoria = ctx.get("categoria_top", "no disponible")
        return (
            f"La categoría de gasto más frecuente es {categoria}. Puedes ver el promedio y la "
            "participación de cada una en la pestaña Resumen ejecutivo."
        )

    if any(p in texto for p in ("carrera", "universidad", "programa")):
        carrera = ctx.get("carrera_top", "no disponible")
        return (
            f"La carrera más repetida en el dataset es {carrera}. En la pestaña Datos y filtros "
            "puedes comparar el rendimiento financiero de todas las carreras."
        )

    if any(p in texto for p in ("ahorro", "ahorrar", "meta", "fondo", "emergencia")):
        return (
            f"El ahorro promedio es de {ctx['ahorro']:,.0f} dólares mensuales. El plan inteligente "
            f" estima un potencial agregado de {ctx['potencial']:,.0f} dólares al mes y propone "
            "un fondo de emergencia de 4 meses con metas del 20 por ciento del ingreso."
        )

    if any(p in texto for p in ("salud", "estado financiero", "cómo estamos", "como estamos", "resumen", "qué muestra", "que muestra", "plataforma", "panel")):
        return resumen_plataforma(ctx)

    return (
        "Puedo responderte sobre el riesgo, el déficit, el ahorro, las categorías de gasto, "
        "las anomalías, las credenciales o los comandos para arrancar la plataforma. "
        + resumen_plataforma(ctx)
    )
