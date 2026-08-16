"""
XML del buró  ->  PDF.

    python3 generar_desde_xml.py respuesta.xml salida.pdf
    python3 generar_desde_xml.py respuesta.xml salida.pdf --sin-mascara

Une el parser (parser_xml.py) con la plantilla de layout (reporte_estructura.py).
La plantilla no sabe nada del XML y el parser no sabe nada de ReportLab: si el
buró cambia el esquema, sólo tocas el parser.
"""

import sys

from reportlab.platypus import Spacer, Paragraph

from parser_xml import cargar
from reportlab.lib import colors
from reportlab.lib.units import mm

from reporte_estructura import (
    Documento, encabezado_reporte, titulo, caja_datos, caja_texto,
    tabla_simple, tabla_resumen, tabla_pld, tabla_detalle, tabla_consultas,
    escalar, _p, ST_NOTA, USABLE_W,
)


def construir(xml, salida="reporte.pdf", mascara=True):
    d = cargar(xml, mascara=mascara)
    doc = Documento(salida)
    story = []

    story.append(encabezado_reporte(d["meta"]))

    if d["mascara"]:
        story.append(Spacer(1, 5))
        story.append(Paragraph(
            "DOCUMENTO GENERADO EN MODO PRUEBA — IDENTIDAD FICTICIA "
            "(nombre, RFC, CURP, calle y teléfono no corresponden al titular real)",
            _p(7, bold=True, alignment=1,
               textColor=colors.HexColor("#B00020"))))

    story += titulo("Datos Generales")
    story.append(caja_datos(d["persona"]))

    # Los <Mensaje> del XML alimentan la tabla PLD Check (Consecutivo /
    # Mensajes). El esquema de ejemplo no distingue un canal aparte para
    # avisos generales, así que esa sección se deja en su estado vacío
    # tal como aparece en el reporte oficial de referencia.
    story += titulo("Mensajes")
    story.append(caja_texto("No hay mensajes..."))

    story += titulo("PLD Check")
    story.append(tabla_pld(d["mensajes"]))

    story += titulo("Domicilios")
    story.append(tabla_simple(
        ["#", "Calle y Número", "Colonia", "Municipio", "Ciudad",
         "Estado", "CP", "Teléfono", "Fecha de Registro"],
        d["domicilios"],
        escalar([16, 132, 80, 62, 62, 36, 34, 60, 73]),
        vacio="No existen Domicilios Registrados"))

    story += titulo("Empleos")
    story.append(tabla_simple(
        ["#", "Compañía", "Puesto", "Salario", "Ciudad",
         "Estado", "Fecha de Registro"],
        d["empleos"],
        escalar([16, 150, 110, 70, 90, 45, 74]),
        vacio="No existen Empleos Registrados"))

    story += titulo("Resumen por Producto")
    story.append(tabla_resumen(d["resumen"], d["totales"]))
    story.append(Spacer(1, 4))
    story.append(Paragraph(
        "Los pagos requeridos por corte sólo consideran créditos con "
        "periodicidad semanal, quincenal o mensual.", ST_NOTA))

    story += titulo("Indicadores")
    story.append(caja_texto("No existen Indicadores Registrados"))

    story += titulo("Detalle de Cuentas")
    story.append(tabla_detalle(d["cuentas"]))

    story += titulo("Consultas Realizadas")
    story.append(tabla_consultas(d["consultas"]))

    story.append(Spacer(1, 10))
    story.append(Paragraph("FIN DEL REPORTE", _p(6.5, alignment=1)))

    doc.build(story)
    return salida, d


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("uso: generar_desde_xml.py <entrada.xml> [salida.pdf] "
                 "[--sin-mascara]")
    xml = sys.argv[1]
    salida = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("--") \
        else "reporte.pdf"
    mascara = "--sin-mascara" not in sys.argv

    ruta, d = construir(xml, salida, mascara)
    print(f"Generado: {ruta}  ({len(d['cuentas'])} cuentas, "
          f"{len(d['consultas'])} consultas, máscara={mascara})")