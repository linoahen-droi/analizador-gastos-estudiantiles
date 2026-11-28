"""Cargador, validador y limpiador de datasets financieros estudiantiles."""

from __future__ import annotations

from dataclasses import dataclass
import logging
from pathlib import Path
import numpy as np
import pandas as pd

from src.modelos.estudiante import (
    CATEGORIAS_GASTO,
    Estudiante,
    PortafolioEstudiantes,
)


logger = logging.getLogger(__name__)


COLUMNAS_DEMOGRAFICAS: tuple[str, ...] = (
    "age",
    "gender",
    "year_in_school",
    "major",
    "monthly_income",
    "financial_aid",
    "tuition",
    "preferred_payment_method",
)


@dataclass
class ReporteCarga:
    """Resume el resultado de la carga y sanitización del archivo CSV."""

    ruta_archivo: str
    registros_totales: int
    registros_validos: int
    valores_nulos_corregidos: int
    valores_negativos_corregidos: int
    columnas_faltantes_agregadas: list[str]


def _limpiar_texto(valor: object, defecto: str = "No especificado") -> str:
    """Normaliza cadenas de texto provenientes del CSV."""
    if pd.isna(valor):
        return defecto
    texto = str(valor).strip()
    return texto if texto else defecto


def cargar_csv_estudiantes(ruta_csv: str | Path) -> tuple[pd.DataFrame, PortafolioEstudiantes, ReporteCarga]:
    """Carga un CSV con el esquema Student Spending Habits, limpia casos de borde
    y construye tanto el DataFrame como el PortafolioEstudiantes.
    """
    ruta = Path(ruta_csv)
    logger.info("Iniciando carga del dataset '%s'", ruta)
    if not ruta.exists():
        logger.error("No se encontró el archivo de datos: %s", ruta)
        raise FileNotFoundError(f"No se encontró el archivo de datos: {ruta}")

    try:
        df_raw = pd.read_csv(ruta)
    except pd.errors.EmptyDataError as exc:
        logger.error("El archivo CSV está vacío: %s", ruta)
        raise ValueError(f"El archivo CSV está vacío: {ruta}") from exc

    if df_raw.empty:
        logger.error("El archivo CSV no contiene filas de datos: %s", ruta)
        raise ValueError(f"El archivo CSV no contiene filas de datos: {ruta}")

    df = df_raw.copy()
    if "Unnamed: 0" in df.columns:
        df = df.drop(columns=["Unnamed: 0"])

    columnas_faltantes: list[str] = []
    nulos_corregidos = 0
    negativos_corregidos = 0

    for col in COLUMNAS_DEMOGRAFICAS + CATEGORIAS_GASTO:
        if col not in df.columns:
            columnas_faltantes.append(col)
            if col in ("gender", "year_in_school", "major", "preferred_payment_method"):
                df[col] = "No especificado"
            elif col == "age":
                df[col] = 20
            else:
                df[col] = 0.0

    columnas_numericas = ("age", "monthly_income", "financial_aid", "tuition") + CATEGORIAS_GASTO
    for col in columnas_numericas:
        serie_num = pd.to_numeric(df[col], errors="coerce")
        nulos_col = int(serie_num.isna().sum())
        nulos_corregidos += nulos_col
        relleno = 20.0 if col == "age" else 0.0
        serie_num = serie_num.fillna(relleno)

        negativos_col = int((serie_num < 0).sum())
        negativos_corregidos += negativos_col
        serie_num = serie_num.clip(lower=0.0)

        df[col] = serie_num.astype(int) if col == "age" else serie_num.astype(float).round(2)

    for col_txt in ("gender", "year_in_school", "major", "preferred_payment_method"):
        nulos_txt = int(df[col_txt].isna().sum())
        nulos_corregidos += nulos_txt
        df[col_txt] = df[col_txt].apply(_limpiar_texto)

    if "id_estudiante" not in df.columns:
        df.insert(0, "id_estudiante", range(1, len(df) + 1))

    portafolio = PortafolioEstudiantes()
    for _, fila in df.iterrows():
        gastos_dict = {cat: float(fila[cat]) for cat in CATEGORIAS_GASTO}
        est = Estudiante(
            id_estudiante=int(fila["id_estudiante"]),
            edad=int(fila["age"]),
            genero=str(fila["gender"]),
            anio_estudio=str(fila["year_in_school"]),
            carrera=str(fila["major"]),
            ingreso_mensual=float(fila["monthly_income"]),
            ayuda_financiera=float(fila["financial_aid"]),
            matricula=float(fila["tuition"]),
            gastos=gastos_dict,
            metodo_pago=str(fila["preferred_payment_method"]),
        )
        portafolio.agregar(est)

    if nulos_corregidos or negativos_corregidos or columnas_faltantes:
        logger.warning(
            "Saneamiento aplicado: %d nulos, %d negativos, %d columnas faltantes",
            nulos_corregidos,
            negativos_corregidos,
            len(columnas_faltantes),
        )

    reporte = ReporteCarga(
        ruta_archivo=str(ruta),
        registros_totales=len(df_raw),
        registros_validos=portafolio.total(),
        valores_nulos_corregidos=nulos_corregidos,
        valores_negativos_corregidos=negativos_corregidos,
        columnas_faltantes_agregadas=columnas_faltantes,
    )
    logger.info("Carga finalizada: %d registros válidos", reporte.registros_validos)
    return df, portafolio, reporte


def generar_dataset_ejemplo(
    ruta_salida: str | Path,
    cantidad: int = 120,
    semilla: int = 42,
) -> Path:
    """Genera un dataset sintético realista compatible con Student Spending Habits."""
    rng = np.random.default_rng(semilla)
    ruta = Path(ruta_salida)
    ruta.parent.mkdir(parents=True, exist_ok=True)

    generos = ["Female", "Male", "Non-binary"]
    anios = ["Freshman", "Sophomore", "Junior", "Senior"]
    carreras = ["Computer Science", "Engineering", "Psychology", "Biology", "Economics"]
    metodos = ["Debit Card", "Credit Card", "Mobile Payment App", "Cash"]

    registros: list[dict[str, object]] = []
    for i in range(cantidad):
        anio = str(rng.choice(anios))
        edad_base = {"Freshman": 18, "Sophomore": 19, "Junior": 21, "Senior": 22}[anio]
        edad = int(edad_base + rng.integers(0, 3))
        carrera = str(rng.choice(carreras))
        genero = str(rng.choice(generos, p=[0.48, 0.47, 0.05]))
        metodo = str(rng.choice(metodos, p=[0.38, 0.27, 0.25, 0.10]))

        # Ingresos y ayuda financiera con variabilidad real (incluyendo algunos ingresos 0)
        if i == 10:
            ingreso_mensual = 0.0
            ayuda = 950.0
        elif i == 25:
            ingreso_mensual = 0.0
            ayuda = 0.0
        else:
            ingreso_mensual = float(np.round(rng.uniform(550, 1950), 2))
            ayuda = float(np.round(rng.choice([0, 200, 400, 650, 850], p=[0.35, 0.25, 0.2, 0.12, 0.08]), 2))

        matricula = float(np.round(rng.uniform(2800, 6200), 2))
        housing = float(np.round(rng.uniform(350, 880), 2))
        food = float(np.round(rng.uniform(160, 460), 2))
        transportation = float(np.round(rng.uniform(45, 210), 2))
        books = float(np.round(rng.uniform(30, 180), 2))
        entertainment = float(np.round(rng.uniform(40, 290), 2))
        personal_care = float(np.round(rng.uniform(25, 130), 2))
        technology = float(np.round(rng.uniform(30, 240), 2))
        health = float(np.round(rng.uniform(25, 160), 2))
        misc = float(np.round(rng.uniform(20, 150), 2))

        # Perfil de alto ahorro controlado
        if i % 15 == 0 and i != 25:
            ingreso_mensual = float(np.round(rng.uniform(1600, 2200), 2))
            housing = 380.0
            entertainment = 45.0
            technology = 35.0
            misc = 25.0

        registros.append(
            {
                "age": edad,
                "gender": genero,
                "year_in_school": anio,
                "major": carrera,
                "monthly_income": ingreso_mensual,
                "financial_aid": ayuda,
                "tuition": matricula,
                "housing": housing,
                "food": food,
                "transportation": transportation,
                "books_supplies": books,
                "entertainment": entertainment,
                "personal_care": personal_care,
                "technology": technology,
                "health_wellness": health,
                "miscellaneous": misc,
                "preferred_payment_method": metodo,
            }
        )

    df = pd.DataFrame(registros)
    df.to_csv(ruta, index=False, encoding="utf-8")
    logger.info("Dataset sintético generado en '%s' con %d registros (semilla=%d)", ruta, cantidad, semilla)
    return ruta
