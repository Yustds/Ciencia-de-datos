# -*- coding: utf-8 -*-
"""Utilidades comunes para generar los documentos Word con python-docx."""

from __future__ import annotations

from docx import Document
from docx.enum.section import WD_ORIENT  # noqa: F401  (disponible para quien lo necesite)
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

AZUL = RGBColor(0x1F, 0x3A, 0x68)
ROJO = RGBColor(0xB0, 0x1E, 0x2D)
GRIS = RGBColor(0x55, 0x55, 0x55)


def nuevo_documento() -> Document:
    doc = Document()
    for s in doc.sections:
        s.top_margin = s.bottom_margin = Cm(2.54)
        s.left_margin = s.right_margin = Cm(2.54)
    estilo = doc.styles["Normal"]
    estilo.font.name = "Calibri"
    estilo.font.size = Pt(11)
    estilo.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    estilo.paragraph_format.space_after = Pt(6)
    estilo.paragraph_format.line_spacing = 1.15
    for nivel, tam, color in [(1, 16, AZUL), (2, 13, AZUL), (3, 11.5, ROJO)]:
        h = doc.styles[f"Heading {nivel}"]
        h.font.name = "Calibri"
        h.font.size = Pt(tam)
        h.font.bold = True
        h.font.color.rgb = color
        h.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
        h.paragraph_format.space_before = Pt(14 if nivel == 1 else 10)
        h.paragraph_format.space_after = Pt(4)
        h.paragraph_format.keep_with_next = True
    numeracion_paginas(doc)
    return doc


def numeracion_paginas(doc: Document) -> None:
    p = doc.sections[0].footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    for tipo, texto in [("begin", None), (None, "PAGE"), ("end", None)]:
        if tipo:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), tipo)
        else:
            el = OxmlElement("w:instrText")
            el.set(qn("xml:space"), "preserve")
            el.text = texto
        run._r.append(el)
    run.font.size = Pt(9)
    run.font.color.rgb = GRIS


def portada(doc: Document, titulo: str, subtitulo: str, lineas: list[str]) -> None:
    for _ in range(4):
        doc.add_paragraph()
    for texto, tam, color, negrita in [
            ("UNIVERSIDAD DE PAMPLONA", 15, AZUL, True),
            ("Sede Villa del Rosario · Facultad de Ingenierías y Arquitectura", 11, GRIS, False),
            ("Programa de Ingeniería de Sistemas", 11, GRIS, False)]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(texto)
        r.font.size, r.font.bold, r.font.color.rgb = Pt(tam), negrita, color
    for _ in range(3):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(titulo)
    r.font.size, r.font.bold, r.font.color.rgb = Pt(24), True, AZUL
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(subtitulo)
    r.font.size, r.font.color.rgb = Pt(13), ROJO
    for _ in range(4):
        doc.add_paragraph()
    for texto in lineas:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(2)
        p.add_run(texto).font.size = Pt(11)
    salto(doc)


def salto(doc: Document) -> None:
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def parrafo(doc: Document, texto: str, cursiva: bool = False, estilo: str | None = None):
    """Párrafo con **negritas** y `código` al estilo Markdown."""
    p = doc.add_paragraph(style=estilo)
    _runs(p, texto, cursiva)
    return p


def _runs(p, texto: str, cursiva: bool = False) -> None:
    import re
    for trozo in re.split(r"(\*\*.+?\*\*|`.+?`)", texto):
        if not trozo:
            continue
        if trozo.startswith("**"):
            r = p.add_run(trozo[2:-2])
            r.bold = True
        elif trozo.startswith("`"):
            r = p.add_run(trozo[1:-1])
            r.font.name = "Consolas"
            r.font.size = Pt(10)
            r.font.color.rgb = RGBColor(0x8B, 0x1A, 0x1A)
        else:
            r = p.add_run(trozo)
        r.italic = cursiva or None


def vinetas(doc: Document, items: list[str], numeradas: bool = False) -> None:
    for item in items:
        p = doc.add_paragraph(style="List Number" if numeradas else "List Bullet")
        p.paragraph_format.space_after = Pt(3)
        _runs(p, item)


def cita(doc: Document, texto: str, etiqueta: str | None = None) -> None:
    """Bloque destacado (lo que se dice en voz alta)."""
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    celda = t.cell(0, 0)
    sombrear(celda, "EEF3FA")
    borde_izquierdo(celda, "1F3A68")
    celda.paragraphs[0].text = ""
    if etiqueta:
        r = celda.paragraphs[0].add_run(etiqueta + "\n")
        r.bold = True
        r.font.color.rgb = AZUL
        r.font.size = Pt(10)
    _runs(celda.paragraphs[0], texto)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def tabla(doc: Document, encabezados: list[str], filas: list[list[str]],
          anchos: list[float] | None = None, tam: float = 9.5) -> None:
    t = doc.add_table(rows=1, cols=len(encabezados))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(encabezados):
        c = t.rows[0].cells[i]
        c.text = ""
        r = c.paragraphs[0].add_run(h)
        r.bold, r.font.size, r.font.color.rgb = True, Pt(tam), RGBColor(0xFF, 0xFF, 0xFF)
        sombrear(c, "1F3A68")
    for k, fila in enumerate(filas):
        celdas = t.add_row().cells
        for i, v in enumerate(fila):
            celdas[i].text = ""
            _runs(celdas[i].paragraphs[0], str(v))
            for r in celdas[i].paragraphs[0].runs:
                r.font.size = Pt(tam)
            if k % 2:
                sombrear(celdas[i], "F3F6FA")
    if anchos:
        fijar_anchos(t, anchos)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def sombrear(celda, color_hex: str) -> None:
    tcPr = celda._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color_hex)
    tcPr.append(shd)


def borde_izquierdo(celda, color_hex: str) -> None:
    tcPr = celda._tc.get_or_add_tcPr()
    bordes = OxmlElement("w:tcBorders")
    for lado in ("top", "left", "bottom", "right"):
        b = OxmlElement(f"w:{lado}")
        if lado == "left":
            b.set(qn("w:val"), "single")
            b.set(qn("w:sz"), "24")
            b.set(qn("w:color"), color_hex)
        else:
            b.set(qn("w:val"), "nil")
        bordes.append(b)
    tcPr.append(bordes)


def codigo(doc: Document, texto: str) -> None:
    t = doc.add_table(rows=1, cols=1)
    celda = t.cell(0, 0)
    sombrear(celda, "F4F4F4")
    p = celda.paragraphs[0]
    r = p.add_run(texto)
    r.font.name = "Consolas"
    r.font.size = Pt(9)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def fijar_anchos(t, anchos: list[float]) -> None:
    """Anchos de columna que respetan Word y LibreOffice (grid + celdas, sin autoajuste)."""
    t.autofit = False
    grid = t._tbl.tblGrid
    for i, col in enumerate(grid.findall(qn("w:gridCol"))):
        if i < len(anchos):
            col.set(qn("w:w"), str(int(Cm(anchos[i]).twips)))
    for fila in t.rows:
        for i, w in enumerate(anchos):
            fila.cells[i].width = Cm(w)
