"""Módulo del Paradigma Lógico (Motor de Inferencia Basado en Reglas).

Modela el conocimiento financiero mediante hechos observados sobre el estudiante
y un conjunto declarativo de reglas lógicas evaluables con prioridades.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from src.modelos.estudiante import (
    DiagnosticoFinanciero,
    Estudiante,
    NOMBRES_CATEGORIAS_ES,
    Recomendacion,
)


@dataclass(frozen=True)
class HechosFinancieros:
    """Base de hechos derivada del perfil de un estudiante."""

    id_estudiante: int
    ingreso_total: float
    gasto_mensual: float
    ahorro_neto: float
    tasa_ahorro_pct: float
    pct_esenciales: float
    pct_discrecionales: float
    pct_entretenimiento: float
    pct_alimentacion: float
    categoria_top: str
    monto_categoria_top: float
    metodo_pago: str


@dataclass(frozen=True)
class ReglaLogica:
    """Representa una cláusula lógica (condición -> conclusión/recomendación)."""

    codigo: str
    nombre: str
    prioridad: str
    condicion: Callable[[HechosFinancieros], bool]
    generar_mensaje: Callable[[HechosFinancieros], str]
    estimar_ahorro: Callable[[HechosFinancieros], float]


def extraer_hechos(estudiante: Estudiante) -> HechosFinancieros:
    """Construye la base de hechos normalizada evitando divisiones por cero."""
    ingreso = estudiante.ingreso_total
    gasto = estudiante.gasto_mensual
    base_porcentual = ingreso if ingreso > 0 else (gasto if gasto > 0 else 1.0)

    pct_esenciales = round((estudiante.gasto_esencial / base_porcentual) * 100.0, 2)
    pct_discrecionales = round((estudiante.gasto_discrecional / base_porcentual) * 100.0, 2)
    pct_entretenimiento = round((estudiante.gastos["entertainment"] / base_porcentual) * 100.0, 2)
    pct_alimentacion = round((estudiante.gastos["food"] / base_porcentual) * 100.0, 2)
    cat_top, monto_top = estudiante.categoria_mayor_gasto()

    return HechosFinancieros(
        id_estudiante=estudiante.id_estudiante,
        ingreso_total=ingreso,
        gasto_mensual=gasto,
        ahorro_neto=estudiante.ahorro_neto,
        tasa_ahorro_pct=estudiante.tasa_ahorro(),
        pct_esenciales=pct_esenciales,
        pct_discrecionales=pct_discrecionales,
        pct_entretenimiento=pct_entretenimiento,
        pct_alimentacion=pct_alimentacion,
        categoria_top=cat_top,
        monto_categoria_top=monto_top,
        metodo_pago=estudiante.metodo_pago,
    )


def construir_reglas_por_defecto() -> list[ReglaLogica]:
    """Define la base de conocimiento lógico basada en la regla 50/30/20."""
    return [
        ReglaLogica(
            codigo="R01",
            nombre="Ausencia de ingresos registrados",
            prioridad="ALTA",
            condicion=lambda h: h.ingreso_total <= 0.0,
            generar_mensaje=lambda h: (
                "No registra ingresos ni ayuda financiera (>0). Verifique fuentes de ingreso "
                "o becas disponibles para sostener el gasto mensual de "
                f"${h.gasto_mensual:.2f}."
            ),
            estimar_ahorro=lambda h: 0.0,
        ),
        ReglaLogica(
            codigo="R02",
            nombre="Déficit financiero mensual",
            prioridad="ALTA",
            condicion=lambda h: h.ingreso_total > 0.0 and h.ahorro_neto < 0.0,
            generar_mensaje=lambda h: (
                f"Presenta un déficit mensual de ${abs(h.ahorro_neto):.2f}. "
                f"Reduzca primero la categoría '{NOMBRES_CATEGORIAS_ES.get(h.categoria_top, h.categoria_top)}' "
                f"(${h.monto_categoria_top:.2f}) y gastos discrecionales."
            ),
            estimar_ahorro=lambda h: round(min(abs(h.ahorro_neto), h.gasto_mensual * 0.25), 2),
        ),
        ReglaLogica(
            codigo="R03",
            nombre="Riesgo de endeudamiento con tarjeta de crédito",
            prioridad="ALTA",
            condicion=lambda h: h.metodo_pago.strip().lower() == "credit card" and h.ahorro_neto <= 0.0,
            generar_mensaje=lambda h: (
                "Usa tarjeta de crédito como método principal sin superávit mensual; "
                "migre compras diarias a débito o efectivo para evitar intereses."
            ),
            estimar_ahorro=lambda h: round(h.gasto_mensual * 0.05, 2),
        ),
        ReglaLogica(
            codigo="R04",
            nombre="Gasto discrecional superior al umbral 30%",
            prioridad="MEDIA",
            condicion=lambda h: h.ingreso_total > 0.0 and h.pct_discrecionales > 30.0,
            generar_mensaje=lambda h: (
                f"Los gastos discrecionales representan el {h.pct_discrecionales:.1f}% del ingreso "
                "(límite sugerido 30%). Establezca un tope semanal en ocio y compras no esenciales."
            ),
            estimar_ahorro=lambda h: round(
                max(0.0, (h.pct_discrecionales - 30.0) / 100.0 * h.ingreso_total), 2
            ),
        ),
        ReglaLogica(
            codigo="R05",
            nombre="Gasto esencial elevado (>55%)",
            prioridad="MEDIA",
            condicion=lambda h: h.ingreso_total > 0.0 and h.pct_esenciales > 55.0,
            generar_mensaje=lambda h: (
                f"Los gastos esenciales consumen el {h.pct_esenciales:.1f}% del ingreso "
                "(referencia 50%). Evalúe vivienda compartida, plan de comidas o transporte estudiantil."
            ),
            estimar_ahorro=lambda h: round(h.ingreso_total * 0.06, 2),
        ),
        ReglaLogica(
            codigo="R06",
            nombre="Entretenimiento por encima del 12%",
            prioridad="MEDIA",
            condicion=lambda h: h.ingreso_total > 0.0 and h.pct_entretenimiento > 12.0,
            generar_mensaje=lambda h: (
                f"El rubro entretenimiento alcanza {h.pct_entretenimiento:.1f}% del ingreso. "
                "Audite suscripciones digitales y salidas recreativas para liberar ahorro."
            ),
            estimar_ahorro=lambda h: round(
                max(0.0, (h.pct_entretenimiento - 10.0) / 100.0 * h.ingreso_total), 2
            ),
        ),
        ReglaLogica(
            codigo="R07",
            nombre="Tasa de ahorro por debajo de la meta (10%)",
            prioridad="MEDIA",
            condicion=lambda h: h.ingreso_total > 0.0 and 0.0 <= h.tasa_ahorro_pct < 10.0,
            generar_mensaje=lambda h: (
                f"Su tasa de ahorro es {h.tasa_ahorro_pct:.1f}% (< 10%). "
                "Automatice una transferencia fija del 10% apenas reciba sus ingresos."
            ),
            estimar_ahorro=lambda h: round(
                max(0.0, h.ingreso_total * 0.10 - h.ahorro_neto), 2
            ),
        ),
        ReglaLogica(
            codigo="R08",
            nombre="Capacidad de ahorro saludable (>=20%)",
            prioridad="BAJA",
            condicion=lambda h: h.ingreso_total > 0.0 and h.tasa_ahorro_pct >= 20.0,
            generar_mensaje=lambda h: (
                f"Excelente disciplina: ahorra el {h.tasa_ahorro_pct:.1f}% (${h.ahorro_neto:.2f}/mes). "
                "Destine este excedente a un fondo de emergencia (3-6 meses) o cuenta remunerada."
            ),
            estimar_ahorro=lambda h: 0.0,
        ),
    ]


class MotorInferenciaFinanciera:
    """Motor lógico que evalúa reglas declarativas sobre hechos estudiantiles."""

    def __init__(self, reglas: list[ReglaLogica] | None = None) -> None:
        self.reglas: list[ReglaLogica] = reglas if reglas is not None else construir_reglas_por_defecto()

    @staticmethod
    def _inferir_estado_salud(hechos: HechosFinancieros) -> str:
        """Determina el estado de salud financiera a partir de los hechos."""
        if hechos.ingreso_total <= 0.0 or hechos.ahorro_neto < 0.0:
            return "CRÍTICO"
        if hechos.tasa_ahorro_pct < 10.0 or hechos.pct_discrecionales > 35.0:
            return "EN RIESGO"
        if hechos.tasa_ahorro_pct < 20.0:
            return "ESTABLE"
        return "SALUDABLE"

    def diagnosticar(self, estudiante: Estudiante) -> DiagnosticoFinanciero:
        """Ejecuta el encadenamiento hacia adelante sobre un estudiante."""
        hechos = extraer_hechos(estudiante)
        recomendaciones: list[Recomendacion] = [
            Recomendacion(
                codigo=regla.codigo,
                prioridad=regla.prioridad,
                regla=regla.nombre,
                mensaje=regla.generar_mensaje(hechos),
                ahorro_potencial=regla.estimar_ahorro(hechos),
            )
            for regla in self.reglas
            if regla.condicion(hechos)
        ]

        if not recomendaciones:
            recomendaciones.append(
                Recomendacion(
                    codigo="R00",
                    prioridad="BAJA",
                    regla="Equilibrio financiero general",
                    mensaje="Sus finanzas mantienen equilibrio básico; continúe registrando gastos mensuales.",
                    ahorro_potencial=0.0,
                )
            )

        return DiagnosticoFinanciero(
            id_estudiante=estudiante.id_estudiante,
            estado_salud=self._inferir_estado_salud(hechos),
            tasa_ahorro_pct=hechos.tasa_ahorro_pct,
            pct_esenciales=hechos.pct_esenciales,
            pct_discrecionales=hechos.pct_discrecionales,
            recomendaciones=recomendaciones,
        )

    def diagnosticar_lote(self, estudiantes: list[Estudiante]) -> list[DiagnosticoFinanciero]:
        """Diagnostica una colección completa de estudiantes."""
        return [self.diagnosticar(est) for est in estudiantes]
