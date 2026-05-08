@echo off
REM =========================================================
REM  Ejecuta la aplicacion del mapa curricular
REM =========================================================
setlocal
cd /d "%~dp0"

call "%~dp0mapa_env\Scripts\activate.bat"
if errorlevel 1 (
    echo [ERROR] No se pudo activar mapa_env. Corre primero instalar.bat
    pause
    exit /b 1
)

python "%~dp0mapa_alumnos.py"

REM Si python sale con error, mostramos el mensaje y esperamos
if errorlevel 1 (
    echo.
    echo ==========================================================
    echo  La aplicacion termino con errores. Revisa los mensajes
    echo  anteriores para identificar el problema.
    echo ==========================================================
    pause
)
endlocal
