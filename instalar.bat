@echo off
REM =========================================================
REM  Instalacion de dependencias dentro del entorno mapa_env
REM =========================================================

setlocal
cd /d "%~dp0"

echo.
echo Activando entorno virtual mapa_env...
call "%~dp0mapa_env\Scripts\activate.bat"
if errorlevel 1 (
    echo [ERROR] No se pudo activar el entorno virtual mapa_env.
    echo Asegurate de que la carpeta mapa_env exista junto a este archivo.
    pause
    exit /b 1
)

echo.
echo Actualizando pip...
python -m pip install --upgrade pip

echo.
echo Instalando dependencias...
python -m pip install -r "%~dp0requirements.txt"

echo.
echo ==========================================================
echo  Instalacion terminada. Para ejecutar la aplicacion usa:
echo      ejecutar.bat
echo ==========================================================
pause
endlocal
