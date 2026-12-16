# -*- coding: utf-8 -*-
"""
Crea ProyectoFinal_Sepulveda.zip en la raíz del proyecto con todos los entregables.

Ejecutar desde la raíz del repositorio (después de generar el PDF y el PowerPoint):
    python scripts/empaquetar_entrega.py
"""

from __future__ import annotations

import sys
import zipfile
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

RAIZ = Path(__file__).resolve().parents[1]
DESTINO = RAIZ / "ProyectoFinal_Sepulveda.zip"
CARPETA_ZIP = "ProyectoFinal_Sepulveda"

ENTREGABLES = [
    "src", "app.py", "notebook_proyecto_final.ipynb", "requirements.txt", "README.md",
    "data", "models", "reports/Documento_Tecnico_APA7.pdf",
    "reports/Sustentacion_SaberPro_Unipamplona.pptx", "reports/figures",
]
# Complementos útiles que también se incluyen si existen
OPCIONALES = [".streamlit/config.toml", "scripts", "reports/tablas", "reports/hallazgos_principales.md",
              "reports/Documento_Tecnico_APA7.md", "reports/Guion_Sustentacion_PPT.md"]
EXCLUIR = {"__pycache__", ".ipynb_checkpoints", ".DS_Store"}


def archivos(ruta: Path):
    if ruta.is_file():
        yield ruta
    else:
        for f in sorted(ruta.rglob("*")):
            if f.is_file() and not EXCLUIR.intersection(f.parts) and f.suffix != ".pyc":
                yield f


def main() -> None:
    faltan = [e for e in ENTREGABLES if not (RAIZ / e).exists()]
    if faltan:
        sys.exit("Faltan entregables obligatorios: " + ", ".join(faltan)
                 + "\nGenere el PDF y el PowerPoint con los scripts de scripts/ antes de empaquetar.")
    n, bytes_orig = 0, 0
    with zipfile.ZipFile(DESTINO, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for entrada in ENTREGABLES + [o for o in OPCIONALES if (RAIZ / o).exists()]:
            for f in archivos(RAIZ / entrada):
                z.write(f, f"{CARPETA_ZIP}/{f.relative_to(RAIZ).as_posix()}")
                n += 1
                bytes_orig += f.stat().st_size
    with zipfile.ZipFile(DESTINO) as z:
        assert z.testzip() is None, "El ZIP está dañado"
        nombres = z.namelist()
    for e in ENTREGABLES:
        assert any(x.startswith(f"{CARPETA_ZIP}/{e}") for x in nombres), e
    print(f"ZIP creado: {DESTINO.name}")
    print(f"  Archivos: {n} | tamaño original {bytes_orig / 1e6:.1f} MB | "
          f"comprimido {DESTINO.stat().st_size / 1e6:.1f} MB")
    for e in ENTREGABLES:
        print(f"  [OK] {e}")


if __name__ == "__main__":
    main()
