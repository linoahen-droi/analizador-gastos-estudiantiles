"""Pruebas de carga CSV, Pandas, NumPy, gráficos y casos de borde."""

from pathlib import Path
import pandas as pd
import pytest

from src.analisis.estadisticas_np import calcular_metricas_numpy, proyectar_ahorro_compuesto
from src.analisis.procesador_pd import (
    enriquecer_dataframe,
    filtrar_dataframe,
    resumen_por_carrera,
    tabla_gastos_por_categoria,
)
from src.datos.cargador import cargar_csv_estudiantes, generar_dataset_ejemplo
from src.visualizacion.graficos import generar_todos_los_graficos


def test_generacion_carga_y_pipeline_completo(tmp_path: Path) -> None:
    ruta_csv = tmp_path / "muestra.csv"
    generar_dataset_ejemplo(ruta_csv, cantidad=30, semilla=7)

    df_raw, portafolio, reporte = cargar_csv_estudiantes(ruta_csv)
    assert reporte.registros_validos == 30
    assert portafolio.total() == 30

    df_enr = enriquecer_dataframe(df_raw)
    assert {"ingreso_total", "gasto_mensual", "ahorro_neto", "tasa_ahorro_pct", "estado_financiero"}.issubset(df_enr.columns)

    metricas = calcular_metricas_numpy(df_enr)
    assert metricas["n"] == 30
    assert -1.0 <= metricas["correlacion_ingreso_ahorro"] <= 1.0

    tabla_cat = tabla_gastos_por_categoria(df_enr)
    assert pytest.approx(tabla_cat["participacion_pct"].sum(), abs=0.2) == 100.0

    res_carrera = resumen_por_carrera(df_enr)
    assert not res_carrera.empty

    carpeta_graf = tmp_path / "graficos"
    rutas_graf = generar_todos_los_graficos(df_enr, tabla_cat, res_carrera, carpeta_salida=carpeta_graf)
    assert len(rutas_graf) == 4
    assert all(p.exists() and p.stat().st_size > 0 for p in rutas_graf)


def test_limpieza_valores_nulos_negativos_y_columnas_faltantes(tmp_path: Path) -> None:
    ruta_sucia = tmp_path / "sucio.csv"
    pd.DataFrame(
        [
            {
                "age": None,
                "gender": "",
                "major": "Biology",
                "monthly_income": -300,
                "financial_aid": "invalid",
                "housing": 400,
                "food": -50,
            }
        ]
    ).to_csv(ruta_sucia, index=False)

    df, portafolio, reporte = cargar_csv_estudiantes(ruta_sucia)
    assert reporte.valores_negativos_corregidos >= 2
    assert reporte.valores_nulos_corregidos >= 2
    assert len(reporte.columnas_faltantes_agregadas) > 0
    est = portafolio.estudiantes[0]
    assert est.ingreso_total == 0.0
    assert est.gastos["food"] == 0.0
    assert est.gastos["housing"] == 400.0


def test_csv_vacio_o_inexistente_lanza_error(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        cargar_csv_estudiantes(tmp_path / "no_existe.csv")

    vacio = tmp_path / "vacio.csv"
    vacio.write_text("", encoding="utf-8")
    with pytest.raises(ValueError):
        cargar_csv_estudiantes(vacio)


def test_proyeccion_numpy_y_filtros_pd(tmp_path: Path) -> None:
    proy = proyectar_ahorro_compuesto(100.0, meses=6, tasa_anual=0.12)
    assert len(proy["meses"]) == 6
    assert proy["con_interes"][-1] > proy["sin_interes"][-1]
    assert proyectar_ahorro_compuesto(0.0, meses=6)["meses"] == []

    ruta_csv = tmp_path / "filtro.csv"
    generar_dataset_ejemplo(ruta_csv, cantidad=20, semilla=1)
    df, _, _ = cargar_csv_estudiantes(ruta_csv)
    df_enr = enriquecer_dataframe(df)
    solo_cs = filtrar_dataframe(df_enr, carrera="Computer Science")
    assert all(m == "Computer Science" for m in solo_cs["major"])
