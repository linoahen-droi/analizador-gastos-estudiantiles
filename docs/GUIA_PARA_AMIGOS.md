# Guía para ver y levantar el proyecto (equipo / amigos)

Repositorio: **https://github.com/linoahen-droi/analizador-gastos-estudiantiles**

---

## Opción 1 — Verlo sin instalar nada (misma Wi‑Fi)

La plataforma web está levantada en la máquina de **`linoahen-droi`**. Si estás conectado a la misma red:

1. Abre tu navegador.
2. Entra a: **http://192.168.1.2:8501**

> Si no conecta, verifica que estés en la misma Wi‑Fi y que el firewall de Windows permita el puerto 8501. La IP puede cambiar si el router reinicia; pregúntale a `linoahen-droi` por la nueva IP (comando `ipconfig`).

---

## Opción 2 — Levantarlo en tu propia computadora

### Requisitos
- Python 3.11 o superior ([python.org/downloads](https://www.python.org/downloads/), marcar **Add Python to PATH**).
- Git ([git-scm.com](https://git-scm.com/downloads)).

### Pasos (PowerShell)

```powershell
# 1. Clonar el repositorio
git clone https://github.com/linoahen-droi/analizador-gastos-estudiantiles.git
cd analizador-gastos-estudiantiles

# 2. Crear entorno virtual
python -m venv .venv

# 3. Activar el entorno (si PowerShell bloquea, ver nota abajo)
.\.venv\Scripts\Activate.ps1

# 4. Instalar dependencias
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

# 5. Levantar la plataforma web
python -m streamlit run app_streamlit.py
```

Abre **http://localhost:8501** en tu navegador.

> **Si PowerShell dice que `Activate.ps1` está bloqueado**, ejecuta primero:
> ```powershell
> Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
> ```
> O alternativamente usa el intérprete directo sin activar:
> ```powershell
> .\.venv\Scripts\python.exe -m pip install -r requirements.txt
> .\.venv\Scripts\python.exe -m streamlit run app_streamlit.py
> ```

---

## Otras formas de ejecutar el proyecto

```powershell
# Consola — análisis completo automático (genera gráficos y reportes)
.\.venv\Scripts\python.exe main.py --auto

# Consola — menú interactivo
.\.venv\Scripts\python.exe main.py

# Aplicación de escritorio (Tkinter)
.\.venv\Scripts\python.exe app_tkinter.py

# Pruebas unitarias y de interfaces (28 pruebas)
.\.venv\Scripts\python.exe -m pytest -v tests
```

---

## Trabajar en grupo (cada quien aporta su parte)

```powershell
# 1. Tu rama de trabajo
git checkout -b mi-aporte

# 2. Haces tus cambios y los guardas
git add .
git commit -m "Agrega mi aporte al proyecto"

# 3. Subes tu rama
git push -u origin mi-aporte
```

Luego en GitHub entra a **Pull requests → New pull request**, selecciona `mi-aporte` → `main` y envíalo para revisión.

Para traer los cambios de los demás antes de trabajar:

```powershell
git checkout main
git pull origin main
git checkout -b mi-nueva-rama
```

---

## ¿Qué verás en la plataforma?

- **Resumen ejecutivo**: KPIs, salud financiera, riesgo y conclusiones automáticas.
- **Datos y filtros**: dataset enriquecido, filtros por carrera/año/estado y descarga CSV.
- **Diagnósticos lógicos**: reglas R01–R08 para cualquier estudiante por ID.
- **Analítica inteligente**: puntaje de riesgo, anomalías y plan de acción personalizado.
- **Simulador de ahorro**: proyección con interés compuesto.
- **Gráficos**: visualizaciones profesionales generadas con Matplotlib.

---

## Solución rápida de problemas

| Problema | Solución |
| :--- | :--- |
| `python` no se reconoce | Reinsta Python marcando **Add Python to PATH** y abre una terminal nueva. |
| `No module named streamlit` | Ejecuta `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`. |
| El navegador no abre `192.168.1.2:8501` | Confirma misma Wi‑Fi y firewall; pide la IP actual al dueño de la máquina. |
| `Activate.ps1` bloqueado | Usa `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` o llama al `.venv\Scripts\python.exe` directo. |
| Cambios conflictivos en Git | `git pull origin main`, resuelve los archivos y vuelve a hacer `git add` + `git commit`. |
