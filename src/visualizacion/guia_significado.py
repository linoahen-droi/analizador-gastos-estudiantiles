"""Contenido explicativo estructurado para el apartado '¿Qué significa?' del panel."""

from __future__ import annotations


GLOSARIO_INDICADORES: list[dict[str, str]] = [
    {
        "termino": "Ingreso total mensual",
        "formula": "monthly_income + financial_aid",
        "significado": "Suma el salario o mesada mensual del estudiante más becas o ayuda financiera prorrateada.",
        "ejemplo": "Si ingresas $900 de trabajo y $300 de beca, tu ingreso total es $1,200/mes.",
    },
    {
        "termino": "Gasto operativo mensual",
        "formula": "Suma de las 9 categorías de gasto",
        "significado": "Incluye vivienda, alimentación, transporte, libros, entretenimiento, cuidado personal, tecnología, salud y varios.",
        "ejemplo": "Sirve para saber exactamente cuánto dinero sale cada mes.",
    },
    {
        "termino": "Ahorro neto y Tasa de ahorro (%)",
        "formula": "(Ingreso total - Gasto mensual) / Ingreso total × 100",
        "significado": "Muestra cuánto dinero sobra (superávit) o falta (déficit) al final del mes en dólares y en porcentaje.",
        "ejemplo": "Una tasa >= 20% cumple la meta ideal de la regla 50/30/20; negativa indica déficit.",
    },
    {
        "termino": "Puntaje de riesgo financiero (0–100)",
        "formula": "Modelo ponderado (déficit, tasa de ahorro, discrecionales, crédito y anomalías)",
        "significado": "Clasifica el riesgo en BAJO (<25), MODERADO (25–49), ALTO (50–74) y CRÍTICO (>=75).",
        "ejemplo": "Un puntaje de 78/100 alerta riesgo alto de endeudamiento y prioriza recortes urgentes.",
    },
    {
        "termino": "Detección de anomalías (IQR)",
        "formula": "Umbral superior = Q3 + 1.5 × (Q3 - Q1)",
        "significado": "Compara cada categoría de gasto del estudiante contra el resto del grupo para hallar consumos atípicos.",
        "ejemplo": "Si la mayoría gasta ~$120 en entretenimiento y alguien gasta $290, se marca como gasto atípico.",
    },
    {
        "termino": "Correlación ingreso-ahorro",
        "formula": "Coeficiente de Pearson (NumPy corrcoef)",
        "significado": "Mide de -1 a +1 si quienes ganan más realmente logran ahorrar más.",
        "ejemplo": "Un valor positivo cercano a +0.7 indica que aumentar ingresos suele traducirse en mayor ahorro.",
    },
]


ESTADOS_SALUD_GUIA: list[dict[str, str]] = [
    {
        "estado": "SALUDABLE",
        "criterio": "Tasa de ahorro >= 20%",
        "color": "#16A34A",
        "significado": "Finanzas equilibradas con buen margen para fondo de emergencia o inversión.",
    },
    {
        "estado": "ESTABLE",
        "criterio": "Tasa de ahorro entre 10% y 19.9%",
        "color": "#1D4ED8",
        "significado": "Cubre sus gastos sin apuros, pero puede optimizar gastos discrecionales para llegar al 20%.",
    },
    {
        "estado": "EN RIESGO",
        "criterio": "Ahorro entre 0% y 9.9% o gasto discrecional > 35%",
        "color": "#F59E0B",
        "significado": "Margen muy estrecho: cualquier imprevisto (salud, libros, transporte) podría llevarlo a déficit.",
    },
    {
        "estado": "CRÍTICO",
        "criterio": "Ahorro neto < $0 o sin ingresos registrados",
        "color": "#DC2626",
        "significado": "Gasta más de lo que ingresa; requiere ajuste inmediato y evitar financiamiento con tarjeta de crédito.",
    },
]


REGLAS_LOGICAS_GUIA: list[dict[str, str]] = [
    {"codigo": "R01", "prioridad": "ALTA", "titulo": "Sin ingresos registrados", "detalle": "Se activa cuando ingreso_total <= 0 para advertir dependencia total o falta de registro."},
    {"codigo": "R02", "prioridad": "ALTA", "titulo": "Déficit financiero mensual", "detalle": "Se activa si ahorro_neto < 0 y señala exactamente la categoría más pesada a recortar."},
    {"codigo": "R03", "prioridad": "ALTA", "titulo": "Riesgo con tarjeta de crédito", "detalle": "Se activa si paga con Credit Card y no tiene superávit mensual."},
    {"codigo": "R04", "prioridad": "MEDIA", "titulo": "Discrecionales > 30%", "detalle": "Aplica la pauta 50/30/20: ocio, tecnología, cuidado personal y varios superan el 30%."},
    {"codigo": "R05", "prioridad": "MEDIA", "titulo": "Esenciales > 55%", "detalle": "Advierte sobrecarga en vivienda, alimentación o transporte respecto del ingreso."},
    {"codigo": "R06", "prioridad": "MEDIA", "titulo": "Entretenimiento > 12%", "detalle": "Detecta exceso en ocio y suscripciones digitales."},
    {"codigo": "R07", "prioridad": "MEDIA", "titulo": "Ahorro bajo (< 10%)", "detalle": "Sugiere automatizar al menos el 10% del ingreso apenas se reciba."},
    {"codigo": "R08", "prioridad": "BAJA", "titulo": "Ahorro sobresaliente (>= 20%)", "detalle": "Reconoce buena disciplina y orienta a construir un fondo de emergencia."},
]


PARADIGMAS_GUIA: list[dict[str, str]] = [
    {
        "paradigma": "Orientado a Objetos + Imperativo",
        "archivo": "src/modelos/estudiante.py · src/auth/gestor_usuarios.py · main.py",
        "uso": "Modela Estudiante, PortafolioEstudiantes, DiagnosticoFinanciero y GestorUsuarios con clases, propiedades, bucles y control de sesión.",
    },
    {
        "paradigma": "Funcional",
        "archivo": "src/paradigmas/funcional.py",
        "uso": "Usa funciones puras, expresiones lambda, filter, map, functools.reduce y sorted sin mutar los objetos originales.",
    },
    {
        "paradigma": "Lógico (Basado en reglas)",
        "archivo": "src/paradigmas/logico.py",
        "uso": "Convierte cada perfil en HechosFinancieros y evalúa cláusulas declarativas R01–R08 en MotorInferenciaFinanciera.",
    },
    {
        "paradigma": "Ciencia de Datos (Pandas / NumPy / Matplotlib)",
        "archivo": "src/analisis/procesador_pd.py · estadisticas_np.py · graficos.py",
        "uso": "Enriquece columnas con apply(lambda ...), agrupa con groupby, calcula percentiles/correlación/interés compuesto y genera gráficos.",
    },
]
