# Análisis de Requisitos, Casos de Borde y Justificación de Paradigmas

## 1. Comprensión del Problema y Análisis de Requisitos

### 1.1 Planteamiento del problema
Los estudiantes universitarios suelen enfrentar ingresos limitados o variables (empleo parcial, apoyo familiar o becas) frente a gastos mensuales distribuidos en vivienda, alimentación, transporte, materiales académicos y consumo discrecional. Sin herramientas de diagnóstico, es difícil identificar qué categorías provocan déficit mensual y qué ajustes generan mayor impacto en la capacidad de ahorro.

### 1.2 Requisitos funcionales
- **RF1 — Carga y saneamiento de datos**: Leer archivos CSV con el esquema *Student Spending Habits Dataset* (`age`, `gender`, `year_in_school`, `major`, `monthly_income`, `financial_aid`, `tuition`, 9 categorías de gasto y `preferred_payment_method`), generando un dataset de ejemplo reproducible si no existe un CSV previo.
- **RF2 — Transformaciones y cálculo de métricas**: Calcular `ingreso_total`, `gasto_mensual`, `gasto_esencial`, `gasto_discrecional`, `ahorro_neto`, `tasa_ahorro_pct` y clasificación de `estado_financiero`.
- **RF3 — Filtros y agregaciones**: Filtrar estudiantes por carrera, año académico, método de pago o déficit; agrupar métricas por categoría y segmentos.
- **RF4 — Motor de recomendaciones**: Evaluar reglas financieras (pauta 50/30/20, alertas de déficit y riesgo crediticio) para emitir recomendaciones accionables.
- **RF5 — Visualización y exportación**: Mostrar tablas formateadas en consola, generar 4 gráficos PNG con Matplotlib y exportar resultados a CSV/TXT.
- **RF6 — Analítica inteligente**: Calcular un puntaje de riesgo 0-100 con factores desglosados, detectar anomalías por categoría (IQR/MAD), estimar metas de ahorro y fondo de emergencia, y construir un plan de acción ordenado por impacto y esfuerzo.
- **RF7 — Plataforma web**: Exponer el análisis en un dashboard Streamlit con filtros combinables, KPIs, diagnósticos, perfiles de riesgo, simulador de interés compuesto y descarga del filtro actual.
- **RF8 — Aplicación de escritorio**: Ofrecer una interfaz Tkinter con pestañas para resumen, tablas (Treeview), diagnóstico, gráficos embebidos y simulador, con menú para abrir CSV o generar datos de ejemplo.
- **RF9 — Robustez y trazabilidad**: Logging centralizado con salida a consola y archivo, saneamiento de datos registrado en `ReporteCarga`, y cobertura de pruebas para reglas, analítica, exportación e interfaces (28 pruebas).

### 1.3 Casos de borde considerados
1. **Ingreso total igual a cero (`monthly_income + financial_aid == 0`)**: Evita `ZeroDivisionError` en el cálculo de `tasa_ahorro_pct` y activa la regla lógica `R01`.
2. **Todos los ingresos y gastos en cero**: Retorna tasa de ahorro `0.0%` en lugar de `-100.0%`.
3. **Valores nulos (`NaN`), texto no numérico o montos negativos en el CSV**: Se coercen a numérico, los nulos se reemplazan por valores seguros y los negativos se acotan a `0.0`, registrando el conteo en `ReporteCarga`.
4. **Columnas faltantes, archivo vacío o inexistente**: Se completan columnas faltantes con valores por defecto o se lanzan excepciones explícitas (`FileNotFoundError`, `ValueError`).
5. **Desviación estándar nula en NumPy**: El cálculo de correlación devuelve `0.0` de forma segura si todos los registros tienen varianza cero.
6. **Cohorte vacía o con una sola categoría uniforme en el detector de anomalías**: Si no hay DataFrame o la categoría tiene rango intercuartílico cero, se usa media ± 2 desviaciones; si la desviación también es cero, no se reporta anomalía. `evaluar_cohorte([])` devuelve un informe vacío y un mensaje descriptivo.
7. **Metas de ahorro sin superávit**: Si no existe ahorro mensual que permita estimar el tiempo del fondo, `meses_para_fondo` es `None` en lugar de producir una división inválida.
8. **Filtros sin resultados en las interfaces**: Las tablas, gráficos y listas muestran estados informativos ("No hay datos...") en lugar de fallar por DataFrames vacíos.
9. **Entorno sin servidor de pantalla**: La prueba de Tkinter se omite automáticamente si `tk.Tk()` lanza `TclError`, manteniendo la suite multiplataforma.

---

## 2. Diseño y Selección de Paradigmas en Python

Python permite integrar de forma coherente los tres paradigmas evaluados en el curso:

| Paradigma | Módulo en el proyecto | Conceptos aplicados | Justificación técnica |
| :--- | :--- | :--- | :--- |
| **Multiparadigma / POO e Imperativo** | `src/modelos/estudiante.py`, `main.py` | Clases (`Estudiante`, `PortafolioEstudiantes`, `DiagnosticoFinanciero`), encapsulamiento, propiedades, diccionarios, listas, condicionales y bucles `while`/`for`. | Modela entidades del dominio financiero con estado e invariantes limpias, y controla la interacción paso a paso en el menú de consola. |
| **Funcional** | `src/paradigmas/funcional.py` | Funciones puras, expresiones `lambda`, `map`, `filter`, `functools.reduce`, `sorted(..., key=lambda ...)`, composición de funciones e inmutabilidad. | Permite filtrar, transformar y agregar colecciones de estudiantes sin efectos secundarios ni mutación de los objetos originales. |
| **Lógico (Basado en reglas)** | `src/paradigmas/logico.py` | Hechos observados (`HechosFinancieros`), base declarativa de reglas (`ReglaLogica`) y motor de inferencia (`MotorInferenciaFinanciera`). | Desacopla el conocimiento financiero (reglas `R01`–`R08`) del flujo de control; facilita auditar, probar o ampliar nuevas reglas de diagnóstico. |

Complementariamente, **Pandas** (`src/analisis/procesador_pd.py`) aporta transformaciones tabulares y agrupaciones `groupby`, mientras **NumPy** (`src/analisis/estadisticas_np.py`) realiza cálculos vectorizados de estadística descriptiva, percentiles, correlaciones y proyección de interés compuesto.

La capa **transversal de analítica e interfaces** (`src/analisis/recomendador_inteligente.py`, `src/utils/logging_config.py`, `app_streamlit.py`, `app_tkinter.py`) mantiene el mismo enfoque: objetos inmutables para los resultados (`PerfilRiesgo`, `AnomaliaGasto`, `AccionPrioritaria`), funciones puras para el puntaje y las metas, y `reduce`/`sorted` para agregar el potencial de ahorro de la cohorte. Las interfaces solo consumen ese núcleo, de modo que la lógica financiera no se duplica entre consola, web y escritorio.

---

## 3. Verificación

La suite `pytest` contiene 28 pruebas distribuidas en modelos, paradigma funcional, motor lógico, análisis con Pandas/NumPy, recomendador inteligente, infraestructura (logging/exportación) e interfaces (Streamlit `AppTest` y Tkinter). Todas las pruebas pasan con:

```powershell
.\.venv\Scripts\python.exe -m pytest -v tests
```
