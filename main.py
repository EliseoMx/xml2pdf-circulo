"""
Punto de entrada del ejecutable Xml2Pdf-Circulo.

Procesa TODOS los .xml que encuentre en la carpeta input/ (junto al .exe) y
deja un .pdf por cada uno en output/, con el mismo nombre base. Pensado para
ejecutarse con doble clic: no requiere argumentos ni consola interactiva.

Modo de datos: SIEMPRE usa los datos reales del XML, sin enmascarar ni
generar identidad ficticia (mascara=False). Esta carpeta debe vivir
únicamente en un entorno ya autorizado para tratar el dato completo.

Variables de entorno (.env, junto al .exe o a este script):

    CDC_INPUT_DIR / CDC_OUTPUT_DIR
        Opcional: dónde buscar los .xml de entrada y dónde guardar los
        .pdf de salida. Relativas (a la carpeta del script/.exe) o
        absolutas. Si no se definen: input/ y output/, junto al .exe.

    CDC_PAUSAR_AL_TERMINAR
        Opcional: si la consola espera un ENTER antes de cerrarse al
        terminar.
        1 = siempre espera (recomendado para el .exe con doble clic, así
            no se cierra la ventana antes de que veas el resultado o el
            error).
        0 = nunca espera (recomendado si lo corres desde cmd/PowerShell/CI).
        Si la quitas o la dejas vacía: el .exe espera solo,
        "python main.py" no.
"""

import os
import sys
import traceback
from pathlib import Path

from generar_desde_xml import construir

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None


def carpeta_base() -> Path:
    """Carpeta donde vive el .exe (o este script, si corre como .py)."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def _ruta_configurable(var_entorno: str, default: str, base: Path) -> Path:
    """Resuelve CDC_INPUT_DIR / CDC_OUTPUT_DIR contra `base` (no contra el
    directorio de trabajo actual), salvo que ya vengan absolutas."""
    valor = os.environ.get(var_entorno, "").strip() or default
    ruta = Path(valor)
    return ruta if ruta.is_absolute() else base / ruta


def _debe_pausar() -> bool:
    valor = os.environ.get("CDC_PAUSAR_AL_TERMINAR", "").strip()
    if valor == "1":
        return True
    if valor == "0":
        return False
    # Sin definir: el .exe (doble clic) espera solo; "python main.py" no.
    return bool(getattr(sys, "frozen", False))


def main() -> int:
    base = carpeta_base()
    if load_dotenv is not None:
        load_dotenv(base / ".env")

    entrada = _ruta_configurable("CDC_INPUT_DIR", "input", base)
    salida = _ruta_configurable("CDC_OUTPUT_DIR", "output", base)
    entrada.mkdir(parents=True, exist_ok=True)
    salida.mkdir(parents=True, exist_ok=True)

    print("=" * 60)
    print(" Xml2Pdf-Circulo - respuestas XML del buro -> PDF")
    print("=" * 60)
    print(f"Entrada : {entrada}")
    print(f"Salida  : {salida}\n")

    xmls = sorted(entrada.glob("*.xml"))
    if not xmls:
        print(f"No hay archivos .xml en {entrada}")
        print("Copia ahi los XML que quieras convertir y vuelve a ejecutar.")
        return 0

    ok, fallidos = 0, 0
    for xml in xmls:
        pdf_salida = salida / (xml.stem + ".pdf")
        print(f"[{xml.name}] -> {pdf_salida.name} ... ", end="", flush=True)
        try:
            _, d = construir(str(xml), str(pdf_salida), mascara=False)
            print(f"OK  ({len(d['cuentas'])} cuentas, {len(d['consultas'])} consultas)")
            ok += 1
        except Exception as e:
            print("ERROR")
            print(f"    {type(e).__name__}: {e}")
            traceback.print_exc()
            fallidos += 1

    print("\n" + "-" * 60)
    print(f"Listo: {ok} PDF generado(s), {fallidos} con error, de {len(xmls)} XML.")
    print("-" * 60)
    return 0 if fallidos == 0 else 1


if __name__ == "__main__":
    try:
        codigo = main()
    finally:
        # Corre SIEMPRE, incluso si main() truena con un error no manejado,
        # para que la ventana no se cierre antes de que alcances a leer
        # qué pasó.
        if _debe_pausar():
            try:
                input("\nPresiona ENTER para cerrar...")
            except (EOFError, KeyboardInterrupt):
                pass
    sys.exit(codigo)
