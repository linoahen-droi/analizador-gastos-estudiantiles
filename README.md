# Analizador de Gastos Estudiantiles y Ahorro con Recomendaciones (FinSight)

Proyecto final en Python orientado a analizar hábitos de gasto universitario, detectar déficit financiero, proyectar ahorro y generar recomendaciones personalizadas integrando los paradigmas **Orientado a Objetos/Imperativo**, **Funcional** y **Lógico**, junto con **Pandas**, **NumPy**, **Matplotlib** y una capa de **analítica inteligente** con **Login conectado al Panel Web**.

---

## Estructura del Proyecto (Visual Studio Code)

```text
.
├── .streamlit/config.toml           # Tema y configuración web para Streamlit / nube
├── .vscode/
│   ├── launch.json                  # Run/Debug: consola, Streamlit, Tkinter y pytest
│   └── settings.json                # Intérprete .venv y pytest
├── data/
│   ├── student_spending.csv         # Dataset de gastos estudiantiles (120 registros)
│   ├── usuarios.json                # Usuarios registrados con hash PBKDF2-HMAC-SHA256
│   └── README_DATASET.md            # Guía de columnas y carga desde Kaggle
├── docs/
│   ├── ANALISIS_Y_DISENO.md         # Análisis de requisitos, casos de borde y paradigmas
│   ├── INFORME_FINAL.md             # Informe ejecutivo y técnico para entrega
│   └── GUIA_PARA_AMIGOS.md          # Comandos para amigos, explicación y "¿Qué significa?"
├── output/
│   ├── graficos/                    # Gráficos PNG generados por Matplotlib
│   └── reportes/                    # CSV enriquecido, diagnósticos, perfiles de riesgo y resumen
├── src/
│   ├── auth/gestor_usuarios.py      # Login, registro y seguridad PBKDF2 con salt
│   ├── modelos/estudiante.py        # Clases, objetos, propiedades y diccionarios
│   ├── datos/cargador.py            # Carga CSV, limpieza de nulos/negativos, logging y muestra
│   ├── paradigmas/
│   │   ├── funcional.py             # lambda, map, filter, reduce, sorted y composición
│   │   └── logico.py                # Base de hechos, reglas R01-R08 y motor de inferencia
│   ├── analisis/
│   │   ├── procesador_pd.py         # Pandas: transformaciones con lambda, filtros, groupby
│   │   ├── estadisticas_np.py       # NumPy: media, mediana, percentiles, correlación, proyección
│   │   ├── recomendador_inteligente.py  # Riesgo 0-100, anomalías IQR, metas y plan de acción
│   │   └── asistente.py              # Asistente con lenguaje natural y respuestas por voz
│   ├── visualizacion/
│   │   ├── tablas_consola.py        # Tablas formateadas y exportación de reportes
│   │   ├── graficos.py              # 4 visualizaciones estadísticas PNG
│   │   └── guia_significado.py      # Contenido del apartado "¿Qué significa?"
│   └── utils/logging_config.py      # Logging centralizado e idempotente (consola + archivo)
├── tests/                           # Pruebas unitarias, autenticación, integración e interfaces
├── main.py                          # Consola: modo automático (--auto) y menú interactivo
├── app_streamlit.py                 # Plataforma web con Login conectado al Panel Inteligente
├── app_tkinter.py                   # Aplicación de escritorio con pestañas
└── requirements.txt
```

---

## Login y Acceso al Panel Web

Al abrir la plataforma web (`app_streamlit.py`), el usuario inicia en la pantalla de **Acceso Seguro** conectada al **Panel Inteligente**:

| Usuario | Contraseña | Rol |
| :--- | :--- | :--- |
| `admin` | `FinSight2026!` | Administrador |
| `estudiante` | `Ahorro2026!` | Estudiante |
| `docente` | `Evaluacion2026!` | Evaluador |

También permite **crear nuevas cuentas** desde la pestaña *Crear cuenta nueva* o entrar en un clic con los botones de acceso rápido.

---

## Qué incluye el Panel Conectado (8 pestañas)

1. **Resumen ejecutivo**: KPIs principales, acumulados funcionales (`map + reduce`), salud financiera, riesgo y conclusiones automáticas.
2. **Datos y filtros**: dataset enriquecido, subida de CSV propio desde el sidebar, filtros por carrera/año/estado/déficit y descarga CSV.
3. **Diagnósticos lógicos**: evaluación de reglas `R01`–`R08` sobre la regla 50/30/20 por estudiante.
4. **Analítica inteligente**: puntaje de riesgo `0–100`, detección de anomalías (IQR) y plan de acción priorizado.
5. **Evaluador personal**: formulario interactivo para ingresar tus propios ingresos/gastos del mes y recibir diagnóstico y plan al instante.
6. **Simulador y Gráficos**: proyección compuesta con NumPy + 4 gráficos estadísticos de Matplotlib.
7. **¿Qué significa?**: apartado pedagógico integrado en la plataforma que explica qué significa cada métrica, estado de salud, regla lógica y paradigma.
8. **Asistente de voz**: chat en lenguaje natural que "ve" los indicadores del panel, responde preguntas sobre riesgo, déficit, anomalías o comandos y narra las respuestas con la voz del navegador.

---

## Cómo Ejecutar en Visual Studio Code

```powershell
# 1. Instalar dependencias (si es la primera vez)
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# 2. Levantar plataforma web con Login + Panel
.\.venv\Scripts\python.exe -m streamlit run app_streamlit.py

# 3. Ejecutar consola automática (genera gráficos y reportes)
.\.venv\Scripts\python.exe main.py --auto

# 4. Ejecutar aplicación de escritorio (Tkinter)
.\.venv\Scripts\python.exe app_tkinter.py

# 5. Ejecutar todas las pruebas
.\.venv\Scripts\python.exe -m pytest -v tests
```

Consulta [docs/GUIA_PARA_AMIGOS.md](docs/GUIA_PARA_AMIGOS.md) para ver los comandos listos para compartir con tu equipo y la explicación sencilla de cada apartado.

**Enlace para verlo sin instalar (misma Wi‑Fi): `http://192.168.1.2:8501`** — sirve mientras la máquina anfitrión esté encendida. Para un enlace público permanente, despliega en Streamlit Community Cloud siguiendo la guía.
