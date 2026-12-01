@echo off
title FinSight - Plataforma Inteligente
cd /d "%~dp0"

echo.
echo  ============================================
echo   FinSight - Analizador de Gastos Estudiantiles
echo  ============================================
echo.

if not exist ".venv\Scripts\python.exe" (
    echo Creando entorno virtual...
    python -m venv .venv
)

echo Instalando dependencias...
".\.venv\Scripts\python.exe" -m pip install --quiet -r requirements.txt

echo.
echo Levantando plataforma en http://localhost:8501
echo Para amigos en la misma Wi-Fi: http://192.168.1.3:8501
echo.
echo Presiona Ctrl+C para detener el servidor.
echo.

".\.venv\Scripts\python.exe" -m streamlit run app_streamlit.py --server.address 0.0.0.0 --server.port 8501

pause
