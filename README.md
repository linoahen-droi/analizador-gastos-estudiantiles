# Analizador de Gastos Estudiantiles y Ahorro con Recomendaciones

Proyecto final en Python orientado a analizar hábitos de gasto universitario, detectar déficit financiero, proyectar ahorro y generar recomendaciones personalizadas integrando los paradigmas **Orientado a Objetos/Imperativo**, **Funcional** y **Lógico**, junto con **Pandas**, **NumPy**, **Matplotlib** y una capa de **analítica inteligente**. El sistema se expone en tres frentes: **consola**, **plataforma web (Streamlit)** y **aplicación de escritorio (Tkinter)**.

---

## Estructura del Proyecto (Visual Studio Code)

```text
.
├── .vscode/
│   ├── launch.json                  # Run/Debug: consola, Streamlit, Tkinter y pytest
│   └── settings.json                # Intérprete .venv y pytest
├── data/
│   ├── student_spending.csv         # Dataset de gastos estudiantiles (120 registros)
│   └── README_DATASET.md            # Guía de columnas y carga desde Kaggle
├── docs/
│   ├── ANALISIS_Y_DISENO.md         # Análisis de requisitos, casos de borde y paradigmas
│   ├── INFORME_FINAL.md             # Informe ejecutivo y técnico para entrega
│   └── GUIA_PARA_AMIGOS.md          # Comandos para que el equipo vea y levante el proyecto
├── output/
│   ├── graficos/                    # Gráficos PNG generados por Matplotlib
│   └── reportes/                    # CSV enriquecido, diagnósticos, perfiles de riesgo y resumen
├── src/
│   ├── modelos/estudiante.py        # Clases, objetos, propiedades y diccionarios
│   ├── datos/cargador.py            # Carga CSV, limpieza de nulos/negativos, logging y muestra
│   ├── paradigmas/
│   │   ├── funcional.py             # lambda, map, filter, reduce, sorted y composición
│   │   └── logico.py                # Base de hechos, reglas R01-R08 y motor de inferencia
│   ├── analisis/
│   │   ├── procesador_pd.py         # Pandas: transformaciones con lambda, filtros, groupby
│   │   ├── estadisticas_np.py       # NumPy: media, mediana, percentiles, correlación, proyección
│   │   └── recomendador_inteligente.py  # Riesgo 0-100, anomalías IQR, metas y plan de acción
│   ├── visualizacion/
│   │   ├── tablas_consola.py        # Tablas formateadas y exportación de reportes
│   │   └── graficos.py              # 4 visualizaciones estadísticas PNG
│   └── utils/logging_config.py      # Logging centralizado e idempotente (consola + archivo)
├── tests/                           # 28 pruebas unitarias, integración e interfaces
├── main.py                          # Consola: modo automático (--auto) y menú interactivo
├── app_streamlit.py                 # Plataforma web interactiva (dashboard)
├── app_tkinter.py                   # Aplicación de escritorio con pestañas
└── requirements.txt
```

---

## Conceptos de Python Integrados

- **Estructuras y fundamentos**: listas, diccionarios, tuplas, `dataclasses`, condicionales (`if/elif/else`), bucles (`for`, `while`), funciones tipadas y módulos organizados.
- **POO**: `Estudiante`, `PortafolioEstudiantes`, `Recomendacion`, `DiagnosticoFinanciero`, `MotorInferenciaFinanciera`, `PerfilRiesgo`, `AnomaliaGasto`, `AccionPrioritaria` y `AplicacionTk`.
- **Paradigma Funcional**: predicados y claves `lambda`, `filter`, `map`, `functools.reduce`, `sorted`, composición de funciones y funciones puras sin mutar entradas.
- **Paradigma Lógico**: inferencia declarativa sobre `HechosFinancieros` y reglas `R01`–`R08` basadas en la regla 50/30/20.
- **Pandas & NumPy**: enriquecimiento con `apply(lambda ...)`, filtros combinados, `groupby`, `np.mean`, `np.median`, `np.percentile`, `np.corrcoef`, `np.arange` y proyección compuesta.
- **Analítica inteligente**: puntaje de riesgo ponderado (0-100) con desglose de factores, detección de anomalías por rango intercuartílico (IQR) con respaldo por desviación estándar, cálculo de fondo de emergencia y metas de ahorro, y plan de acción ordenado por impacto/esfuerzo.
- **Interfaces**: Streamlit (dashboard FinSight con sistema visual corporativo: hero, KPI cards, gráficos interactivos Altair, tableros de riesgo y planes de acción) y Tkinter (tema corporativo con `Notebook`, `Treeview`, `Canvas` Matplotlib e imágenes PIL).
- **Robustez**: logging centralizado e idempotente, saneamiento de CSV, casos de borde cubiertos y 28 pruebas automatizadas.

---

## Cómo Ejecutar en Visual Studio Code

1. Abrir la carpeta del proyecto en **Visual Studio Code**.
2. Seleccionar el intérprete `.venv\Scripts\python.exe` (configurado automáticamente en `.vscode/settings.json`).
3. Si necesitas instalar dependencias manualmente:
   ```powershell
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```
4. Ejecutar desde la terminal integrada o con **F5 (Run and Debug)**:

### Consola
- **Análisis completo automático** (tablas, gráficos y reportes):
  ```powershell
  .\.venv\Scripts\python.exe main.py --auto
  ```
- **Menú interactivo** (10 opciones, incluye riesgo y planes de acción):
  ```powershell
  .\.venv\Scripts\python.exe main.py
  ```

### Plataforma web (Streamlit)
```powershell
.\.venv\Scripts\python.exe -m streamlit run app_streamlit.py
```
Abrir `http://localhost:8501`. Incluye 6 pestañas: resumen, datos y filtros, diagnósticos lógicos, analítica inteligente, simulador de ahorro y gráficos.

### Aplicación de escritorio (Tkinter)
```powershell
.\.venv\Scripts\python.exe app_tkinter.py
```
Incluye 5 pestañas: resumen, tablas, diagnóstico, gráficos y simulador. Menú **Archivo** para abrir CSV o generar un dataset de ejemplo.

### Pruebas
```powershell
.\.venv\Scripts\python.exe -m pytest -v tests
```

---

## Salidas Generadas

- `output/graficos/01_gasto_promedio_categoria.png`
- `output/graficos/02_comparativa_por_carrera.png`
- `output/graficos/03_ingreso_vs_gasto_salud.png`
- `output/graficos/04_salud_y_proyeccion_ahorro.png`
- `output/reportes/dataset_enriquecido.csv`
- `output/reportes/diagnosticos_recomendaciones.csv`
- `output/reportes/perfiles_riesgo.csv`
- `output/reportes/resumen_ejecutivo.txt`

---

## Resultados Destacados

Con el dataset incluido (120 registros, semilla 42) el sistema reporta aproximadamente:

- Riesgo promedio del grupo: **~50/100**, con una mayoría en niveles **ALTO** y **CRÍTICO**.
- Detección de **gastos atípicos** por categoría frente a la cohorte.
- Planes de acción personalizados con impacto mensual estimado, meta de ahorro al 20% y fondo de emergencia de 4 meses.
- Correlación positiva entre ingreso y ahorro, y un porcentaje significativo de estudiantes en déficit.

Consulta `docs/INFORME_FINAL.md` para el análisis detallado y `docs/ANALISIS_Y_DISENO.md` para la justificación de paradigmas y casos de borde.

---

## Compartir con tu equipo

La guía completa con comandos para clonar, instalar, levantar el proyecto y trabajar en grupo está en **`docs/GUIA_PARA_AMIGOS.md`**.

- Verlo sin instalar (misma Wi‑Fi): `http://192.168.1.2:8501`
- Clonar: `git clone https://github.com/linoahen-droi/analizador-gastos-estudiantiles.git`
- Levantar: `.\.venv\Scripts\python.exe -m streamlit run app_streamlit.py`
