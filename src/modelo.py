# -*- coding: utf-8 -*-
"""
Unipamplona SaberPro Analytics
Sección E - Modelo de Regresión Logística para riesgo_bajo_desempeno.

Ejecutar desde la raíz del repositorio (después de src/preprocesamiento.py):
    python src/modelo.py

Entradas:
    data/processed/saber_pro_limpio.csv

Salidas:
    models/modelo_riesgo_saberpro.joblib          Pipeline entrenado
    reports/figures/16_modelo_matriz_confusion.png
    reports/figures/17_modelo_curva_roc.png
    reports/figures/18_modelo_odds_ratios.png
    reports/tablas/vif.csv
    reports/tablas/metricas_modelo.csv            Train vs Test vs línea base
    reports/tablas/validacion_cruzada.csv         5-fold estratificado
    reports/tablas/odds_ratios.csv                statsmodels Logit
"""

from __future__ import annotations

import sys
import warnings
from pathlib import Path

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import statsmodels.api as sm
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, confusion_matrix, f1_score, make_scorer, precision_score,
    recall_score, roc_auc_score, roc_curve,
)
from sklearn.model_selection import StratifiedKFold, cross_validate, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from statsmodels.stats.outliers_influence import variance_inflation_factor

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, str(Path(__file__).resolve().parent))
from preprocesamiento import (  # noqa: E402
    OBJETIVO, PREDICTORAS, PREDICTORAS_CATEGORICAS, PREDICTORAS_NUMERICAS,
    RUTA_LIMPIO, obtener_X_y,
)

RAIZ = Path(__file__).resolve().parents[1]
DIR_FIG = RAIZ / "reports" / "figures"
DIR_TABLAS = RAIZ / "reports" / "tablas"
DIR_MODELOS = RAIZ / "models"
RUTA_MODELO = DIR_MODELOS / "modelo_riesgo_saberpro.joblib"
SEMILLA = 42
DPI = 300
UMBRAL_OPERATIVO = 0.40  # elegido en la Sección F (recall >= 0,80 en prueba)
UMBRAL_ALTO = 0.65
COLOR_OK, COLOR_RIESGO, COLOR_NEUTRO = "#257de0", "#f47230", "#8c8c8c"

# Categoría de referencia de cada variable (la que se elimina con drop='first').
# Se eligen niveles interpretables: el más bajo en las ordinales, "Si" en
# tenencia de bienes (el OR de "No" mide la carencia) y "No" en financiación.
VARIABLES_HOGAR_SIN_INFO = ["fami_estratovivienda", "fami_tienecomputador",
                            "fami_tieneinternet", "fami_tienelavadora",
                            "fami_tieneautomovil"]
COL_SIN_INFO_HOGAR = "sin_informacion_hogar"
REFERENCIAS = {
    "estu_genero": "M",
    "fami_estratovivienda": "Estrato 1",
    "estu_horassemanatrabaja": "No trabaja",
    "fami_tienecomputador": "Si",
    "fami_tieneinternet": "Si",
    "fami_tienelavadora": "Si",
    "fami_tieneautomovil": "No",
    # Educación: la moda como referencia. Una referencia pequeña ("Ninguno",
    # n=90) infla artificialmente el VIF de todas las demás dummies.
    "fami_educacionpadre": "Secundaria (Bachillerato) completa",
    "fami_educacionmadre": "Secundaria (Bachillerato) completa",
    "estu_valormatriculauniversidad": "No pagó matrícula",
    "estu_pagomatriculabeca": "No",
    "estu_pagomatriculacredito": "No",
    "estu_pagomatriculapadres": "No",
    "estu_pagomatriculapropio": "No",
    "inst_origen": "OFICIAL NACIONAL",
    "inst_caracter_academico": "UNIVERSIDAD",
}


# ---------------------------------------------------------------------------
# Datos
# ---------------------------------------------------------------------------
def cargar_datos() -> tuple[pd.DataFrame, pd.Series]:
    df = pd.read_csv(RUTA_LIMPIO, dtype={c: str for c in PREDICTORAS_CATEGORICAS})
    X, y = obtener_X_y(df)
    return X, y


def particion(X: pd.DataFrame, y: pd.Series):
    """Partición estratificada 80/20 reproducible (se reutiliza en la Sección F)."""
    return train_test_split(X, y, test_size=0.20, stratify=y, random_state=SEMILLA)


def categorias_ordenadas(X: pd.DataFrame) -> list[list[str]]:
    """Categorías de cada variable con la referencia en primer lugar."""
    lista = []
    for col in PREDICTORAS_CATEGORICAS:
        valores = sorted(X[col].unique().tolist())
        ref = REFERENCIAS.get(col)
        if ref in valores:
            valores.remove(ref)
            valores = [ref] + valores
        lista.append(valores)
    return lista


def matriz_dummies(X: pd.DataFrame) -> pd.DataFrame:
    """Codificación one-hot con drop_first=True y las mismas referencias."""
    Xc = X.copy()
    for col, cats in zip(PREDICTORAS_CATEGORICAS, categorias_ordenadas(X)):
        Xc[col] = pd.Categorical(Xc[col], categories=cats)
    D = pd.get_dummies(Xc, columns=PREDICTORAS_CATEGORICAS, drop_first=True,
                       prefix_sep="=", dtype=float)
    return D.astype(float)


# ---------------------------------------------------------------------------
# E1. Multicolinealidad
# ---------------------------------------------------------------------------
def eliminar_colinealidad_perfecta(D: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """Quita columnas constantes o combinación lineal exacta de otras
    (evita matrices singulares en statsmodels)."""
    eliminadas = [c for c in D.columns if D[c].nunique() <= 1]
    D = D.drop(columns=eliminadas)
    base = np.ones((len(D), 1))
    conservadas = []
    for col in D.columns:
        candidata = np.column_stack([base, D[col].to_numpy()])
        if np.linalg.matrix_rank(candidata) > base.shape[1]:
            base = candidata
            conservadas.append(col)
        else:
            eliminadas.append(col)
    return D[conservadas], eliminadas


def fusionar_sin_informacion(D: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """Las ~195 personas que no respondieron el bloque de hogar aparecen a la vez
    en las dummies 'Sin información' de estrato, computador, internet, lavadora y
    automóvil (VIF > 10, OR con IC del tipo 0,7-58). Para statsmodels se fusionan
    en un único indicador sin_informacion_hogar = 1 si falta cualquiera de ellas,
    lo que evita la casi-singularidad y da un OR interpretable."""
    cols = [f"{v}=Sin información" for v in VARIABLES_HOGAR_SIN_INFO
            if f"{v}=Sin información" in D.columns]
    if not cols:
        return D, []
    D = D.copy()
    D[COL_SIN_INFO_HOGAR] = D[cols].max(axis=1)
    return D.drop(columns=cols), cols


def calcular_vif(D: pd.DataFrame) -> pd.DataFrame:
    Xc = sm.add_constant(D, has_constant="add").to_numpy()
    filas = []
    for i, col in enumerate(D.columns, start=1):
        with np.errstate(divide="ignore"):
            vif = variance_inflation_factor(Xc, i)
        filas.append({"variable_dummy": col, "variable": col.split("=")[0], "VIF": vif})
    vif = pd.DataFrame(filas).sort_values("VIF", ascending=False).reset_index(drop=True)
    vif["nivel"] = pd.cut(vif["VIF"], [0, 5, 10, np.inf],
                          labels=["Aceptable (<5)", "Moderado (5-10)", "Alto (>10)"]).astype(str)
    return vif


# ---------------------------------------------------------------------------
# E2. Pipeline
# ---------------------------------------------------------------------------
def construir_pipeline(X: pd.DataFrame) -> Pipeline:
    preprocesador = ColumnTransformer([
        ("num", StandardScaler(), PREDICTORAS_NUMERICAS),
        ("cat", OneHotEncoder(categories=categorias_ordenadas(X), drop="first",
                              handle_unknown="ignore"), PREDICTORAS_CATEGORICAS),
    ])
    return Pipeline([
        ("preprocesamiento", preprocesador),
        ("clasificador", LogisticRegression(max_iter=1000, class_weight="balanced",
                                            random_state=SEMILLA)),
    ])


def metricas(y_true, y_pred, y_prob) -> dict:
    return {
        "accuracy": accuracy_score(y_true, y_pred),
        "precision": precision_score(y_true, y_pred, zero_division=0),
        "recall": recall_score(y_true, y_pred, zero_division=0),
        "f1": f1_score(y_true, y_pred, zero_division=0),
        "roc_auc": roc_auc_score(y_true, y_prob),
    }


def validacion_cruzada(modelo, X, y) -> pd.DataFrame:
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEMILLA)
    scoring = {
        "accuracy": "accuracy",
        "precision": make_scorer(precision_score, zero_division=0),
        "recall": make_scorer(recall_score, zero_division=0),
        "f1": make_scorer(f1_score, zero_division=0),
        "roc_auc": "roc_auc",
    }
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = cross_validate(modelo, X, y, cv=cv, scoring=scoring)
    return pd.DataFrame({k.replace("test_", ""): v for k, v in r.items()
                         if k.startswith("test_")})


# ---------------------------------------------------------------------------
# E3. Gráficos
# ---------------------------------------------------------------------------
def _estilo():
    sns.set_theme(style="whitegrid")
    plt.rcParams.update({"savefig.dpi": DPI, "axes.titleweight": "bold",
                         "axes.titlesize": 13, "legend.frameon": False,
                         "axes.edgecolor": "#cccccc", "grid.color": "#e6e6e6"})


def grafico_matriz_confusion(cm: np.ndarray) -> None:
    pct = cm / cm.sum() * 100
    anot = np.array([[f"{cm[i, j]:,}\n({pct[i, j]:.1f}%)" for j in range(2)]
                     for i in range(2)])
    fig, ax = plt.subplots(figsize=(6.5, 5.5))
    sns.heatmap(cm, annot=anot, fmt="", cmap="Blues", cbar_kws={"label": "Estudiantes"},
                linewidths=2, linecolor="white", annot_kws={"fontsize": 12}, ax=ax)
    ax.grid(False)
    etiquetas = ["Satisfactorio (0)", "Riesgo (1)"]
    ax.set_xticklabels(etiquetas)
    ax.set_yticklabels(etiquetas, rotation=0)
    ax.set_xlabel("Clase predicha (umbral 0,50)")
    ax.set_ylabel("Clase real")
    ax.set_title("Matriz de confusión - conjunto de prueba (20%)")
    fig.savefig(DIR_FIG / "16_modelo_matriz_confusion.png", dpi=DPI, bbox_inches="tight",
                facecolor="white")
    plt.close(fig)


def grafico_roc(y_test, prob_modelo, prob_dummy, auc_m, auc_d) -> None:
    fig, ax = plt.subplots(figsize=(6.5, 6))
    fpr, tpr, _ = roc_curve(y_test, prob_modelo)
    ax.plot(fpr, tpr, color=COLOR_OK, lw=2, label=f"Regresión logística (AUC = {auc_m:.3f})")
    fpr_d, tpr_d, _ = roc_curve(y_test, prob_dummy)
    ax.plot(fpr_d, tpr_d, color=COLOR_NEUTRO, lw=2, ls="--",
            label=f"Línea base most_frequent (AUC = {auc_d:.3f})")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1.01)
    ax.set_xlabel("Tasa de falsos positivos (1 - especificidad)")
    ax.set_ylabel("Tasa de verdaderos positivos (sensibilidad / recall)")
    ax.set_title("Curva ROC - conjunto de prueba")
    ax.legend(loc="lower right")
    fig.savefig(DIR_FIG / "17_modelo_curva_roc.png", dpi=DPI, bbox_inches="tight",
                facecolor="white")
    plt.close(fig)


def grafico_odds_ratios(tabla: pd.DataFrame, n: int = 20) -> None:
    t = tabla[(tabla["termino"] != "const") & (tabla["p_valor"] < 0.05)].copy()
    t["dist"] = np.abs(np.log(t["odds_ratio"]))
    t = t.sort_values("dist", ascending=False).head(n).sort_values("odds_ratio")
    fig, ax = plt.subplots(figsize=(10, 0.42 * len(t) + 1.5))
    colores = [COLOR_RIESGO if v > 1 else COLOR_OK for v in t["odds_ratio"]]
    y = np.arange(len(t))
    ax.hlines(y, t["ic95_inf"], t["ic95_sup"], color=colores, lw=2)
    ax.scatter(t["odds_ratio"], y, color=colores, s=45, zorder=3)
    ax.axvline(1, color="#191919", lw=1, ls="--")
    ax.set_xscale("log")
    from matplotlib.ticker import FixedLocator, FuncFormatter, NullFormatter
    lo, hi = t["ic95_inf"].min() * 0.9, t["ic95_sup"].max() * 1.1
    ticks = [v for v in [0.1, 0.2, 0.3, 0.5, 0.7, 1, 1.5, 2, 3, 5, 10] if lo <= v <= hi]
    ax.xaxis.set_major_locator(FixedLocator(ticks))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",")))
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.set_yticks(y)
    ax.set_yticklabels(t["termino"].str.replace("=", ": "), fontsize=8)
    ax.set_xlabel("Odds Ratio exp(β), escala logarítmica (IC 95%)")
    ax.set_title(f"Los {len(t)} factores significativos con mayor efecto (p < 0,05)")
    from matplotlib.lines import Line2D
    ax.legend(handles=[Line2D([], [], color=COLOR_RIESGO, marker="o", label="Aumenta el riesgo (OR > 1)"),
                       Line2D([], [], color=COLOR_OK, marker="o", label="Reduce el riesgo (OR < 1)")],
              loc="lower right", fontsize=8)
    fig.savefig(DIR_FIG / "18_modelo_odds_ratios.png", dpi=DPI, bbox_inches="tight",
                facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------------------
# E4. Odds Ratios con statsmodels
# ---------------------------------------------------------------------------
def ajustar_logit(X_train: pd.DataFrame, y_train: pd.Series):
    D = matriz_dummies(X_train)
    D["edad"] = (D["edad"] - D["edad"].mean()) / D["edad"].std(ddof=0)
    D, fusionadas = fusionar_sin_informacion(D)
    D, eliminadas = eliminar_colinealidad_perfecta(D)
    Xc = sm.add_constant(D, has_constant="add")
    res = sm.Logit(y_train.to_numpy(), Xc).fit(disp=False, maxiter=200, method="newton")
    ic = res.conf_int()
    tabla = pd.DataFrame({
        "termino": res.params.index,
        "beta": res.params.values,
        "error_estandar": res.bse.values,
        "z": res.tvalues.values,
        "p_valor": res.pvalues.values,
        "odds_ratio": np.exp(res.params.values),
        "ic95_inf": np.exp(ic[0].values),
        "ic95_sup": np.exp(ic[1].values),
    })
    tabla["significativo"] = np.where(tabla["p_valor"] < 0.05, "Sí", "No")
    return res, tabla, fusionadas + eliminadas


# ---------------------------------------------------------------------------
# Predicción individual (Sección G - app)
# ---------------------------------------------------------------------------
def predecir(perfil: dict, modelo: Pipeline | None = None,
             umbral: float = UMBRAL_OPERATIVO) -> dict:
    """Probabilidad de riesgo para un estudiante.

    perfil: diccionario con las 17 predictoras (edad + 16 categóricas).
    Devuelve la probabilidad, la clase (1 si p >= umbral) y el nivel de alerta:
    Bajo (p < umbral), Medio (umbral <= p < 0,65) o Alto (p >= 0,65).
    """
    modelo = modelo or joblib.load(RUTA_MODELO)
    faltan = [c for c in PREDICTORAS if c not in perfil]
    if faltan:
        raise ValueError(f"Faltan variables en el perfil: {faltan}")
    fila = pd.DataFrame([{c: perfil[c] for c in PREDICTORAS}])
    p = float(modelo.predict_proba(fila)[0, 1])
    return {"probabilidad_riesgo": p, "riesgo": int(p >= umbral),
            "nivel": "Alto" if p >= max(UMBRAL_ALTO, umbral) else "Medio" if p >= umbral else "Bajo"}


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def linea(titulo: str) -> None:
    print("\n" + "=" * 78 + f"\n {titulo}\n" + "=" * 78)


def main() -> None:
    if not RUTA_LIMPIO.exists():
        sys.exit(f"No se encontró {RUTA_LIMPIO}. Ejecute primero src/preprocesamiento.py")
    for d in (DIR_FIG, DIR_TABLAS, DIR_MODELOS):
        d.mkdir(parents=True, exist_ok=True)
    _estilo()

    X, y = cargar_datos()
    linea("DATOS DEL MODELO (sin fuga de información)")
    print(f" X = {X.shape} | predictoras: {len(PREDICTORAS)} "
          f"(1 numérica + {len(PREDICTORAS_CATEGORICAS)} categóricas)")
    dist = y.value_counts(normalize=True).sort_index() * 100
    print(f" Balance de clases: Satisfactorio (0) = {dist[0]:.1f}% | Riesgo (1) = {dist[1]:.1f}%")
    print(" -> Clases casi balanceadas (ratio "
          f"{dist.max() / dist.min():.2f}:1). Se usa class_weight='balanced' para que el "
          "modelo no favorezca a la clase mayoritaria; no hace falta sobremuestreo (SMOTE).")

    # --- VIF ---------------------------------------------------------------
    linea("E1. MULTICOLINEALIDAD (VIF)")
    D = matriz_dummies(X)
    D, eliminadas = eliminar_colinealidad_perfecta(D)
    print(f" Columnas con colinealidad perfecta eliminadas: {eliminadas or 'ninguna'}")
    vif = calcular_vif(D)
    vif.to_csv(DIR_TABLAS / "vif.csv", index=False, encoding="utf-8")
    por_var = vif.groupby("variable")["VIF"].max().sort_values(ascending=False)
    print(" VIF máximo por variable original:")
    print(por_var.round(2).to_string())
    altos = vif[vif["VIF"] > 10]
    print(f"\n Dummies con VIF > 10: {len(altos)} | VIF 5-10: "
          f"{int(((vif['VIF'] > 5) & (vif['VIF'] <= 10)).sum())}")
    if len(altos):
        print(altos[["variable_dummy", "VIF"]].round(2).to_string(index=False))
    D2, fusionadas = fusionar_sin_informacion(D)
    vif2 = calcular_vif(D2)
    vif2.to_csv(DIR_TABLAS / "vif_tras_fusion.csv", index=False, encoding="utf-8")
    print(f"\n Tratamiento: se fusionan {len(fusionadas)} dummies 'Sin información' del "
          f"bloque de hogar en '{COL_SIN_INFO_HOGAR}'.")
    print(f" VIF máximo tras la fusión: {vif2['VIF'].max():.2f} "
          f"({vif2.iloc[0]['variable_dummy']}) | dummies con VIF > 10: "
          f"{int((vif2['VIF'] > 10).sum())}")
    print(" Interpretación: la colinealidad venía de las ~195 personas que dejaron en"
          " blanco todo el bloque de hogar. No hay colinealidad perfecta: el pipeline de"
          " scikit-learn conserva las 17 variables (la regularización L2 de"
          " LogisticRegression estabiliza los coeficientes) y el Logit de statsmodels usa"
          " el indicador fusionado para que los Odds Ratios sean estables.")

    # --- Partición y entrenamiento ----------------------------------------
    X_train, X_test, y_train, y_test = particion(X, y)
    linea("E2. PARTICIÓN ESTRATIFICADA 80/20 Y ENTRENAMIENTO")
    print(f" Entrenamiento: {X_train.shape[0]:,} filas (riesgo {y_train.mean() * 100:.1f}%)")
    print(f" Prueba:        {X_test.shape[0]:,} filas (riesgo {y_test.mean() * 100:.1f}%)")
    modelo = construir_pipeline(X)
    modelo.fit(X_train, y_train)
    dummy = DummyClassifier(strategy="most_frequent").fit(X_train, y_train)

    p_train = modelo.predict_proba(X_train)[:, 1]
    p_test = modelo.predict_proba(X_test)[:, 1]
    p_dummy = dummy.predict_proba(X_test)[:, 1]
    res = pd.DataFrame({
        "Modelo - Train": metricas(y_train, (p_train >= 0.5).astype(int), p_train),
        "Modelo - Test": metricas(y_test, (p_test >= 0.5).astype(int), p_test),
        "Línea base - Test": metricas(y_test, dummy.predict(X_test), p_dummy),
    }).T
    res["brecha_train_test"] = np.nan
    res.loc["Modelo - Test", "brecha_train_test"] = (
        res.loc["Modelo - Train", "roc_auc"] - res.loc["Modelo - Test", "roc_auc"])
    res.to_csv(DIR_TABLAS / "metricas_modelo.csv", encoding="utf-8")

    linea("E3. EVALUACIÓN EN PRUEBA Y COMPARACIÓN CON LÍNEA BASE")
    print(res.drop(columns="brecha_train_test").round(4).to_string())
    cm = confusion_matrix(y_test, (p_test >= 0.5).astype(int))
    tn, fp, fn, tp = cm.ravel()
    print(f"\n Matriz de confusión (umbral 0,50): VN={tn}  FP={fp}  FN={fn}  VP={tp}")
    print(f" Especificidad = {tn / (tn + fp):.4f} | Sensibilidad (recall) = {tp / (tp + fn):.4f}")
    mt, mb = res.loc["Modelo - Test"], res.loc["Línea base - Test"]
    print(f"\n Mejora sobre la línea base: accuracy {mt['accuracy'] - mb['accuracy']:+.4f}, "
          f"F1 {mt['f1'] - mb['f1']:+.4f}, AUC {mt['roc_auc'] - mb['roc_auc']:+.4f}")
    print(" La línea base predice siempre 'Satisfactorio' (clase mayoritaria): su "
          "accuracy es la proporción de esa clase y su recall de riesgo es 0.")
    grafico_matriz_confusion(cm)
    grafico_roc(y_test, p_test, p_dummy, mt["roc_auc"], mb["roc_auc"])

    # --- Validación cruzada ------------------------------------------------
    linea("E4. VALIDACIÓN CRUZADA ESTRATIFICADA (k = 5) SOBRE EL CONJUNTO COMPLETO")
    cv_m = validacion_cruzada(construir_pipeline(X), X, y)
    cv_d = validacion_cruzada(DummyClassifier(strategy="most_frequent"), X, y)
    resumen_cv = pd.DataFrame({
        "modelo_media": cv_m.mean(), "modelo_desv": cv_m.std(ddof=1),
        "base_media": cv_d.mean(), "base_desv": cv_d.std(ddof=1),
    })
    cv_m.assign(pliegue=range(1, 6), modelo="Regresión logística").to_csv(
        DIR_TABLAS / "validacion_cruzada.csv", index=False, encoding="utf-8")
    print(resumen_cv.round(4).to_string())
    print(f" AUC por pliegue: {', '.join(f'{v:.3f}' for v in cv_m['roc_auc'])}")

    # --- Sobreajuste ---------------------------------------------------------
    linea("E5. ANÁLISIS DE SOBREAJUSTE (Train vs Test)")
    for m in ["accuracy", "f1", "roc_auc"]:
        tr, te = res.loc["Modelo - Train", m], res.loc["Modelo - Test", m]
        print(f" {m:<9} train={tr:.4f}  test={te:.4f}  brecha={tr - te:+.4f}")
    brecha = res.loc["Modelo - Train", "roc_auc"] - res.loc["Modelo - Test", "roc_auc"]
    print(" Diagnóstico: " + (
        "sin sobreajuste relevante (brecha de AUC < 0,03); la desviación entre pliegues "
        f"de la validación cruzada es baja ({cv_m['roc_auc'].std(ddof=1):.3f})."
        if abs(brecha) < 0.03 else
        "hay indicios de sobreajuste; considere más regularización (C menor)."))

    # --- statsmodels Logit -------------------------------------------------
    linea("E6. ODDS RATIOS - statsmodels Logit (entrenamiento, edad estandarizada)")
    res_logit, tabla_or, elim = ajustar_logit(X_train, y_train)
    print(f" Dummies fusionadas o eliminadas por colinealidad: {elim or 'ninguna'}")
    print(f" Pseudo R² de McFadden = {res_logit.prsquared:.4f} | LLR p-valor = "
          f"{res_logit.llr_pvalue:.3e} | AIC = {res_logit.aic:.1f} | n = {int(res_logit.nobs)}")
    tabla_or.to_csv(DIR_TABLAS / "odds_ratios.csv", index=False, encoding="utf-8")
    with pd.option_context("display.width", 160, "display.max_rows", 200):
        print(tabla_or[["termino", "beta", "odds_ratio", "ic95_inf", "ic95_sup", "p_valor",
                        "significativo"]].round(4).to_string(index=False))
    grafico_odds_ratios(tabla_or)
    sig = tabla_or[(tabla_or["termino"] != "const") & (tabla_or["p_valor"] < 0.05)]
    top_up = sig.sort_values("odds_ratio", ascending=False).head(3)
    top_dn = sig.sort_values("odds_ratio").head(3)
    print("\n Mayores factores de riesgo (OR > 1):")
    for r in top_up.itertuples():
        print(f"   {r.termino}: OR={r.odds_ratio:.2f} (IC95% {r.ic95_inf:.2f}-{r.ic95_sup:.2f})"
              f" -> las odds de riesgo se multiplican por {r.odds_ratio:.2f}")
    print(" Mayores factores protectores (OR < 1):")
    for r in top_dn.itertuples():
        print(f"   {r.termino}: OR={r.odds_ratio:.2f} (IC95% {r.ic95_inf:.2f}-{r.ic95_sup:.2f})"
              f" -> las odds de riesgo bajan {(1 - r.odds_ratio) * 100:.0f}%")
    print(" Nota: cada OR compara la categoría contra su referencia (Estrato 1, No trabaja,"
          " tiene computador = Si, educación = Secundaria completa...), manteniendo el resto"
          " constante. Edad: OR por cada desviación estándar (~5 años).")

    # --- Limitaciones ------------------------------------------------------
    linea("E7. LIMITACIONES DEL MODELO")
    for t in [
        f"Capacidad discriminativa moderada (AUC test = {mt['roc_auc']:.3f}): las variables "
        "socioeconómicas explican sólo una parte del desempeño; faltan predictores "
        "académicos previos (Saber 11, promedio de carrera) que no están en el dataset.",
        "Relaciones asociativas, no causales: un OR alto no prueba que cambiar la variable "
        "cambie el resultado (sesgo de variables omitidas).",
        "El umbral de 150 puntos dicotomiza un puntaje continuo; estudiantes en 149 y 151 "
        "quedan en clases distintas.",
        "Supuesto de linealidad en el logit para la edad (asimétrica, con atípicos "
        "conservados) y efectos aditivos sin interacciones (p. ej. estrato x trabajo).",
        "Datos autorreportados con no respuesta (categorías 'Sin información') y muestra "
        "nacional: sólo 65 registros son de la Universidad de Pamplona.",
        "Validez temporal: entrenado con 2021-2022; debe recalibrarse con cada periodo nuevo.",
    ]:
        print(f" - {t}")

    joblib.dump(modelo, RUTA_MODELO)
    linea("RESULTADO")
    print(f" Pipeline guardado en {RUTA_MODELO.relative_to(RAIZ)}")
    print(" Figuras: 16_modelo_matriz_confusion.png, 17_modelo_curva_roc.png, "
          "18_modelo_odds_ratios.png (300 DPI)")
    print(" Tablas:  reports/tablas/{vif, metricas_modelo, validacion_cruzada, odds_ratios}.csv")


if __name__ == "__main__":
    main()
