"""Pruebas del asistente inteligente con voz de la plataforma FinSight."""

import pandas as pd

from src.analisis.asistente import construir_contexto, resumen_plataforma, responder, sugerencias
from src.analisis.estadisticas_np import calcular_metricas_numpy
from src.analisis.recomendador_inteligente import evaluar_cohorte
from src.datos.cargador import cargar_csv_estudiantes, generar_dataset_ejemplo


def _contexto(tmp_path) -> dict:
    ruta = tmp_path / "datos.csv"
    generar_dataset_ejemplo(ruta, cantidad=20, semilla=5)
    df, portafolio, _ = cargar_csv_estudiantes(ruta)
    from src.analisis.procesador_pd import enriquecer_dataframe
    df = enriquecer_dataframe(df)
    informe = evaluar_cohorte(portafolio.estudiantes, df)
    return construir_contexto(df, informe, calcular_metricas_numpy(df))


def test_construir_contexto_extrae_indicadores(tmp_path) -> None:
    ctx = _contexto(tmp_path)
    assert ctx["estudiantes"] == 20
    assert 0.0 <= ctx["riesgo"] <= 100.0
    assert "carrera_top" in ctx
    assert sum(ctx["distribucion"].values()) == 20


def test_resumen_y_sugerencias(tmp_path) -> None:
    ctx = _contexto(tmp_path)
    resumen = resumen_plataforma(ctx)
    assert "FinSight" in resumen
    assert "riesgo" in resumen.lower()
    assert len(sugerencias()) >= 5


def test_respuestas_por_tema(tmp_path) -> None:
    ctx = _contexto(tmp_path)
    assert "riesgo" in responder("¿Cuál es el riesgo del grupo?", ctx).lower()
    assert "déficit" in responder("¿Cuántos están en déficit?", ctx).lower()
    assert "anomal" in responder("¿Hay anomalías?", ctx).lower()
    assert "192.168.1.2:8501" in responder("¿Cómo lo arranco con mis amigos?", ctx)
    assert "FinSight2026" in responder("¿Cuáles son las credenciales?", ctx)
    assert "FinSight" in responder("pregunta no reconocida", ctx)


def test_pregunta_vacia(tmp_path) -> None:
    ctx = _contexto(tmp_path)
    assert "Escribe una pregunta" in responder("   ", ctx)
