# Xml2Pdf-Circulo

Convierte respuestas XML del buró (Círculo de Crédito, formato
`<Respuesta><Personas><Persona>...`) al PDF "Reporte de Crédito
Consolidado". Procesa TODOS los `.xml` que encuentre en `input/` y deja un
`.pdf` por cada uno en `output/`, con el mismo nombre.

Usa siempre los datos reales del XML tal cual vienen — no enmascara ni
ficciona nada (`mascara=False` fijo en `main.py`). Esta carpeta debe vivir
únicamente en un entorno ya autorizado para tratar el dato completo.

## Estructura del código

- [`parser_xml.py`](parser_xml.py) — traduce el XML del buró a las
  estructuras de datos que consume la plantilla (catálogos de tipo de
  crédito, responsabilidad, frecuencia de pago; agrupación de "Resumen por
  Producto" por tipo de crédito + estatus de la cuenta; extracción de
  Mensajes/PLD Check). No sabe nada de ReportLab.
- [`reporte_estructura.py`](reporte_estructura.py) — la plantilla de
  layout en ReportLab (tema/colores, tablas, encabezados multinivel,
  paginación). No sabe nada del XML.
- [`generar_desde_xml.py`](generar_desde_xml.py) — arma el PDF completo
  uniendo parser + plantilla, sección por sección.
- [`main.py`](main.py) — punto de entrada: recorre `input/`, llama a
  `generar_desde_xml.construir()` por cada XML y maneja la consola (pausa
  al terminar, manejo de errores por archivo).

Si el buró cambia el esquema del XML, solo se toca `parser_xml.py`; si
cambia el diseño del PDF, solo se toca `reporte_estructura.py`.

## 1. Instalación (con Python)

Requiere Python 3.10+.

```bash
python -m venv venv
venv\Scripts\pip install -r requirements.txt
```

## 2. Uso

```bash
venv\Scripts\python.exe main.py
```

Copia los `.xml` a convertir dentro de `input/` (puedes poner uno o
cientos) y corre el script. Por cada uno deja un `.pdf` en `output/` con
el mismo nombre base. Si `input/` está vacía, avisa y no genera nada.

### Variables de entorno (`.env`, opcional)

```
# Opcional: dónde buscar los .xml de entrada y dónde guardar los .pdf de
# salida. Relativas (a la carpeta del .exe/script) o absolutas. Si las
# quitas o las dejas vacías: input/ y output/, junto al .exe.
CDC_INPUT_DIR=input
CDC_OUTPUT_DIR=output

# Opcional: si la consola espera un ENTER antes de cerrarse al terminar.
# 1 = siempre espera (recomendado para el .exe con doble clic, así no se
#     cierra la ventana antes de que veas el resultado o el error).
# 0 = nunca espera (recomendado si lo corres desde cmd/PowerShell/CI).
# Si la quitas o la dejas vacía: el .exe espera solo, "python main.py" no.
CDC_PAUSAR_AL_TERMINAR=1
```

## 3. Generar el .exe

El `.exe` es standalone (no necesita Python instalado en la máquina
destino).

```bash
venv\Scripts\pip install pyinstaller
build_exe.bat
```

`build_exe.bat` corre PyInstaller con los flags correctos y deja
`Xml2Pdf-Circulo.exe` directo en esta misma carpeta (junto a `input/` y
`output/`, no en una subcarpeta `dist/`).

### Para distribuir el .exe a otra máquina

Copia toda la carpeta, o al menos:

```
Xml2Pdf-Circulo.exe
input\
output\
.env          (opcional)
GUIA_DE_USO.txt
```

El `.exe` siempre busca `input/`, `output/` y `.env` **junto a sí mismo**,
sin importar desde dónde lo ejecutes (doble clic, acceso directo, cmd en
otra carpeta) — nunca según el directorio de trabajo actual. Si `input/`
u `output/` no existen, las crea solo.

Ver [`GUIA_DE_USO.txt`](GUIA_DE_USO.txt) para las instrucciones pensadas
para quien solo usa el `.exe` con doble clic, sin tocar código.

### Reconstruir el .exe después de cambios

Vuelve a correr `build_exe.bat`. Se sobrescribe `Xml2Pdf-Circulo.exe`.
