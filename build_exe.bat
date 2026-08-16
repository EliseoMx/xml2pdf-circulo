@echo off
REM Compila el pipeline (main.py + parser_xml.py + reporte_estructura.py +
REM generar_desde_xml.py) a un .exe de un solo archivo, directo en esta
REM misma carpeta: Xml2Pdf-Circulo.exe.
REM Requiere haber corrido antes:
REM   venv\Scripts\pip install -r requirements.txt pyinstaller

cd /d "%~dp0"

if not exist venv\Scripts\python.exe (
    echo No encuentro venv\Scripts\python.exe. Crea el entorno virtual primero:
    echo   python -m venv venv
    echo   venv\Scripts\pip install -r requirements.txt pyinstaller
    exit /b 1
)

venv\Scripts\python.exe -m PyInstaller --onefile --console --name Xml2Pdf-Circulo --distpath . --workpath build --specpath . main.py

echo.
echo Listo: Xml2Pdf-Circulo.exe
echo Antes de correrlo en otra maquina, copia junto al .exe: input\, output\
echo (se crean solas si no existen) y, opcionalmente, .env
