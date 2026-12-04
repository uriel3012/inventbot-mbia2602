@echo off
echo ==========================================
echo InventBot - Asistente de Inventario
echo ==========================================
echo.

REM Inicializar base de datos si no existe
if not exist "inventory.db" (
    echo [0/3] Inicializando base de datos SQLite...
    python init_sqlite_db.py
)

REM Iniciar API Flask en una ventana separada
echo [1/3] Iniciando API REST (Flask) en puerto 5000...
start "InventBot API" cmd /c "python api\api.py"

REM Esperar que Flask inicie
timeout /t 3 /nobreak >nul

REM Iniciar Streamlit
echo [2/3] Iniciando interfaz web (Streamlit)...
echo [3/3] Abriendo navegador...
streamlit run web\app.py

pause
