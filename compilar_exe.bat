@echo off
REM =========================================================
REM  Genera el ejecutable MapaCurricular.exe con PyInstaller
REM  Requisitos: haber corrido antes instalar.bat para tener
REM              el entorno virtual mapa_env con customtkinter.
REM =========================================================

setlocal
cd /d "%~dp0"

echo.
echo Activando entorno virtual mapa_env...
call "%~dp0mapa_env\Scripts\activate.bat"
if errorlevel 1 (
    echo [ERROR] No se pudo activar el entorno virtual mapa_env.
    echo Corre primero instalar.bat para crearlo.
    pause
    exit /b 1
)

echo.
echo Asegurando que PyInstaller este instalado...
python -m pip install --upgrade pyinstaller
if errorlevel 1 (
    echo [ERROR] No se pudo instalar PyInstaller.
    pause
    exit /b 1
)

echo.
echo Limpiando compilaciones previas...
if exist "%~dp0build"        rmdir /s /q "%~dp0build"
if exist "%~dp0dist"          rmdir /s /q "%~dp0dist"
if exist "%~dp0MapaCurricular.spec" del /q "%~dp0MapaCurricular.spec"

echo.
echo Generando MapaCurricular.exe (esto puede tardar 2-5 minutos)...
echo (OpenCV agrega tamano significativo al exe, es normal que pese ~80-150 MB)
pyinstaller ^
    --onefile ^
    --windowed ^
    --name "MapaCurricular" ^
    --collect-data customtkinter ^
    --collect-binaries cv2 ^
    --hidden-import PIL.ImageTk ^
    "%~dp0mapa_alumnos.py"

if errorlevel 1 (
    echo.
    echo [ERROR] PyInstaller fallo. Revisa los mensajes anteriores.
    pause
    exit /b 1
)

echo.
echo ==========================================================
echo  LISTO. El ejecutable quedo en:
echo      %~dp0dist\MapaCurricular.exe
echo.
echo  Copia ese archivo a cualquier PC con Windows y hazle
echo  doble clic. No necesita tener Python instalado.
echo.
echo  El archivo mapa_alumnos.db se creara automaticamente
echo  junto al .exe la primera vez que se ejecute.
echo ==========================================================
pause
endlocal
