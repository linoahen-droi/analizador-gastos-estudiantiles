# Guía para Amigos y Equipo — Cómo correr FinSight y ¿Qué significa?

Repositorio oficial en GitHub:  
**https://github.com/linoahen-droi/analizador-gastos-estudiantiles**

---

## 1. Pequeña explicación del proyecto (para compartir)

**FinSight** es una plataforma inteligente hecha en Python para **analizar gastos estudiantiles, detectar déficit mensual, calcular riesgo financiero y recomendar cómo ahorrar mejor**.  
Ahora cuenta con un **sistema de Login y Registro** que te conecta directamente con un **Panel Web interactivo** donde puedes ver estadísticas reales, filtrar por carrera, subir tu propio archivo CSV, evaluar tus propios gastos mensuales y consultar el apartado **"¿Qué significa?"** dentro de la misma página. Además incluye un **Asistente con voz inteligente**: hazle preguntas sobre el panel y te las responde por escrito y en voz alta.

---

## 2. Credenciales para entrar al Login

Cuando abras la plataforma verás una pantalla de **Iniciar sesión / Crear cuenta**. Puedes registrarte o usar estas cuentas listas:

| Usuario | Contraseña | Rol |
| :--- | :--- | :--- |
| `admin` | `FinSight2026!` | Administrador |
| `estudiante` | `Ahorro2026!` | Estudiante |
| `docente` | `Evaluacion2026!` | Evaluador |

> En la pantalla de login también hay botones rápidos (**"Entrar como Admin"** / **"Entrar como Estudiante"**) para ingresar en un solo clic.

---

## 3. Comandos para que tus amigos lo corran en su PC (PowerShell / VS Code)

### Requisitos previos
- **Python 3.11 o superior** ([python.org/downloads](https://www.python.org/downloads/) — marcar **Add Python to PATH**).
- **Git** ([git-scm.com](https://git-scm.com/downloads)).

### Comandos paso a paso (copiar y pegar)

```powershell
# 1. Clonar el proyecto desde GitHub
git clone https://github.com/linoahen-droi/analizador-gastos-estudiantiles.git
cd analizador-gastos-estudiantiles

# 2. Crear entorno virtual
python -m venv .venv

# 3. Instalar todas las librerías necesarias
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# 4. Abrir la plataforma web (Login + Panel Inteligente)
.\.venv\Scripts\python.exe -m streamlit run app_streamlit.py
```

Después de ejecutar el último comando, se abrirá en tu navegador: **`http://localhost:8501`**

### Si ya lo habían clonado antes (para descargar los cambios nuevos)

```powershell
cd analizador-gastos-estudiantiles
git pull origin main
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app_streamlit.py
```

### Otros modos de ejecución

```powershell
# Consola: análisis automático completo (genera reportes y gráficos PNG)
.\.venv\Scripts\python.exe main.py --auto

# Consola: menú interactivo paso a paso
.\.venv\Scripts\python.exe main.py

# Aplicación de escritorio (ventana Tkinter)
.\.venv\Scripts\python.exe app_tkinter.py

# Ejecutar todas las pruebas automatizadas
.\.venv\Scripts\python.exe -m pytest -v tests
```

---

## 4. Cómo compartirlo con un Link Web público (Streamlit Community Cloud)

Como el proyecto ya está en GitHub y configurado con `.streamlit/config.toml` y `requirements.txt`, puedes obtener un **link web permanente gratuito (`https://...streamlit.app`)** en menos de 2 minutos:

1. Entra a **[share.streamlit.io](https://share.streamlit.io)** e inicia sesión con tu cuenta de **GitHub** (`linoahen-droi`).
2. Haz clic en **Create app** -> **Yup, I have an app**.
3. Selecciona:
   - **Repository**: `linoahen-droi/analizador-gastos-estudiantiles`
   - **Branch**: `main`
   - **Main file path**: `app_streamlit.py`
4. Haz clic en **Deploy!**. Al terminar, copia la URL generada y compártela por WhatsApp con tus amigos y docente.

> **Opción rápida en la misma red Wi-Fi (sin subir a la nube):** el servidor ya está levantado con `.\.venv\Scripts\python.exe -m streamlit run app_streamlit.py --server.address 0.0.0.0`. Comparte **`http://192.168.1.2:8501`** con tus amigos conectados a la misma Wi‑Fi. Si la IP cambia, consulta tu IP con `ipconfig` y reemplázala en el enlace.

---

## 5. Apartado: ¿Qué significa cada cosa en el Panel?

Dentro de la propia web existe la pestaña **"¿Qué significa?"**, y aquí tienes un resumen rápido para revisarlo antes de exponer:

### A) Estados de Salud Financiera (Regla 50 / 30 / 20)
- **SALUDABLE (Verde)**: Ahorras **20% o más** de tus ingresos mensuales. Tienes margen para fondo de emergencia.
- **ESTABLE (Azul)**: Ahorras entre **10% y 19.9%**. Cubres tus gastos, pero puedes mejorar recortando ocio o extras.
- **EN RIESGO (Amarillo)**: Ahorras menos del **10%** o gastas más del **35%** en compras discrecionales. Un imprevisto te puede desbalancear.
- **CRÍTICO (Rojo)**: Estás en **déficit** (gastas más de lo que recibes) o no registras ingresos. Requiere recorte urgente.

### B) Métricas principales (KPIs)
- **Ingreso promedio**: `ingreso mensual + beca o ayuda financiera`.
- **Ahorro neto**: `ingreso total - suma de las 9 categorías de gasto`. Si es negativo, hay déficit.
- **% en déficit**: porcentaje de estudiantes que terminan el mes en negativo.
- **Puntaje de riesgo (0–100)**: índice inteligente que combina déficit, tasa de ahorro, uso de tarjeta de crédito en déficit, gasto discrecional y anomalías.
- **Anomalías (IQR)**: categorías donde un estudiante gasta mucho más que lo normal del grupo (`Q3 + 1.5 × IQR`).
- **Correlación ingreso-ahorro**: número entre `-1` y `+1` que indica si ganar más se traduce en ahorrar más.

### C) Reglas Lógicas (`R01`–`R08`) y Paradigmas del Curso
- **POO + Imperativo**: clases `Estudiante`, `PortafolioEstudiantes`, `GestorUsuarios`, bucles y menús.
- **Funcional**: funciones puras, expresiones `lambda`, `filter`, `map`, `functools.reduce` y `sorted`.
- **Lógico**: convierte el perfil en hechos (`HechosFinancieros`) y evalúa reglas declarativas `R01`–`R08` (ej. `R02` déficit mensual, `R03` riesgo con tarjeta de crédito, `R06` exceso en entretenimiento).
- **Pandas / NumPy / Matplotlib**: limpieza de CSV, `apply(lambda ...)`, `groupby`, percentiles, proyección de ahorro a 12 meses y 4 gráficos exportables.

---

## 6. Asistente con voz inteligente

Dentro del panel, la pestaña **"Asistente de voz"** contiene un chat que consulta los indicadores actuales del dashboard. Preguntas que puedes hacerle:

- `¿Qué muestra esta plataforma?`
- `¿Cuál es el riesgo del grupo?`
- `¿Cuántos están en déficit?`
- `¿Qué categoría gasta más?`
- `¿Hay anomalías?`
- `¿Cómo la arranco con mis amigos?`
- `¿Cuáles son las credenciales?`

Después de hacer una pregunta, presiona **"Reproducir explicación"** en la tarjeta azul para que el navegador narre la respuesta en voz alta (usa la voz española instalada en tu sistema). Si el navegador no tiene voces en español, usará la voz por defecto del sistema.

> Consejo para la presentación: abre el panel con `admin`, ve a **Asistente de voz**, pregunta por el riesgo y reproduce la respuesta. Es una forma rápida de demostrar que la plataforma "ve" sus propios datos y los explica.
