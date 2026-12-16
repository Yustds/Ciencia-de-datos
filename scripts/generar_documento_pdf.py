# -*- coding: utf-8 -*-
"""
Genera reports/Documento_Tecnico_APA7.pdf a partir de reports/Documento_Tecnico_APA7.md
con formato APA 7 (márgenes de 2,54 cm, Times/Liberation Serif, numeración de páginas,
encabezados APA, tablas APA e imágenes reales de reports/figures/ incrustadas).

Ejecutar desde la raíz del repositorio:
    pip install markdown weasyprint
    python scripts/generar_documento_pdf.py

En Windows, WeasyPrint necesita las bibliotecas GTK/Pango
(https://doc.courtbouillon.org/weasyprint/stable/first_steps.html#windows).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import markdown
from weasyprint import CSS, HTML

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

RAIZ = Path(__file__).resolve().parents[1]
ENTRADA = RAIZ / "reports" / "Documento_Tecnico_APA7.md"
SALIDA = RAIZ / "reports" / "Documento_Tecnico_APA7.pdf"
PAGINAS_MIN, PAGINAS_MAX = 15, 25

CSS_APA = r"""
@page {
  size: Letter;
  margin: 2.54cm;
  @top-right { content: counter(page); font-family: "Liberation Serif", "Times New Roman", serif;
               font-size: 11pt; }
}
@page portada { @top-right { content: counter(page); } }
html { font-family: "Liberation Serif", "Times New Roman", Times, serif; font-size: 11pt;
       line-height: 1.32; color: #000; }
body { margin: 0; }
p { margin: 0 0 0.35em 0; text-align: left; orphans: 3; widows: 3; }
.portada { page: portada; text-align: center; padding-top: 2.5cm; line-height: 2; }
.portada p { text-align: center; margin: 0; }
h1, h2, h3 { font-weight: bold; page-break-after: avoid; break-after: avoid; line-height: 1.3; }
h2 { font-size: 12.5pt; text-align: center; margin: 1.1em 0 0.5em 0; }
h3 { font-size: 11.5pt; text-align: left; margin: 0.9em 0 0.35em 0; }
h4 { font-size: 11.5pt; font-style: italic; margin: 0.8em 0 0.3em 0; }
h2#referencias, h2.anexo { page-break-before: always; break-before: page; }
ul, ol { margin: 0.2em 0 0.5em 1.2em; padding-left: 0.6em; }
li { margin-bottom: 0.15em; }
code { font-family: "Liberation Mono", "Courier New", monospace; font-size: 9.5pt; }
sup, sub { font-size: 70%; line-height: 0; }
/* Índices con número de página */
.indice ul { list-style: none; margin-left: 0; padding-left: 0; }
.indice ul ul { padding-left: 1.2em; }
.indice li { line-height: 1.22; margin: 0; font-size: 10.5pt; }
.indice a { color: #000; text-decoration: none; }
.indice li.cap { font-weight: bold; margin-top: 0.15em; }
.indice li.sub { padding-left: 1.2em; }
.indice li.sub a::after { font-weight: normal; }
.indice a::after { content: leader('.') target-counter(attr(href), page); }
/* Tablas APA: solo líneas horizontales */
.tabla-titulo { page-break-after: avoid; break-after: avoid; margin-bottom: 0; }
.tabla-nombre { font-style: italic; page-break-after: avoid; break-after: avoid; }
table { border-collapse: collapse; width: 100%; font-size: 8.8pt; line-height: 1.25;
        margin: 0.25em 0 0.9em 0; border-top: 1.2px solid #000; border-bottom: 1.2px solid #000; }
thead th { border-bottom: 0.8px solid #000; text-align: left; padding: 3px 4px; font-weight: bold;
           vertical-align: bottom; }
td { padding: 2.5px 4px; vertical-align: top; }
tr { page-break-inside: avoid; break-inside: avoid; }
/* Figuras APA */
figure.fig { margin: 0.6em 0 0.9em 0; page-break-inside: avoid; break-inside: avoid; text-align: left; }
figure.fig .fig-num { font-weight: bold; margin: 0; }
figure.fig .fig-titulo { font-style: italic; margin: 0 0 0.25em 0; }
figure.fig img { display: block; margin: 0 auto; max-width: 100%; max-height: 6.6cm; }
figure.fig.ancha img { max-height: 8cm; }
.referencias p { padding-left: 1.27cm; text-indent: -1.27cm; margin-bottom: 0.5em; }
blockquote { margin: 0.4em 1.2em; font-style: italic; }
"""

FIG_ANCHAS = {"05", "06", "07", "12", "13"}


def slug(texto: str) -> str:
    import unicodedata
    t = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def preparar_markdown(md: str) -> str:
    # La portada usa HTML con Markdown dentro: md_in_html necesita markdown="1"
    md = md.replace('<div align="center">', '<div class="portada" markdown="1">', 1)
    # Índice: "- 1. Introducción" se interpretaría como una lista numerada anidada (todas en "1.")
    md = re.sub(r"^- (\d+)\. ", r"- \1\\. ", md, flags=re.M)
    # Notación científica y subíndices con <sup>/<sub> reales: se ven y se copian bien en cualquier lector
    sup = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻", "0123456789−")
    md = re.sub(r"10([⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+)", lambda m: f"10<sup>{m.group(1).translate(sup)}</sup>", md)
    md = md.replace("H₀", "H<sub>0</sub>").replace("H₁", "H<sub>1</sub>")
    return md


def postprocesar_html(html: str) -> str:
    # Ids en encabezados
    def con_id(m):
        nivel, texto = m.group(1), m.group(2)
        limpio = re.sub(r"<[^>]+>", "", texto)
        clase = ' class="anexo"' if limpio.startswith("Anexo") else ""
        return f'<h{nivel} id="{slug(limpio)}"{clase}>{texto}</h{nivel}>'
    html = re.sub(r"<h([23])>(.*?)</h\1>", con_id, html)

    # Títulos de tabla APA: <p><strong>Tabla N</strong></p><p><em>Título</em></p>
    html = re.sub(r"<p><strong>Tabla (\d+)</strong></p>\s*<p><em>(.*?)</em></p>",
                  r'<p class="tabla-titulo" id="tabla-\1"><strong>Tabla \1</strong></p>'
                  r'<p class="tabla-nombre">\2</p>', html)

    # Figuras APA: número, título e imagen en un bloque que no se parte
    def figura(m):
        n, titulo, alt, src = m.group(1), m.group(2), m.group(3), m.group(4)
        clase = "fig ancha" if src.split("/")[-1][:2] in FIG_ANCHAS else "fig"
        return (f'<figure class="{clase}" id="figura-{n}"><p class="fig-num">Figura {n}</p>'
                f'<p class="fig-titulo">{titulo}</p><img src="{src}" alt="{alt}"></figure>')
    html = re.sub(r'<p><strong>Figura (\d+)</strong></p>\s*<p><em>(.*?)</em></p>\s*'
                  r'<p><img alt="([^"]*)" src="([^"]+)"\s*/?></p>', figura, html)

    # Índices: enlazar a encabezados, tablas y figuras para mostrar la página
    def indice(seccion_id: str, html: str, enlazar) -> str:
        patron = re.compile(rf'(<h2 id="{seccion_id}">.*?</h2>\s*)(<ul>.*?</ul>)(\s*)', re.S)
        m = patron.search(html)
        if not m:
            return html
        lista = re.sub(r"<li>([^<\n]+)", lambda x: enlazar(x.group(1).strip()), m.group(2))
        return html[:m.start()] + m.group(1) + f'<div class="indice">{lista}</div>' + m.group(3) + html[m.end():]

    ids = set(re.findall(r'id="([^"]+)"', html))

    def enlace_contenido(t):
        s = slug(t)
        clase = ' class="sub"' if re.match(r"\d+\.\d+ ", t) else ' class="cap"'
        return f'<li{clase}><a href="#{s}">{t}</a>' if s in ids else f"<li{clase}>{t}"

    def enlace_tabla(t):
        n = re.match(r"Tabla (\d+)", t)
        return f'<li><a href="#tabla-{n.group(1)}">{t}</a>' if n else f"<li>{t}"

    def enlace_figura(t):
        n = re.match(r"Figura (\d+)", t)
        return f'<li><a href="#figura-{n.group(1)}">{t}</a>' if n else f"<li>{t}"

    html = indice("indice-de-contenido", html, enlace_contenido)
    html = indice("indice-de-tablas", html, enlace_tabla)
    html = indice("indice-de-figuras", html, enlace_figura)

    # Referencias con sangría francesa
    html = re.sub(r'(<h2 id="referencias">Referencias</h2>)(.*?)(<div style="page-break-after)',
                  r'\1<div class="referencias">\2</div>\3', html, flags=re.S)
    return html


def contar_paginas(documento) -> dict:
    inicio = fin = anexo = None
    for i, pagina in enumerate(documento.pages, start=1):
        anclas = pagina.anchors
        if inicio is None and "1-introduccion" in anclas:
            inicio = i
        if fin is None and "referencias" in anclas:
            fin = i
        if anexo is None and any(a.startswith("anexo-a") for a in anclas):
            anexo = i
    total = len(documento.pages)
    return {"total": total, "inicio_cuerpo": inicio, "inicio_referencias": fin,
            "inicio_anexo": anexo,
            "cuerpo": (fin - inicio) if inicio and fin else None,
            "antes_de_anexos": (anexo - 1) if anexo else total}


def main() -> None:
    md = preparar_markdown(ENTRADA.read_text(encoding="utf-8"))
    cuerpo = markdown.markdown(md, extensions=["tables", "md_in_html", "sane_lists"])
    html = postprocesar_html(cuerpo)
    documento_html = (f'<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">'
                      f'<title>Documento técnico - Unipamplona SaberPro Analytics</title></head>'
                      f'<body>{html}</body></html>')
    doc = HTML(string=documento_html, base_url=str(ENTRADA.parent)).render(
        stylesheets=[CSS(string=CSS_APA)])
    doc.write_pdf(SALIDA)
    c = contar_paginas(doc)
    n_img = len(re.findall(r"<img ", html))
    print(f"PDF generado: {SALIDA.relative_to(RAIZ)}")
    print(f"  Páginas totales: {c['total']} | figuras incrustadas: {n_img}")
    print(f"  Cuerpo (Introducción a Conclusiones): páginas {c['inicio_cuerpo']} a "
          f"{c['inicio_referencias'] - 1} = {c['cuerpo']} páginas")
    print(f"  Páginas antes de anexos (incluye portada, resumen, índices y referencias): "
          f"{c['antes_de_anexos']}")
    ok = PAGINAS_MIN <= c["cuerpo"] <= PAGINAS_MAX
    print(f"  Rango exigido {PAGINAS_MIN}-{PAGINAS_MAX} páginas para el cuerpo: "
          f"{'CUMPLE' if ok else 'NO CUMPLE'}")


if __name__ == "__main__":
    main()
