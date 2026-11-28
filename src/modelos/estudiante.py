"""Modelos de dominio orientados a objetos para el análisis de gastos estudiantiles."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


CATEGORIAS_GASTO: tuple[str, ...] = (
    "housing",
    "food",
    "transportation",
    "books_supplies",
    "entertainment",
    "personal_care",
    "technology",
    "health_wellness",
    "miscellaneous",
)

CATEGORIAS_ESENCIALES: tuple[str, ...] = (
    "housing",
    "food",
    "transportation",
    "books_supplies",
    "health_wellness",
)

CATEGORIAS_DISCRECIONALES: tuple[str, ...] = (
    "entertainment",
    "personal_care",
    "technology",
    "miscellaneous",
)

NOMBRES_CATEGORIAS_ES: dict[str, str] = {
    "housing": "Vivienda",
    "food": "Alimentación",
    "transportation": "Transporte",
    "books_supplies": "Libros y útiles",
    "entertainment": "Entretenimiento",
    "personal_care": "Cuidado personal",
    "technology": "Tecnología",
    "health_wellness": "Salud y bienestar",
    "miscellaneous": "Otros gastos",
}


@dataclass(frozen=True)
class Recomendacion:
    """Representa una recomendación generada por el motor lógico."""

    codigo: str
    prioridad: str
    regla: str
    mensaje: str
    ahorro_potencial: float = 0.0


@dataclass
class DiagnosticoFinanciero:
    """Resultado integral del diagnóstico financiero de un estudiante."""

    id_estudiante: int
    estado_salud: str
    tasa_ahorro_pct: float
    pct_esenciales: float
    pct_discrecionales: float
    recomendaciones: list[Recomendacion] = field(default_factory=list)


@dataclass
class Estudiante:
    """Representa el perfil financiero mensual de un estudiante universitario."""

    id_estudiante: int
    edad: int
    genero: str
    anio_estudio: str
    carrera: str
    ingreso_mensual: float
    ayuda_financiera: float
    matricula: float
    gastos: dict[str, float]
    metodo_pago: str

    def __post_init__(self) -> None:
        """Normaliza valores de gastos para garantizar integridad de datos."""
        gastos_limpios: dict[str, float] = {}
        for categoria in CATEGORIAS_GASTO:
            valor = float(self.gastos.get(categoria, 0.0))
            gastos_limpios[categoria] = max(0.0, valor)
        self.gastos = gastos_limpios
        self.ingreso_mensual = max(0.0, float(self.ingreso_mensual))
        self.ayuda_financiera = max(0.0, float(self.ayuda_financiera))
        self.matricula = max(0.0, float(self.matricula))

    @property
    def ingreso_total(self) -> float:
        """Calcula el ingreso mensual total incluyendo ayuda financiera."""
        return round(self.ingreso_mensual + self.ayuda_financiera, 2)

    @property
    def gasto_mensual(self) -> float:
        """Suma todos los gastos operativos mensuales del estudiante."""
        return round(sum(self.gastos.values()), 2)

    @property
    def gasto_esencial(self) -> float:
        """Suma las categorías consideradas esenciales."""
        return round(sum(self.gastos[cat] for cat in CATEGORIAS_ESENCIALES), 2)

    @property
    def gasto_discrecional(self) -> float:
        """Suma las categorías consideradas discrecionales u opcionales."""
        return round(sum(self.gastos[cat] for cat in CATEGORIAS_DISCRECIONALES), 2)

    @property
    def ahorro_neto(self) -> float:
        """Calcula el saldo mensual disponible tras cubrir gastos operativos."""
        return round(self.ingreso_total - self.gasto_mensual, 2)

    def tasa_ahorro(self) -> float:
        """Calcula el porcentaje de ahorro respecto al ingreso total.

        Maneja explícitamente el caso de borde cuando el ingreso total es 0.
        """
        if self.ingreso_total <= 0.0:
            return 0.0 if self.gasto_mensual == 0.0 else -100.0
        return round((self.ahorro_neto / self.ingreso_total) * 100.0, 2)

    def categoria_mayor_gasto(self) -> tuple[str, float]:
        """Devuelve la categoría con mayor gasto y su monto."""
        categoria_max = max(self.gastos.items(), key=lambda item: item[1])
        return categoria_max[0], round(categoria_max[1], 2)

    def a_diccionario(self) -> dict[str, Any]:
        """Serializa el perfil del estudiante a un diccionario plano."""
        base: dict[str, Any] = {
            "id_estudiante": self.id_estudiante,
            "age": self.edad,
            "gender": self.genero,
            "year_in_school": self.anio_estudio,
            "major": self.carrera,
            "monthly_income": self.ingreso_mensual,
            "financial_aid": self.ayuda_financiera,
            "tuition": self.matricula,
            "preferred_payment_method": self.metodo_pago,
            "ingreso_total": self.ingreso_total,
            "gasto_mensual": self.gasto_mensual,
            "gasto_esencial": self.gasto_esencial,
            "gasto_discrecional": self.gasto_discrecional,
            "ahorro_neto": self.ahorro_neto,
            "tasa_ahorro_pct": self.tasa_ahorro(),
        }
        base.update(self.gastos)
        return base


class PortafolioEstudiantes:
    """Contenedor orientado a objetos para gestionar colecciones de estudiantes."""

    def __init__(self, estudiantes: list[Estudiante] | None = None) -> None:
        self._estudiantes: list[Estudiante] = list(estudiantes or [])

    def agregar(self, estudiante: Estudiante) -> None:
        """Agrega un estudiante al portafolio."""
        self._estudiantes.append(estudiante)

    @property
    def estudiantes(self) -> list[Estudiante]:
        """Retorna una copia de la lista de estudiantes."""
        return list(self._estudiantes)

    def total(self) -> int:
        """Devuelve la cantidad total de estudiantes registrados."""
        return len(self._estudiantes)

    def buscar_por_id(self, id_estudiante: int) -> Estudiante | None:
        """Busca un estudiante por su identificador mediante iteración segura."""
        for est in self._estudiantes:
            if est.id_estudiante == id_estudiante:
                return est
        return None
