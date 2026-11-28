"""Pruebas de infraestructura: logging, exportación y robustez general."""

from pathlib import Path

import logging
import pandas as pd

from src.analisis.estadisticas_np import calcular_metricas_numpy
from src.analisis.procesador_pd import resumen_por_carrera, tabla_gastos_por_categoria
from src.analisis.recomendador_inteligente import evaluar_cohorte
from src.datos.cargador import cargar_csv_estudiantes, generar_dataset_ejemplo
from src.paradigmas.funcional import calcular_resumen_reduce
from src.paradigmas.logico import MotorInferenciaFinanciera
from src.utils.logging_config import configurar_logging
from src.visualizacion.tablas_consola import exportar_reportes


def test_configurar_logging_idempotente_y_archivo(tmp_path: Path) -> None:
    ruta_log = tmp_path / "logs" / "app.log"
    configurar_logging(logging.DEBUG, archivo=ruta_log)
    configurar_logging(logging.DEBUG, archivo=ruta_log)
    logger = logging.getLogger("prueba")
    logger.info("mensaje de prueba")

    raiz = logging.getLogger()
    assert len(raiz.handlers) == 2
    assert ruta_log.exists()
    assert "mensaje de prueba" in ruta_log.read_text(encoding="utf-8")
    configurar_logging()  # restaura configuración limpia para el resto de pruebas


def test_exportar_reportes_incluye_riesgo(tmp_path: Path) -> None:
    ruta_csv = tmp_path / "datos.csv"
    generar_dataset_ejemplo(ruta_csv, cantidad=15, semilla=11)
    df_raw, portafolio, _ = cargar_csv_estudiantes(ruta_csv)
    from src.analisis.procesador_pd import enriquecer_dataframe
    df = enriquecer_dataframe(df_raw)
    motor = MotorInferenciaFinanciera()
    diagnosticos = motor.diagnosticar_lote(portafolio.estudiantes)
    informe = evaluar_cohorte(portafolio.estudiantes, df)

    destino = tmp_path / "reportes"
    rutas = exportar_reportes(
        df,
        resumen_por_carrera(df),
        tabla_gastos_por_categoria(df),
        diagnosticos,
        calcular_metricas_numpy(df),
        calcular_resumen_reduce(portafolio.estudiantes),
        carpeta_salida=destino,
        informe_riesgo=informe,
    )
    assert len(rutas) == 4
    assert all(r.exists() for r in rutas)
    nombres = {r.name for r in rutas}
    assert "perfiles_riesgo.csv" in nombres

    perfiles = pd.read_csv(destino / "perfiles_riesgo.csv")
    assert len(perfiles) == 15
    assert "ANALÍTICA INTELIGENTE DE RIESGO" in (destino / "resumen_ejecutivo.txt").read_text(encoding="utf-8")


def test_exportar_reportes_sin_riesgo_mantiene_tres_archivos(tmp_path: Path) -> None:
    ruta_csv = tmp_path / "datos.csv"
    generar_dataset_ejemplo(ruta_csv, cantidad=8, semilla=2)
    df_raw, portafolio, _ = cargar_csv_estudiantes(ruta_csv)
    from src.analisis.procesador_pd import enriquecer_dataframe
    df = enriquecer_dataframe(df_raw)
    rutas = exportar_reportes(
        df,
        resumen_por_carrera(df),
        tabla_gastos_por_categoria(df),
        MotorInferenciaFinanciera().diagnosticar_lote(portafolio.estudiantes),
        calcular_metricas_numpy(df),
        calcular_resumen_reduce(portafolio.estudiantes),
        carpeta_salida=tmp_path / "reportes",
    )
    assert len(rutas) == 3


def test_id_estudiante_presente_en_dataframe_cargado(tmp_path: Path) -> None:
    ruta_csv = tmp_path / "ids.csv"
    generar_dataset_ejemplo(ruta_csv, cantidad=5, semilla=1)
    df, portafolio, _ = cargar_csv_estudiantes(ruta_csv)
    assert "id_estudiante" in df.columns
    assert df["id_estudiante"].tolist() == [1, 2, 3, 4, 5]
    assert [e.id_estudiante for e in portafolio.estudiantes] == [1, 2, 3, 4, 5]
