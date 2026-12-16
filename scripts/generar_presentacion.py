# -*- coding: utf-8 -*-
"""
Genera reports/Sustentacion_SaberPro_Unipamplona.pptx (12 diapositivas, 16:9) a partir de
reports/Guion_Sustentacion_PPT.md: títulos, viñetas "En pantalla", figuras reales de
reports/figures/ y el guion de cada diapositiva como notas del orador.

Ejecutar desde la raíz del repositorio:
    pip install python-pptx pillow
    python scripts/generar_presentacion.py
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

RAIZ = Path(__file__).resolve().parents[1]
GUION = RAIZ / "reports" / "Guion_Sustentacion_PPT.md"
FIGURAS = RAIZ / "reports" / "figures"
SALIDA = RAIZ / "reports" / "Sustentacion_SaberPro_Unipamplona.pptx"

# Paleta institucional sobria
AZUL = RGBColor(0x1F, 0x3A, 0x68)      # azul institucional (títulos, barras)
AZUL_CLARO = RGBColor(0xE8, 0xEE, 0xF6)
ROJO = RGBColor(0xB0, 0x1E, 0x2D)      # rojo institucional (acentos)
GRIS = RGBColor(0x40, 0x40, 0x40)
GRIS_SUAVE = RGBColor(0x8A, 0x8A, 0x8A)
BLANCO = RGBColor(0xFF, 0xFF, 0xFF)
FUENTE = "Calibri"

ANCHO, ALTO = Inches(13.333), Inches(7.5)
PIE = "Unipamplona SaberPro Analytics · Juan Diego Sepúlveda Pallares · Ingeniería de Sistemas"

# Figuras de cada diapositiva (las principales que pide la sustentación)
FIGURAS_POR_DIAPOSITIVA = {
    4: ["01_univ_distribucion_objetivo.png"],
    5: ["05_biv_riesgo_socioeconomico.png"],
    6: ["06_biv_riesgo_tecnologia_matricula.png"],
    7: ["16_modelo_matriz_confusion.png", "17_modelo_curva_roc.png"],
    8: ["18_modelo_odds_ratios.png"],
    9: ["19_prescriptivo_escenarios.png"],
    10: ["20_prescriptivo_sensibilidad_umbral.png"],
}


@dataclass
class Diapositiva:
    numero: int
    nombre: str
    tiempo: str
    titulo: str = ""
    subtitulo: str = ""
    vinetas: list[str] = field(default_factory=list)
    guion: str = ""


def leer_guion(ruta: Path) -> list[Diapositiva]:
    texto = ruta.read_text(encoding="utf-8")
    bloques = re.split(r"^## Diapositiva ", texto, flags=re.M)[1:]
    diapositivas = []
    for bloque in bloques:
        bloque = bloque.split("\n## ")[0]
        cab = re.match(r"(\d+) · (.+?) \((\d+:\d+)\)", bloque)
        d = Diapositiva(int(cab.group(1)), cab.group(2), cab.group(3))
        if m := re.search(r"^\*\*Título:\*\* (.+)$", bloque, re.M):
            d.titulo = m.group(1).strip()
        if m := re.search(r"^\*\*Subtítulo:\*\* (.+)$", bloque, re.M):
            d.subtitulo = m.group(1).strip()
        if m := re.search(r"\*\*En pantalla:\*\*\n((?:- .+\n?)+)", bloque):
            d.vinetas = [l[2:].strip() for l in m.group(1).strip().splitlines()]
        lineas_guion = [l[1:].strip() for l in bloque.splitlines() if l.startswith(">")]
        d.guion = " ".join(lineas_guion)
        diapositivas.append(d)
    return diapositivas


# ---------------------------------------------------------------- utilidades de dibujo
def rect(slide, x, y, w, h, color, forma=MSO_SHAPE.RECTANGLE):
    s = slide.shapes.add_shape(forma, x, y, w, h)
    s.fill.solid()
    s.fill.fore_color.rgb = color
    s.line.fill.background()
    s.shadow.inherit = False
    return s


def escribir_runs(parrafo, texto, tamano, color=GRIS, negrita_base=False):
    """Escribe texto con **negritas** de Markdown y `código`."""
    texto = texto.replace("`", "")
    for i, trozo in enumerate(re.split(r"\*\*", texto)):
        if not trozo:
            continue
        r = parrafo.add_run()
        r.text = trozo
        r.font.size = Pt(tamano)
        r.font.name = FUENTE
        r.font.bold = negrita_base or (i % 2 == 1)
        r.font.color.rgb = ROJO if (i % 2 == 1 and not negrita_base) else color


def caja_texto(slide, x, y, w, h, texto, tamano, color=GRIS, negrita=False,
               alinear=PP_ALIGN.LEFT, ancla=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = ancla
    tf.margin_left = tf.margin_right = Inches(0.05)
    for i, linea in enumerate(texto.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = alinear
        escribir_runs(p, linea, tamano, color, negrita)
    return tb


def vinetas(slide, x, y, w, h, items, tamano=18):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(12)
        p.line_spacing = 1.05
        marca = p.add_run()
        marca.text = "■  "
        marca.font.size = Pt(tamano - 6)
        marca.font.color.rgb = ROJO
        marca.font.name = FUENTE
        escribir_runs(p, item, tamano)
    return tb


def imagen_ajustada(slide, ruta: Path, x, y, w, h, marco=True):
    """Inserta la imagen centrada dentro de la caja (x, y, w, h) sin deformarla."""
    ancho_px, alto_px = Image.open(ruta).size
    escala = min(w / ancho_px, h / alto_px)
    ancho, alto = int(ancho_px * escala), int(alto_px * escala)
    px, py = x + (w - ancho) // 2, y + (h - alto) // 2
    if marco:
        borde = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, px - Inches(0.06), py - Inches(0.06),
                                       ancho + Inches(0.12), alto + Inches(0.12))
        borde.fill.solid()
        borde.fill.fore_color.rgb = BLANCO
        borde.line.color.rgb = RGBColor(0xD0, 0xD7, 0xE2)
        borde.line.width = Pt(0.75)
        borde.shadow.inherit = False
    slide.shapes.add_picture(str(ruta), Emu(px), Emu(py), Emu(ancho), Emu(alto))


def marco_comun(prs, d: Diapositiva, total: int):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    rect(slide, 0, 0, ANCHO, Inches(0.12), AZUL)
    rect(slide, Inches(0.6), Inches(1.22), Inches(1.4), Inches(0.06), ROJO)
    caja_texto(slide, Inches(0.6), Inches(0.35), Inches(11.4), Inches(0.85), d.titulo, 30,
               AZUL, negrita=True, ancla=MSO_ANCHOR.MIDDLE)
    caja_texto(slide, Inches(11.9), Inches(0.42), Inches(0.9), Inches(0.4), d.tiempo, 11,
               GRIS_SUAVE, alinear=PP_ALIGN.RIGHT)
    rect(slide, 0, Inches(7.05), ANCHO, Inches(0.45), AZUL)
    caja_texto(slide, Inches(0.6), Inches(7.1), Inches(10.5), Inches(0.35), PIE, 11, BLANCO,
               ancla=MSO_ANCHOR.MIDDLE)
    caja_texto(slide, Inches(11.6), Inches(7.1), Inches(1.2), Inches(0.35), f"{d.numero} / {total}",
               11, BLANCO, alinear=PP_ALIGN.RIGHT, ancla=MSO_ANCHOR.MIDDLE)
    slide.notes_slide.notes_text_frame.text = (
        f"Diapositiva {d.numero} · {d.nombre} · Tiempo: {d.tiempo}\n\n{d.guion}")
    return slide


# ---------------------------------------------------------------- tipos de diapositiva
def diapositiva_titulo(prs, d: Diapositiva):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    rect(slide, 0, 0, ANCHO, ALTO, AZUL)
    rect(slide, 0, Inches(5.1), ANCHO, Inches(0.08), ROJO)
    caja_texto(slide, Inches(0.9), Inches(0.8), Inches(11.5), Inches(0.5),
               "UNIVERSIDAD DE PAMPLONA · SEDE VILLA DEL ROSARIO", 16, RGBColor(0xC9, 0xD6, 0xEA),
               negrita=True)
    caja_texto(slide, Inches(0.9), Inches(1.9), Inches(11.5), Inches(1.2), d.titulo, 48, BLANCO,
               negrita=True)
    caja_texto(slide, Inches(0.9), Inches(3.15), Inches(11.5), Inches(1.2), d.subtitulo, 24,
               RGBColor(0xE6, 0xEC, 0xF5))
    lineas = [v.replace("·", "|") for v in d.vinetas]
    caja_texto(slide, Inches(0.9), Inches(5.45), Inches(11.5), Inches(0.45), lineas[2], 22, BLANCO,
               negrita=True)
    caja_texto(slide, Inches(0.9), Inches(5.95), Inches(11.5), Inches(0.9),
               f"{lineas[0]}\n{lineas[1]} | Diciembre de 2026", 15, RGBColor(0xC9, 0xD6, 0xEA))
    slide.notes_slide.notes_text_frame.text = (
        f"Diapositiva 1 · {d.nombre} · Tiempo: {d.tiempo}\n\n{d.guion}")


def diapositiva_lateral(prs, d, total, figuras, ancho_texto=4.9):
    slide = marco_comun(prs, d, total)
    vinetas(slide, Inches(0.6), Inches(1.6), Inches(ancho_texto), Inches(5.2), d.vinetas, 18)
    x0 = Inches(0.6 + ancho_texto + 0.3)
    ancho_fig = Inches(13.333 - 0.5) - x0
    if len(figuras) == 1:
        imagen_ajustada(slide, FIGURAS / figuras[0], x0, Inches(1.6), ancho_fig, Inches(5.2))
    else:
        mitad = (ancho_fig - Inches(0.25)) // 2
        for i, f in enumerate(figuras):
            imagen_ajustada(slide, FIGURAS / f, x0 + i * (mitad + Inches(0.25)), Inches(1.6),
                            mitad, Inches(5.2))
    return slide


def diapositiva_apilada(prs, d, total, figura):
    slide = marco_comun(prs, d, total)
    vinetas(slide, Inches(0.6), Inches(1.5), Inches(12.1), Inches(2.0), d.vinetas, 17)
    imagen_ajustada(slide, FIGURAS / figura, Inches(0.6), Inches(3.75), Inches(12.1), Inches(3.1))
    return slide


def tarjetas(slide, textos, y, alto, colores=None, tamano=16, titulos=None):
    n = len(textos)
    margen, sep = Inches(0.6), Inches(0.25)
    ancho = (ANCHO - 2 * margen - (n - 1) * sep) // n
    for i, texto in enumerate(textos):
        x = margen + i * (ancho + sep)
        color = (colores or [AZUL] * n)[i]
        rect(slide, x, y, ancho, alto, AZUL_CLARO)
        rect(slide, x, y, ancho, Inches(0.1), color)
        if titulos:
            caja_texto(slide, x + Inches(0.2), y + Inches(0.3), ancho - Inches(0.4), Inches(0.6),
                       titulos[i], 20, color, negrita=True)
        caja_texto(slide, x + Inches(0.2), y + Inches(1.0 if titulos else 0.35),
                   ancho - Inches(0.4), alto - Inches(1.2), texto, tamano)


def diapositiva_crisp(prs, d, total):
    slide = marco_comun(prs, d, total)
    fases = ["Negocio\n(A)", "Datos\n(B)", "Preparación\n(C)", "Análisis\n(D)", "Modelado\n(E)",
             "Evaluación\n(F)", "Despliegue\n(G)"]
    n, margen, sep = len(fases), Inches(0.6), Inches(0.12)
    ancho = (ANCHO - 2 * margen - (n - 1) * sep) // n
    for i in range(n):
        forma = slide.shapes.add_shape(MSO_SHAPE.CHEVRON if i else MSO_SHAPE.PENTAGON,
                                       margen + i * (ancho + sep), Inches(1.75), ancho, Inches(1.25))
        forma.fill.solid()
        forma.fill.fore_color.rgb = ROJO if i == n - 1 else AZUL
        forma.line.fill.background()
        forma.shadow.inherit = False
    # El texto va en cajas superpuestas, dibujadas después de todas las flechas
    for i, fase in enumerate(fases):
        caja_texto(slide, margen + i * (ancho + sep) + Inches(0.3), Inches(1.75),
                   ancho - Inches(0.45), Inches(1.25), fase, 13, BLANCO, negrita=True,
                   alinear=PP_ALIGN.CENTER, ancla=MSO_ANCHOR.MIDDLE)
    tarjetas(slide, ["ROC-AUC ≥ 0,72 en el conjunto de prueba",
                     "Recall ≥ 0,70: no dejar sin apoyo a quien está en riesgo",
                     "Superar la línea base, sin fuga de información y sin sobreajuste"],
             Inches(3.55), Inches(2.9), [AZUL, AZUL, ROJO], 18,
             ["Criterio 1", "Criterio 2", "Condiciones"])


def diapositiva_app(prs, d, total):
    slide = marco_comun(prs, d, total)
    pestanas = [("1. Panorama", "Indicadores generales y riesgo por variable y por población"),
                ("2. Modelo", "Métricas, curva ROC y tabla de Odds Ratios explicada"),
                ("3. Diagnóstico", "Perfil individual con predecir(): 59,1 %, alerta media y apoyos sugeridos"),
                ("4. Simulador", "Políticas completas: becas y equipos; riesgo de la sede de 48,3 % a 47,0 %")]
    tarjetas(slide, [t for _, t in pestanas], Inches(1.75), Inches(3.4),
             [AZUL, AZUL, ROJO, AZUL], 17, [n for n, _ in pestanas])
    caja = rect(slide, Inches(3.9), Inches(5.6), Inches(5.5), Inches(0.75), AZUL,
                MSO_SHAPE.ROUNDED_RECTANGLE)
    tf = caja.text_frame
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = "streamlit run app.py"
    r.font.name = "Consolas"
    r.font.size = Pt(20)
    r.font.color.rgb = BLANCO


def diapositiva_conclusiones(prs, d, total):
    slide = marco_comun(prs, d, total)
    titulos = ["Criterios cumplidos", "Prioridad local", "Uso ético", "Trabajo futuro"]
    textos = [v.split(": ", 1)[1] if ": " in v.split("**")[0] else v for v in d.vinetas]
    textos = [t[0].upper() + t[1:] if t[0].isalpha() else t for t in textos]
    tarjetas(slide, textos, Inches(1.75), Inches(4.2), [AZUL, ROJO, AZUL, AZUL], 17, titulos)
    caja_texto(slide, Inches(0.6), Inches(6.2), Inches(12.1), Inches(0.6),
               "Muchas gracias · Preguntas", 24, AZUL, negrita=True, alinear=PP_ALIGN.CENTER)


def main() -> None:
    diapositivas = leer_guion(GUION)
    assert len(diapositivas) == 12, f"Se esperaban 12 diapositivas y hay {len(diapositivas)}"
    prs = Presentation()
    prs.slide_width, prs.slide_height = ANCHO, ALTO
    total = len(diapositivas)
    for d in diapositivas:
        figs = FIGURAS_POR_DIAPOSITIVA.get(d.numero, [])
        if d.numero == 1:
            diapositiva_titulo(prs, d)
        elif d.numero == 2:
            slide = marco_comun(prs, d, total)
            vinetas(slide, Inches(0.6), Inches(1.7), Inches(7.4), Inches(5.0), d.vinetas, 20)
            tarjetas_x = Inches(8.5)
            for i, (titulo, texto, color) in enumerate([
                    ("Hoy", "Resultados conocidos después del examen, cuando ya es tarde", GRIS_SUAVE),
                    ("Propuesta", "Alerta temprana con datos previos al examen", ROJO)]):
                y = Inches(1.75 + i * 2.55)
                rect(slide, tarjetas_x, y, Inches(4.2), Inches(2.25), AZUL_CLARO)
                rect(slide, tarjetas_x, y, Inches(0.1), Inches(2.25), color)
                caja_texto(slide, tarjetas_x + Inches(0.3), y + Inches(0.2), Inches(3.7),
                           Inches(0.5), titulo, 20, color if i else AZUL, negrita=True)
                caja_texto(slide, tarjetas_x + Inches(0.3), y + Inches(0.8), Inches(3.7),
                           Inches(1.3), texto, 17)
        elif d.numero == 3:
            diapositiva_crisp(prs, d, total)
        elif d.numero == 9:
            diapositiva_apilada(prs, d, total, figs[0])
        elif d.numero == 7:
            diapositiva_lateral(prs, d, total, figs, ancho_texto=4.3)
        elif d.numero in (5, 6):
            diapositiva_lateral(prs, d, total, figs, ancho_texto=4.0)
        elif d.numero == 11:
            diapositiva_app(prs, d, total)
        elif d.numero == 12:
            diapositiva_conclusiones(prs, d, total)
        else:
            diapositiva_lateral(prs, d, total, figs)
    prs.save(SALIDA)
    usadas = sorted({f for fs in FIGURAS_POR_DIAPOSITIVA.values() for f in fs})
    print(f"Presentación generada: {SALIDA.relative_to(RAIZ)}")
    print(f"  Diapositivas: {len(prs.slides)} | figuras incrustadas: {len(usadas)}")
    print("  Notas del orador: guion completo en cada diapositiva")


if __name__ == "__main__":
    main()
