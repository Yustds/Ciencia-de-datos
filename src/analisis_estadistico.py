# -*- coding: utf-8 -*-
"""
Unipamplona SaberPro Analytics
Sección D - Análisis exploratorio e inferencial.

Ejecutar desde la raíz del repositorio (después de src/preprocesamiento.py):
    python src/analisis_estadistico.py

Entradas:
    data/processed/saber_pro_limpio.csv

Salidas:
    reports/figures/*.png                     Figuras a 300 DPI (univariadas,
                                              bivariadas y multivariadas)
    reports/tablas/prueba_chi2.csv            Chi-cuadrado + V de Cramér
    reports/tablas/prueba_edad_riesgo.csv     Normalidad, Levene, t de Welch
                                              y U de Mann-Whitney para edad
    reports/hallazgos_principales.md          Los 5 hallazgos principales
"""

from __future__ import annotations

import sys
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # sin ventana: sólo exporta archivos
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats

# Consola de Windows (cp1252): forzar UTF-8 para imprimir tildes y símbolos
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, str(Path(__file__).resolve().parent))
from preprocesamiento import (  # noqa: E402
    OBJETIVO, PREDICTORAS_CATEGORICAS, RUTA_LIMPIO, UMBRAL_RIESGO,
)

RAIZ = Path(__file__).resolve().parents[1]
DIR_FIG = RAIZ / "reports" / "figures"
DIR_TABLAS = RAIZ / "reports" / "tablas"
RUTA_HALLAZGOS = RAIZ / "reports" / "hallazgos_principales.md"
DPI = 300
ALFA = 0.05

# Paleta: azul = satisfactorio (0), naranja = riesgo (1); secuencial azul
COLOR_OK = "#257de0"
COLOR_RIESGO = "#f47230"
COLOR_NEUTRO = "#8c8c8c"
COLOR_TEXTO = "#191919"
PALETA_OBJ = {0: COLOR_OK, 1: COLOR_RIESGO}
ETIQUETAS_OBJ = {0: "Satisfactorio (≥150)", 1: "Riesgo (<150)"}

NOMBRES = {
    "edad": "Edad (años)",
    "estu_genero": "Género",
    "fami_estratovivienda": "Estrato de la vivienda",
    "estu_horassemanatrabaja": "Horas de trabajo semanales",
    "fami_tienecomputador": "Tiene computador",
    "fami_tieneinternet": "Tiene internet",
    "fami_tienelavadora": "Tiene lavadora",
    "fami_tieneautomovil": "Tiene automóvil",
    "fami_educacionpadre": "Educación del padre",
    "fami_educacionmadre": "Educación de la madre",
    "estu_valormatriculauniversidad": "Valor de la matrícula",
    "estu_pagomatriculabeca": "Paga matrícula con beca",
    "estu_pagomatriculacredito": "Paga matrícula con crédito",
    "estu_pagomatriculapadres": "Padres pagan la matrícula",
    "estu_pagomatriculapropio": "Paga matrícula con recursos propios",
    "inst_origen": "Origen de la institución",
    "inst_caracter_academico": "Carácter académico",
    "puntaje_global": "Puntaje global (puntos)",
    OBJETIVO: "Riesgo de bajo desempeño",
}

# Órdenes lógicos para variables ordinales
ORDEN = {
    "fami_estratovivienda": ["Estrato 1", "Estrato 2", "Estrato 3", "Estrato 4",
                             "Estrato 5", "Estrato 6", "Sin Estrato", "Sin información"],
    "estu_horassemanatrabaja": ["No trabaja", "Menos de 10 horas", "Entre 11 y 20 horas",
                                "Entre 21 y 30 horas", "Más de 30 horas", "Sin información"],
    "fami_educacionpadre": [
        "Ninguno", "Primaria incompleta", "Primaria completa",
        "Secundaria (Bachillerato) incompleta", "Secundaria (Bachillerato) completa",
        "Técnica o tecnológica incompleta", "Técnica o tecnológica completa",
        "Educación profesional incompleta", "Educación profesional completa",
        "Postgrado", "No sabe / No aplica"],
    "estu_valormatriculauniversidad": [
        "No pagó matrícula", "Menos de 500 mil", "Entre 500 mil y menos de 1 millón",
        "Entre 1 millón y menos de 2.5 millones",
        "Entre 2.5 millones y menos de 4 millones",
        "Entre 4 millones y menos de 5.5 millones",
        "Entre 5.5 millones y menos de 7 millones", "Más de 7 millones"],
}
ORDEN["fami_educacionmadre"] = ORDEN["fami_educacionpadre"]

# Codificación ordinal (sólo para la matriz de correlación de Spearman)
ORDINAL = {
    "fami_estratovivienda": {f"Estrato {i}": i for i in range(1, 7)} | {"Sin Estrato": 0},
    "estu_horassemanatrabaja": {"No trabaja": 0, "Menos de 10 horas": 1,
                                "Entre 11 y 20 horas": 2, "Entre 21 y 30 horas": 3,
                                "Más de 30 horas": 4},
    "fami_educacionpadre": {c: i for i, c in enumerate(ORDEN["fami_educacionpadre"][:-1])},
    "fami_educacionmadre": {c: i for i, c in enumerate(ORDEN["fami_educacionmadre"][:-1])},
    "estu_valormatriculauniversidad": {
        c: i for i, c in enumerate(ORDEN["estu_valormatriculauniversidad"])},
    "fami_tienecomputador": {"No": 0, "Si": 1},
    "fami_tieneinternet": {"No": 0, "Si": 1},
    "fami_tieneautomovil": {"No": 0, "Si": 1},
}


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------
def configurar_estilo() -> None:
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update({
        "figure.dpi": 100,
        "savefig.dpi": DPI,
        "savefig.bbox": "tight",
        "axes.titleweight": "bold",
        "axes.titlesize": 13,
        "axes.labelsize": 11,
        "axes.edgecolor": "#cccccc",
        "axes.labelcolor": COLOR_TEXTO,
        "text.color": COLOR_TEXTO,
        "grid.color": "#e6e6e6",
        "grid.linewidth": 0.8,
        "legend.frameon": False,
        "font.family": "DejaVu Sans",
    })


def guardar(fig, nombre: str, figuras: list[str]) -> None:
    ruta = DIR_FIG / nombre
    fig.savefig(ruta, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    figuras.append(nombre)
    print(f"  ✓ {ruta.relative_to(RAIZ)}")


def nombre(col: str) -> str:
    return NOMBRES.get(col, col)


def orden_de(df: pd.DataFrame, col: str) -> list[str]:
    presentes = df[col].unique().tolist()
    if col in ORDEN:
        base = [c for c in ORDEN[col] if c in presentes]
        return base + [c for c in presentes if c not in base]
    return df[col].value_counts().index.tolist()


def envolver(etiquetas, ancho: int = 22) -> list[str]:
    return ["\n".join(textwrap.wrap(str(e), ancho)) for e in etiquetas]


def tasa_riesgo(df: pd.DataFrame, col: str) -> pd.DataFrame:
    t = df.groupby(col, observed=True)[OBJETIVO].agg(["mean", "size"])
    t["mean"] *= 100
    return t.reindex(orden_de(df, col))


def cramers_v(tabla: pd.DataFrame) -> float:
    chi2 = stats.chi2_contingency(tabla, correction=False)[0]
    n = tabla.to_numpy().sum()
    r, k = tabla.shape
    return float(np.sqrt(chi2 / (n * (min(r, k) - 1)))) if min(r, k) > 1 else 0.0


# ---------------------------------------------------------------------------
# D1. Gráficos univariados
# ---------------------------------------------------------------------------
def graficos_univariados(df: pd.DataFrame, figuras: list[str]) -> None:
    print("\n D1. Univariados")
    tasa_global = df[OBJETIVO].mean() * 100

    # 1. Distribución de la variable objetivo
    fig, ax = plt.subplots(figsize=(7, 4.5))
    conteo = df[OBJETIVO].value_counts().sort_index()
    barras = ax.bar([ETIQUETAS_OBJ[i] for i in conteo.index], conteo.values,
                    color=[PALETA_OBJ[i] for i in conteo.index], width=0.55)
    for b, v in zip(barras, conteo.values):
        ax.annotate(f"{v:,}\n({v / len(df) * 100:.1f}%)",
                    (b.get_x() + b.get_width() / 2, v), ha="center",
                    va="bottom", fontsize=10, xytext=(0, 3), textcoords="offset points")
    ax.set_title("Distribución de la variable objetivo riesgo_bajo_desempeno")
    ax.set_ylabel("Número de estudiantes")
    ax.set_xlabel("Clase (umbral: puntaje global de 150 puntos)")
    ax.set_ylim(0, conteo.max() * 1.18)
    ax.yaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
    guardar(fig, "01_univ_distribucion_objetivo.png", figuras)

    # 2. Histograma del puntaje global
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.histplot(df["puntaje_global"], bins=45, kde=True, color=COLOR_OK,
                 edgecolor="white", linewidth=0.5, ax=ax)
    ax.axvline(UMBRAL_RIESGO, color=COLOR_RIESGO, lw=2, ls="--",
               label=f"Umbral de riesgo = {UMBRAL_RIESGO}")
    ax.axvline(df["puntaje_global"].mean(), color=COLOR_TEXTO, lw=1.5,
               label=f"Media = {df['puntaje_global'].mean():.1f}")
    ax.set_title("Distribución del puntaje global Saber Pro (promedio de 5 módulos)")
    ax.set_xlabel("Puntaje global (puntos, escala 0-300)")
    ax.set_ylabel("Número de estudiantes")
    ax.legend()
    guardar(fig, "02_univ_hist_puntaje_global.png", figuras)

    # 3. Edad: histograma + boxplot
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9, 6), sharex=True,
                                   gridspec_kw={"height_ratios": [3, 1]})
    sns.histplot(df["edad"], binwidth=1, color=COLOR_OK, edgecolor="white", ax=ax1)
    ax1.axvline(df["edad"].mean(), color=COLOR_TEXTO, lw=1.5,
                label=f"Media = {df['edad'].mean():.1f} años")
    ax1.axvline(df["edad"].median(), color=COLOR_RIESGO, lw=1.5, ls="--",
                label=f"Mediana = {df['edad'].median():.0f} años")
    ax1.set_title("Distribución de la edad al presentar Saber Pro")
    ax1.set_ylabel("Número de estudiantes")
    ax1.legend()
    sns.boxplot(x=df["edad"], color="#cfe2f8", fliersize=2, ax=ax2,
                flierprops={"markerfacecolor": COLOR_RIESGO, "markeredgecolor": "none"})
    ax2.set_xlabel("Edad (años)")
    ax2.set_title("Boxplot (puntos = atípicos por IQR)", fontsize=10, fontweight="normal")
    guardar(fig, "03_univ_edad_hist_boxplot.png", figuras)

    # 4. Panel de frecuencias de variables categóricas clave
    clave = ["fami_estratovivienda", "estu_horassemanatrabaja", "estu_genero",
             "fami_tienecomputador", "fami_tieneinternet", "inst_origen"]
    fig, axes = plt.subplots(2, 3, figsize=(16, 9))
    for ax, col in zip(axes.ravel(), clave):
        orden = orden_de(df, col)
        pct = df[col].value_counts(normalize=True).reindex(orden) * 100
        ax.barh(envolver(orden, 20), pct.values, color=COLOR_OK, height=0.6)
        ax.invert_yaxis()
        ax.set_title(nombre(col), fontsize=11)
        ax.set_xlabel("Estudiantes (%)")
        ax.xaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
        for i, v in enumerate(pct.values):
            ax.text(v + 0.5, i, f"{v:.1f}%", va="center", fontsize=8)
        ax.set_xlim(0, pct.max() * 1.2)
    fig.suptitle("Frecuencia relativa de variables socioeconómicas y del entorno",
                 fontsize=14, fontweight="bold")
    fig.tight_layout()
    guardar(fig, "04_univ_frecuencias_categoricas.png", figuras)
    print(f"    Tasa global de riesgo: {tasa_global:.2f}%")


# ---------------------------------------------------------------------------
# D2. Gráficos bivariados
# ---------------------------------------------------------------------------
def _barras_tasa(ax, df: pd.DataFrame, col: str, tasa_global: float) -> None:
    t = tasa_riesgo(df, col)
    ax.barh(envolver(t.index, 44), t["mean"].values, color=COLOR_RIESGO, height=0.6)
    ax.axvline(tasa_global, color=COLOR_TEXTO, lw=1.2, ls="--",
               label=f"Promedio general ({tasa_global:.1f}%)")
    ax.invert_yaxis()
    for i, (v, n) in enumerate(zip(t["mean"].values, t["size"].values)):
        ax.text(v + 0.8, i, f"{v:.1f}% (n={n:,})", va="center", fontsize=8)
    ax.set_xlim(0, 100)
    ax.set_xlabel("Estudiantes en riesgo (%)")
    ax.xaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    ax.set_title(nombre(col), fontsize=11)


def graficos_bivariados(df: pd.DataFrame, figuras: list[str]) -> None:
    print("\n D2. Bivariados")
    tasa_global = df[OBJETIVO].mean() * 100

    # 5-6. Tasa de riesgo por variable (paneles)
    grupos = {
        "05_biv_riesgo_socioeconomico.png": (
            "Tasa de riesgo según condiciones socioeconómicas y laborales",
            ["fami_estratovivienda", "estu_horassemanatrabaja",
             "fami_educacionmadre", "fami_educacionpadre"]),
        "06_biv_riesgo_tecnologia_matricula.png": (
            "Tasa de riesgo según acceso tecnológico, bienes y financiación",
            ["fami_tienecomputador", "fami_tieneinternet", "fami_tieneautomovil",
             "estu_valormatriculauniversidad", "estu_pagomatriculapadres",
             "estu_pagomatriculacredito"]),
        "07_biv_riesgo_institucional.png": (
            "Tasa de riesgo según género y tipo de institución",
            ["estu_genero", "inst_origen", "inst_caracter_academico",
             "estu_pagomatriculabeca"]),
    }
    for archivo, (titulo, cols) in grupos.items():
        ncol = 2
        nfil = int(np.ceil(len(cols) / ncol))
        alto = sum(max(3.2, 0.42 * max(df[c].nunique() for c in cols[i:i + ncol]))
                   for i in range(0, len(cols), ncol))
        fig, axes = plt.subplots(nfil, ncol, figsize=(17, alto + 1.2))
        axes = np.atleast_1d(axes).ravel()
        for ax, col in zip(axes, cols):
            _barras_tasa(ax, df, col, tasa_global)
        for ax in axes[len(cols):]:
            ax.axis("off")
        axes[0].legend(loc="lower right", fontsize=8)
        fig.suptitle(titulo, fontsize=14, fontweight="bold")
        fig.tight_layout()
        guardar(fig, archivo, figuras)

    # 8. Edad vs riesgo (violín + boxplot)
    fig, ax = plt.subplots(figsize=(8, 5.5))
    datos = df.assign(clase=df[OBJETIVO].map(ETIQUETAS_OBJ))
    orden_cls = [ETIQUETAS_OBJ[0], ETIQUETAS_OBJ[1]]
    sns.violinplot(data=datos, x="clase", y="edad", hue="clase", order=orden_cls,
                   palette={ETIQUETAS_OBJ[k]: v for k, v in PALETA_OBJ.items()},
                   inner=None, cut=0, linewidth=0, legend=False, ax=ax)
    for c in ax.collections:
        c.set_alpha(0.35)
    sns.boxplot(data=datos, x="clase", y="edad", order=orden_cls, width=0.18,
                color="white", fliersize=1.5, ax=ax)
    for i, k in enumerate([0, 1]):
        med = df.loc[df[OBJETIVO] == k, "edad"].median()
        ax.text(i + 0.14, med, f"Mediana {med:.0f}", va="center", fontsize=9)
    ax.set_title("Edad según riesgo de bajo desempeño")
    ax.set_xlabel("Clase")
    ax.set_ylabel("Edad (años)")
    guardar(fig, "08_biv_edad_vs_riesgo.png", figuras)

    # 9. Puntaje global por estrato (boxplot)
    fig, ax = plt.subplots(figsize=(11, 5.5))
    orden = orden_de(df, "fami_estratovivienda")
    sns.boxplot(data=df, x="fami_estratovivienda", y="puntaje_global", order=orden,
                color="#cfe2f8", fliersize=1.5, ax=ax)
    ax.axhline(UMBRAL_RIESGO, color=COLOR_RIESGO, ls="--", lw=1.5,
               label=f"Umbral de riesgo ({UMBRAL_RIESGO} puntos)")
    ax.set_title("Puntaje global según estrato de la vivienda")
    ax.set_xlabel("Estrato de la vivienda")
    ax.set_ylabel("Puntaje global (puntos)")
    ax.set_xticks(range(len(orden)))
    ax.set_xticklabels(envolver(orden, 12))
    ax.legend(loc="lower right")
    guardar(fig, "09_biv_puntaje_por_estrato.png", figuras)

    # 10. Unipamplona vs resto del país
    fig, ax = plt.subplots(figsize=(8, 4.8))
    g = df.groupby("es_unipamplona")[OBJETIVO].agg(["mean", "size"])
    etiquetas = {0: "Resto del país", 1: "Universidad de Pamplona"}
    x = [etiquetas[i] for i in g.index]
    barras = ax.bar(x, g["mean"] * 100, color=[COLOR_NEUTRO, COLOR_RIESGO][: len(g)],
                    width=0.5)
    for b, (m, n) in zip(barras, g.to_numpy()):
        ax.annotate(f"{m * 100:.1f}%\n(n={int(n):,})", (b.get_x() + b.get_width() / 2,
                    m * 100), ha="center", va="bottom", xytext=(0, 3),
                    textcoords="offset points", fontsize=10)
    ax.set_ylim(0, 100)
    ax.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    ax.set_ylabel("Estudiantes en riesgo (%)")
    ax.set_xlabel("Institución")
    ax.set_title("Tasa de riesgo: Universidad de Pamplona vs. resto del país")
    guardar(fig, "10_biv_unipamplona_vs_pais.png", figuras)


# ---------------------------------------------------------------------------
# D3. Gráficos multivariados
# ---------------------------------------------------------------------------
def graficos_multivariados(df: pd.DataFrame, chi2: pd.DataFrame,
                           figuras: list[str]) -> None:
    print("\n D3. Multivariados")

    # 11. Mapa de calor: tasa de riesgo por estrato x horas de trabajo
    filas = [c for c in orden_de(df, "fami_estratovivienda")
             if c not in ("Sin información", "Sin Estrato")]
    cols = [c for c in orden_de(df, "estu_horassemanatrabaja") if c != "Sin información"]
    sub = df[df["fami_estratovivienda"].isin(filas) & df["estu_horassemanatrabaja"].isin(cols)]
    piv = sub.pivot_table(index="fami_estratovivienda", columns="estu_horassemanatrabaja",
                          values=OBJETIVO, aggfunc="mean").reindex(index=filas, columns=cols) * 100
    cnt = sub.pivot_table(index="fami_estratovivienda", columns="estu_horassemanatrabaja",
                          values=OBJETIVO, aggfunc="size").reindex(index=filas, columns=cols)
    anot = piv.round(1).astype(str) + "%\nn=" + cnt.fillna(0).astype(int).astype(str)
    fig, ax = plt.subplots(figsize=(11, 6))
    sns.heatmap(piv, annot=anot, fmt="", cmap="Blues", vmin=0, vmax=100,
                linewidths=2, linecolor="white", annot_kws={"fontsize": 8},
                cbar_kws={"label": "Estudiantes en riesgo (%)"}, ax=ax)
    ax.grid(False)
    ax.set_title("Tasa de riesgo por estrato y horas de trabajo semanales")
    ax.set_xlabel("Horas de trabajo semanales")
    ax.set_ylabel("Estrato de la vivienda")
    ax.set_xticklabels(envolver(cols, 12), rotation=0)
    ax.set_yticklabels(ax.get_yticklabels(), rotation=0)
    guardar(fig, "11_multi_heatmap_estrato_horas.png", figuras)

    # 12. Matriz de V de Cramér entre categóricas y objetivo
    vars_v = PREDICTORAS_CATEGORICAS + [OBJETIVO]
    m = pd.DataFrame(np.eye(len(vars_v)), index=vars_v, columns=vars_v)
    for i, a in enumerate(vars_v):
        for b in vars_v[i + 1:]:
            v = cramers_v(pd.crosstab(df[a], df[b]))
            m.loc[a, b] = m.loc[b, a] = v
    etiquetas = [nombre(c) for c in vars_v]
    fig, ax = plt.subplots(figsize=(14, 12))
    mascara = np.triu(np.ones_like(m, dtype=bool), k=1)
    sns.heatmap(m, mask=mascara, annot=True, fmt=".2f", cmap="Blues", vmin=0, vmax=1,
                square=True, linewidths=1, linecolor="white", annot_kws={"fontsize": 7},
                cbar_kws={"label": "V de Cramér (0 = independencia, 1 = asociación perfecta)",
                          "shrink": 0.7}, ax=ax)
    ax.grid(False)
    ax.set_xticklabels(etiquetas, rotation=45, ha="right", fontsize=9)
    ax.set_yticklabels(etiquetas, rotation=0, fontsize=9)
    ax.set_title("Matriz de asociación (V de Cramér) entre variables categóricas y el riesgo")
    guardar(fig, "12_multi_matriz_cramer_v.png", figuras)

    # 13. Correlación de Spearman con codificación ordinal
    num = pd.DataFrame({"edad": df["edad"]})
    for col, mapa in ORDINAL.items():
        num[col] = df[col].map(mapa)
    num["puntaje_global"] = df["puntaje_global"]
    num[OBJETIVO] = df[OBJETIVO]
    corr = num.corr(method="spearman")
    fig, ax = plt.subplots(figsize=(11, 9))
    sns.heatmap(corr, mask=np.triu(np.ones_like(corr, dtype=bool), k=1), annot=True,
                fmt=".2f", cmap="RdBu_r", vmin=-1, vmax=1, center=0, square=True,
                linewidths=1, linecolor="white", annot_kws={"fontsize": 8},
                cbar_kws={"label": "Coeficiente ρ de Spearman", "shrink": 0.7}, ax=ax)
    ax.grid(False)
    lbl = [nombre(c) for c in corr.columns]
    ax.set_xticklabels(lbl, rotation=45, ha="right", fontsize=9)
    ax.set_yticklabels(lbl, rotation=0, fontsize=9)
    ax.set_title("Correlación de Spearman (variables ordinales codificadas)\n"
                 "puntaje_global se muestra sólo como referencia del EDA", fontsize=12)
    guardar(fig, "13_multi_correlacion_spearman.png", figuras)

    # 14. Ranking de asociación con el riesgo (V de Cramér de la prueba chi2)
    r = chi2.sort_values("v_cramer")
    colores = [COLOR_RIESGO if s else COLOR_NEUTRO for s in r["significativa_bonferroni"]]
    fig, ax = plt.subplots(figsize=(10, 7))
    ax.barh([nombre(c) for c in r["variable"]], r["v_cramer"], color=colores, height=0.6)
    for i, v in enumerate(r["v_cramer"]):
        ax.text(v + 0.003, i, f"{v:.3f}", va="center", fontsize=8)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=COLOR_RIESGO, label="Significativa (Bonferroni α=0.05)"),
                       Patch(color=COLOR_NEUTRO, label="No significativa")],
              loc="lower right")
    ax.set_xlabel("V de Cramér con riesgo_bajo_desempeno (adimensional)")
    ax.set_title("Fuerza de asociación de cada predictor categórico con el riesgo")
    ax.set_xlim(0, r["v_cramer"].max() * 1.2)
    guardar(fig, "14_multi_ranking_asociacion.png", figuras)

    # 15. Edad x horas de trabajo x riesgo
    fig, ax = plt.subplots(figsize=(12, 5.5))
    orden_h = orden_de(df, "estu_horassemanatrabaja")
    sns.boxplot(data=df.assign(clase=df[OBJETIVO].map(ETIQUETAS_OBJ)),
                x="estu_horassemanatrabaja", y="edad", hue="clase", order=orden_h,
                hue_order=[ETIQUETAS_OBJ[0], ETIQUETAS_OBJ[1]],
                palette={ETIQUETAS_OBJ[k]: v for k, v in PALETA_OBJ.items()},
                fliersize=1, ax=ax)
    ax.set_xticks(range(len(orden_h)))
    ax.set_xticklabels(envolver(orden_h, 12))
    ax.set_title("Edad por horas de trabajo semanales y clase de riesgo")
    ax.set_xlabel("Horas de trabajo semanales")
    ax.set_ylabel("Edad (años)")
    ax.legend(title="Clase")
    guardar(fig, "15_multi_edad_horas_riesgo.png", figuras)


# ---------------------------------------------------------------------------
# D4. Pruebas inferenciales
# ---------------------------------------------------------------------------
def pruebas_chi2(df: pd.DataFrame) -> pd.DataFrame:
    """H0: la variable es independiente de riesgo_bajo_desempeno."""
    filas = []
    m = len(PREDICTORAS_CATEGORICAS)
    for col in PREDICTORAS_CATEGORICAS:
        tabla = pd.crosstab(df[col], df[OBJETIVO])
        chi2, p, gl, esperadas = stats.chi2_contingency(tabla, correction=(tabla.shape == (2, 2)))
        t = tasa_riesgo(df, col)
        filas.append({
            "variable": col,
            "categorias": tabla.shape[0],
            "chi2": round(chi2, 3),
            "gl": int(gl),
            "p_valor": p,
            "p_bonferroni": min(p * m, 1.0),
            "v_cramer": round(cramers_v(tabla), 4),
            "pct_celdas_esperadas_<5": round((esperadas < 5).mean() * 100, 1),
            "significativa_0.05": p < ALFA,
            "significativa_bonferroni": p * m < ALFA,
            "categoria_mayor_riesgo": t["mean"].idxmax(),
            "tasa_max_pct": round(t["mean"].max(), 2),
            "categoria_menor_riesgo": t["mean"].idxmin(),
            "tasa_min_pct": round(t["mean"].min(), 2),
        })
    res = pd.DataFrame(filas).sort_values("v_cramer", ascending=False).reset_index(drop=True)
    res["interpretacion_v"] = pd.cut(res["v_cramer"], [-0.01, 0.1, 0.3, 0.5, 1],
                                     labels=["Despreciable", "Débil", "Moderada", "Fuerte"]
                                     ).astype(str)
    return res


def pruebas_edad(df: pd.DataFrame) -> pd.DataFrame:
    """Compara la edad entre clases: normalidad, varianzas, t de Welch y Mann-Whitney."""
    g0 = df.loc[df[OBJETIVO] == 0, "edad"].astype(float)
    g1 = df.loc[df[OBJETIVO] == 1, "edad"].astype(float)
    filas = []

    for etiqueta, g in [("Satisfactorio (0)", g0), ("Riesgo (1)", g1)]:
        ks = stats.kstest((g - g.mean()) / g.std(ddof=1), "norm")
        da = stats.normaltest(g)
        filas.append({"prueba": f"Normalidad K-S (Lilliefors aprox.) - {etiqueta}",
                      "estadistico": ks.statistic, "p_valor": ks.pvalue,
                      "conclusion": "No normal" if ks.pvalue < ALFA else "Normal"})
        filas.append({"prueba": f"Normalidad D'Agostino-Pearson - {etiqueta}",
                      "estadistico": da.statistic, "p_valor": da.pvalue,
                      "conclusion": "No normal" if da.pvalue < ALFA else "Normal"})

    lev = stats.levene(g0, g1, center="median")
    filas.append({"prueba": "Levene (Brown-Forsythe) igualdad de varianzas",
                  "estadistico": lev.statistic, "p_valor": lev.pvalue,
                  "conclusion": "Varianzas distintas" if lev.pvalue < ALFA else "Varianzas iguales"})

    t = stats.ttest_ind(g1, g0, equal_var=False)
    sp = np.sqrt(((len(g0) - 1) * g0.var() + (len(g1) - 1) * g1.var()) / (len(g0) + len(g1) - 2))
    d = (g1.mean() - g0.mean()) / sp
    filas.append({"prueba": "t de Student (Welch) - diferencia de medias",
                  "estadistico": t.statistic, "p_valor": t.pvalue,
                  "conclusion": (f"{'Rechaza' if t.pvalue < ALFA else 'No rechaza'} H0; "
                                 f"medias {g1.mean():.2f} vs {g0.mean():.2f} años; "
                                 f"d de Cohen = {d:.3f}")})

    u = stats.mannwhitneyu(g1, g0, alternative="two-sided")
    r_rb = 2 * u.statistic / (len(g0) * len(g1)) - 1  # correlación biserial de rangos
    filas.append({"prueba": "U de Mann-Whitney - diferencia de distribuciones",
                  "estadistico": u.statistic, "p_valor": u.pvalue,
                  "conclusion": (f"{'Rechaza' if u.pvalue < ALFA else 'No rechaza'} H0; "
                                 f"medianas {g1.median():.0f} vs {g0.median():.0f} años; "
                                 f"r biserial = {r_rb:.3f}")})
    res = pd.DataFrame(filas)
    res.attrs.update({"d_cohen": d, "r_rb": r_rb, "media1": g1.mean(), "media0": g0.mean(),
                      "med1": g1.median(), "med0": g0.median(), "p_u": u.pvalue,
                      "p_t": t.pvalue})
    return res


# ---------------------------------------------------------------------------
# D5. Hallazgos principales
# ---------------------------------------------------------------------------
def _tasa(df, col, cat):
    s = df.loc[df[col] == cat, OBJETIVO]
    return s.mean() * 100, len(s)


def hallazgos(df: pd.DataFrame, chi2: pd.DataFrame, edad: pd.DataFrame) -> list[str]:
    global_ = df[OBJETIVO].mean() * 100
    h = []

    top = chi2.head(3)
    h.append(
        "Los factores más asociados con el riesgo son "
        + ", ".join(f"{nombre(r.variable).lower()} (V={r.v_cramer:.3f})" for r in top.itertuples())
        + f". {int(chi2['significativa_bonferroni'].sum())} de {len(chi2)} predictores "
          "categóricos son significativos con χ² tras la corrección de Bonferroni "
          "(α=0.05), por lo que justifican su inclusión en el modelo.")

    e1, n1 = _tasa(df, "fami_estratovivienda", "Estrato 1")
    e5 = df.loc[df["fami_estratovivienda"].isin(["Estrato 5", "Estrato 6"]), OBJETIVO]
    h.append(
        f"Existe una brecha socioeconómica clara: el {e1:.1f}% de los estudiantes de "
        f"estrato 1 (n={n1:,}) está en riesgo frente al {e5.mean() * 100:.1f}% en "
        f"estratos 5-6 (n={len(e5):,}). La tasa general es {global_:.1f}%.")

    t_m30, n_m30 = _tasa(df, "estu_horassemanatrabaja", "Más de 30 horas")
    t_no, n_no = _tasa(df, "estu_horassemanatrabaja", "No trabaja")
    pc_no, n_pc = _tasa(df, "fami_tienecomputador", "No")
    pc_si, _ = _tasa(df, "fami_tienecomputador", "Si")
    h.append(
        f"La carga laboral y la brecha digital pesan: quienes trabajan más de 30 h/semana "
        f"(n={n_m30:,}, {n_m30 / len(df) * 100:.0f}% de la muestra) tienen {t_m30:.1f}% de "
        f"riesgo frente a {t_no:.1f}% de quienes no trabajan; sin computador el riesgo es "
        f"{pc_no:.1f}% (n={n_pc:,}) frente a {pc_si:.1f}% con computador. Ambas son "
        "variables sobre las que la universidad puede intervenir (monitorías, préstamo "
        "de equipos).")

    a = edad.attrs
    h.append(
        f"La edad difiere entre clases (Mann-Whitney p={a['p_u']:.2e}; t de Welch "
        f"p={a['p_t']:.2e}): los estudiantes en riesgo tienen en promedio "
        f"{a['media1']:.1f} años frente a {a['media0']:.1f} (medianas {a['med1']:.0f} vs "
        f"{a['med0']:.0f}). El tamaño del efecto es pequeño (d={a['d_cohen']:.2f}, "
        f"r={a['r_rb']:.2f}) y la edad no es normal (asimetría positiva), por lo que la "
        "prueba no paramétrica es la de referencia.")

    up = df.loc[df["es_unipamplona"] == 1, OBJETIVO]
    if len(up):
        tabla = pd.crosstab(df["es_unipamplona"], df[OBJETIVO])
        p_up = stats.chi2_contingency(tabla)[1]
        h.append(
            f"Universidad de Pamplona: {len(up)} estudiantes con una tasa de riesgo de "
            f"{up.mean() * 100:.1f}% frente a {df.loc[df['es_unipamplona'] == 0, OBJETIVO].mean() * 100:.1f}% "
            f"en el resto del país (χ² p={p_up:.3f}, "
            f"{'diferencia significativa' if p_up < ALFA else 'sin diferencia significativa'}"
            "). El modelo entrenado con datos nacionales puede aplicarse a este perfil "
            "para priorizar tutorías.")
    return h


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> None:
    if not RUTA_LIMPIO.exists():
        sys.exit(f"No se encontró {RUTA_LIMPIO}. Ejecute primero src/preprocesamiento.py")
    DIR_FIG.mkdir(parents=True, exist_ok=True)
    DIR_TABLAS.mkdir(parents=True, exist_ok=True)
    configurar_estilo()

    df = pd.read_csv(RUTA_LIMPIO, dtype={c: str for c in PREDICTORAS_CATEGORICAS})
    print(f"Dataset limpio: {df.shape[0]:,} filas x {df.shape[1]} columnas")

    figuras: list[str] = []
    graficos_univariados(df, figuras)
    graficos_bivariados(df, figuras)

    print("\n D4. Pruebas inferenciales")
    chi2 = pruebas_chi2(df)
    chi2.to_csv(DIR_TABLAS / "prueba_chi2.csv", index=False, encoding="utf-8")
    print("\n  Chi-cuadrado de independencia (H0: variable independiente del riesgo)")
    cols = ["variable", "chi2", "gl", "p_valor", "v_cramer", "interpretacion_v",
            "significativa_bonferroni"]
    with pd.option_context("display.float_format", "{:.4g}".format, "display.width", 140):
        print(chi2[cols].to_string(index=False))

    edad = pruebas_edad(df)
    edad.to_csv(DIR_TABLAS / "prueba_edad_riesgo.csv", index=False, encoding="utf-8")
    print("\n  Edad vs riesgo_bajo_desempeno")
    with pd.option_context("display.float_format", "{:.4g}".format, "display.width", 160,
                           "display.max_colwidth", 90):
        print(edad.to_string(index=False))

    graficos_multivariados(df, chi2, figuras)

    lista = hallazgos(df, chi2, edad)
    print("\n" + "=" * 78 + "\n 5 HALLAZGOS PRINCIPALES\n" + "=" * 78)
    for i, txt in enumerate(lista, 1):
        print(textwrap.fill(f"{i}. {txt}", width=100, subsequent_indent="   "))
        print()
    with open(RUTA_HALLAZGOS, "w", encoding="utf-8") as f:
        f.write("# Hallazgos principales del análisis estadístico (Sección D)\n\n")
        for i, txt in enumerate(lista, 1):
            f.write(f"{i}. {txt}\n\n")

    print(f" {len(figuras)} figuras guardadas en {DIR_FIG.relative_to(RAIZ)} a {DPI} DPI")
    print(f" Tablas en {DIR_TABLAS.relative_to(RAIZ)} | Hallazgos en "
          f"{RUTA_HALLAZGOS.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
