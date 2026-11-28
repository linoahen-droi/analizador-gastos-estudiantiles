# Informe Final — Analizador de Gastos Estudiantiles y Ahorro

**Proyecto final de Lenguaje de Programación** · Python multiparadigma · Pandas · NumPy · Matplotlib · Streamlit · Tkinter

---

## 1. Resumen ejecutivo

Se desarrolló un sistema integral para analizar los hábitos de gasto de estudiantes universitarios, detectar déficit mensual, proyectar ahorro y generar recomendaciones personalizadas. La solución integra los tres paradigmas estudiados (orientado a objetos, funcional y lógico) y añade una capa de **analítica inteligente** que cuantifica el riesgo financiero, detecta gastos atípicos y construye planes de acción priorizados.

El sistema puede utilizarse desde tres interfaces que comparten el mismo núcleo: **consola** (modo automático y menú), **plataforma web** (Streamlit) y **aplicación de escritorio** (Tkinter). Con el dataset incluido de 120 registros, el riesgo promedio del grupo es de **≈50/100**, con 25 estudiantes en nivel **CRÍTICO** y 54 en **ALTO**; el potencial de ahorro mensual detectado supera los **$114,000** considerando los planes de acción.

---

## 2. Planteamiento del problema

Los estudiantes universitarios presentan ingresos limitados o variables (empleo parcial, apoyo familiar, becas) frente a gastos obligatorios y discrecionales. Sin herramientas de diagnóstico resulta difícil responder:

- ¿Qué categorías generan el déficit mensual?
- ¿Qué estudiantes requieren intervención prioritaria?
- ¿Cuánto deberían ahorrar y en cuánto tiempo alcanzar un fondo de emergencia?
- ¿Qué recomendaciones tienen mayor impacto y menor esfuerzo?

El proyecto responde estas preguntas con un pipeline reproducible, auditable y extensible.

---

## 3. Metodología y arquitectura

### 3.1 Estructura por capas

| Capa | Módulos | Responsabilidad |
| :--- | :--- | :--- |
| Dominio | `src/modelos/estudiante.py` | Entidades `Estudiante`, `PortafolioEstudiantes`, `DiagnosticoFinanciero`, `Recomendacion` con invariantes e invariables. |
| Datos | `src/datos/cargador.py` | Carga CSV, saneamiento de nulos/negativos, columnas faltantes, IDs y logging. |
| Paradigmas | `src/paradigmas/funcional.py`, `logico.py` | Filtrado/agregación pura y motor de inferencia con reglas R01–R08. |
| Analítica | `src/analisis/procesador_pd.py`, `estadisticas_np.py`, `recomendador_inteligente.py` | Transformaciones, estadística vectorizada, riesgo, anomalías y planes de acción. |
| Presentación | `src/visualizacion/*`, `main.py`, `app_streamlit.py`, `app_tkinter.py` | Consola, reportes, gráficos, dashboard web y escritorio. |
| Soporte | `src/utils/logging_config.py`, `tests/` | Trazabilidad y verificación automática. |

### 3.2 Flujo de procesamiento

1. **Carga y saneamiento**: si no existe `data/student_spending.csv`, se genera una muestra sintética reproducible (120 registros, semilla 42). Se corrigen nulos, negativos y columnas ausentes, registrando cada ajuste en `ReporteCarga`.
2. **Enriquecimiento**: se calculan `ingreso_total`, `gasto_mensual`, `gasto_esencial`, `gasto_discrecional`, `ahorro_neto`, `tasa_ahorro_pct`, porcentajes 50/30/20, categoría de mayor gasto y `estado_financiero`.
3. **Diagnóstico lógico**: el motor evalúa reglas `R01`–`R08` (sin ingresos, déficit, riesgo con tarjeta, discrecionales >30%, esenciales >55%, entretenimiento >12%, ahorro <10% y ahorro ≥20%).
4. **Analítica inteligente**: se calcula el puntaje de riesgo con factores acotados, se detectan anomalías por IQR frente a la cohorte, se estima la meta de ahorro al 20% y el fondo de emergencia de 4 meses, y se genera un plan de acción ordenado por impacto y esfuerzo.
5. **Visualización y exportación**: tablas en consola, 4 gráficos PNG, CSV enriquecido, diagnósticos, perfiles de riesgo y resumen ejecutivo.

---

## 4. Fundamentación de paradigmas

- **Orientado a objetos / imperativo**: `Estudiante` encapsula estado e invariantes mediante `__post_init__` y `@property`; `PortafolioEstudiantes` gestiona la colección; `MotorInferenciaFinanciera` y `AplicacionTk` modelan comportamiento. `main.py` controla el flujo con bucles `while` y condicionales.
- **Funcional**: `filtrar_estudiantes`, `transformar_estudiantes`, `ordenar_por_metrica`, `componer`, `calcular_resumen_reduce` y `totales_por_categoria_funcional` usan `lambda`, `map`, `filter`, `reduce` y `sorted` sin mutar las entradas.
- **Lógico**: `HechosFinancieros` + `ReglaLogica` implementan encadenamiento hacia adelante; las reglas son declarativas, auditables y fácilmente ampliables.
- **Pandas/NumPy**: `apply(lambda ...)`, `groupby`, `np.percentile`, `np.corrcoef`, `np.arange` y proyección de anualidad vencida para interés compuesto.

---

## 5. Resultados

### 5.1 Métricas de la cohorte (dataset incluido)

| Indicador | Valor aproximado |
| :--- | :--- |
| Registros válidos | 120 |
| Riesgo promedio | 49.9 / 100 |
| Distribución de riesgo | BAJO 39 · MODERADO 2 · ALTO 54 · CRÍTICO 25 |
| Ahorro potencial mensual agregado | $114,567.32 |
| Correlación ingreso–ahorro | Positiva (ver reporte ejecutivo) |
| Estudiantes en déficit | Porcentaje significativo del grupo |

> Los valores exactos se regeneran de forma determinista con la semilla 42 y se exportan en `output/reportes/resumen_ejecutivo.txt`.

### 5.2 Hallazgos cualitativos

- El déficit se concentra en estudiantes con gastos esenciales por encima del 55% del ingreso y uso de tarjeta de crédito sin superávit.
- Las anomalías más frecuentes aparecen en `housing` y `entertainment` cuando un estudiante se desvía fuertemente de la mediana de su cohorte.
- Los estudientes con ahorro ≥20% reciben recomendaciones de conservación (fondo de emergencia / cuenta remunerada) en lugar de recortes.
- El plan de acción automático distingue entre acciones de **alto impacto y alto esfuerzo** (cerrar déficit, optimizar vivienda) y acciones de **bajo esfuerzo** (automatizar transferencia, migrar a débito).

### 5.3 Salidas generadas

- 4 gráficos PNG en `output/graficos/`.
- `dataset_enriquecido.csv`, `diagnosticos_recomendaciones.csv`, `perfiles_riesgo.csv` y `resumen_ejecutivo.txt` en `output/reportes/`.

---

## 6. Recomendaciones del sistema

1. **Intervención grupal prioritaria**: dado que el riesgo promedio ronda el umbral crítico, implemente talleres de presupuesto 50/30/20 y revisión de vivienda compartida.
2. **Automatización del ahorro**: transferencia fija equivalente al 20% del ingreso o al monto necesario para cerrar la brecha.
3. **Control de crédito**: migrar gastos corrientes a débito/efectivo cuando no haya superávit mensual.
4. **Revisión de anomalías**: auditar categorías atípicas detectadas por IQR,especialmente en vivienda y entretenimiento.
5. **Fondo de emergencia**: objetivo de 4 meses de gasto mensual con seguimiento mes a mes.

---

## 7. Verificación y robustez

- **28 pruebas** con `pytest`: modelos, funcional, lógico, análisis, recomendador, infraestructura e interfaces.
- Casos de borde: ingreso cero, todo en cero, nulos/negativos, columnas faltantes, CSV vacío/inexistente, desviación nula, cohorte vacía, IQR cero, filtros sin resultados y entorno sin pantalla.
- **Logging** centralizado e idempotente con salida a consola y archivo opcional.
- Las interfaces se validan automáticamente: `AppTest` de Streamlit y construcción real de la ventana Tkinter sin `mainloop`.

```powershell
.\.venv\Scripts\python.exe -m pytest -v tests
```

---

## 8. Conclusiones

El proyecto cumple los objetivos académicos al integrar de forma coherente los tres paradigmas y las bibliotecas solicitadas, y los supera al incorporar analítica inteligente y tres frentes de uso (consola, web y escritorio) sobre un único núcleo de dominio. La separación por capas permite extender reglas o agregar nuevas interfaces sin duplicar lógica. La suite de pruebas y el logging garantizan que los resultados sean reproducibles y auditables.

---

## Anexo A — Ejecución

```powershell
# Instalar dependencias
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# Consola
.\.venv\Scripts\python.exe main.py --auto
.\.venv\Scripts\python.exe main.py

# Web
.\.venv\Scripts\python.exe -m streamlit run app_streamlit.py

# Escritorio
.\.venv\Scripts\python.exe app_tkinter.py

# Pruebas
.\.venv\Scripts\python.exe -m pytest -v tests
```

## Anexo B — Configuración en VS Code

Los archivos `.vscode/launch.json` y `.vscode/settings.json` incluyen configuraciones listas para ejecutar y depurar cada una de las cuatro formas de uso con **F5**, usando el intérprete del entorno virtual `.venv`.
