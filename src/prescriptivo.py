# -*- coding: utf-8 -*-
"""
Unipamplona SaberPro Analytics
Sección F - Análisis prescriptivo: escenarios "¿Qué pasaría si...?",
sensibilidad del umbral, matriz impacto-esfuerzo, KPIs, ética y criterios de éxito.

Ejecutar desde la raíz del repositorio (después de src/modelo.py):
    python src/prescriptivo.py

Entradas:
    models/modelo_riesgo_saberpro.joblib
    data/processed/saber_pro_limpio.csv
    reports/tablas/metricas_modelo.csv, reports/tablas/validacion_cruzada.csv

Salidas:
    reports/tablas/escenarios_contrafactuales.csv
    reports/tablas/sensibilidad_umbral.csv
    reports/tablas/matriz_impacto_esfuerzo.csv
    reports/tablas/kpis_intervencion.csv
    reports/figures/19_prescriptivo_escenarios.png
    reports/figures/20_prescriptivo_sensibilidad_umbral.png
"""

from __future__ import annotations

import sys
import textwrap
from pathlib import Path

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.metrics import f1_score, precision_score, recall_score

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, str(Path(__file__).resolve().parent))
from modelo import RUTA_MODELO, particion  # noqa: E402
from preprocesamiento import (  # noqa: E402
    COLUMNAS_FUGA, OBJETIVO, PREDICTORAS, PREDICTORAS_CATEGORICAS, RUTA_LIMPIO,
    obtener_X_y,
)

RAIZ = Path(__file__).resolve().parents[1]
DIR_FIG = RAIZ / "reports" / "figures"
DIR_TABLAS = RAIZ / "reports" / "tablas"
DPI = 300
COLOR_OK, COLOR_RIESGO, COLOR_NEUTRO, COLOR_3 = "#257de0", "#f47230", "#8c8c8c", "#00b894"
UMBRALES = np.round(np.arange(0.30, 0.7001, 0.05), 2)
# Meta operativa más exigente que el criterio de éxito (0,70) para elegir el umbral:
# prioridad institucional de no dejar sin apoyo a estudiantes en riesgo.
RECALL_MINIMO = 0.80

# Criterios de éxito definidos en la Sección A
CRITERIOS_EXITO = {
    "auc_minimo": 0.72,
    "recall_minimo": 0.70,
    "brecha_max_train_test_auc": 0.05,
    "escenarios_minimos": 3,
}


def linea(titulo: str) -> None:
    print("\n" + "=" * 78 + f"\n {titulo}\n" + "=" * 78)


def imprimir_parrafo(texto: str, sangria: str = " ") -> None:
    print(textwrap.fill(texto, width=100, initial_indent=sangria,
                        subsequent_indent=sangria + "  "))


# ---------------------------------------------------------------------------
# F1. Escenarios contrafactuales
# ---------------------------------------------------------------------------
TRABAJO_ALTO = ["Más de 30 horas"]
SIN_EQUIPO = ["No", "Sin información"]


def escenario_monitoria(X: pd.DataFrame, destino: str) -> tuple[pd.DataFrame, pd.Series]:
    mask = X["estu_horassemanatrabaja"].isin(TRABAJO_ALTO)
    Xc = X.copy()
    Xc.loc[mask, "estu_horassemanatrabaja"] = destino
    return Xc, mask


def escenario_equipos(X: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    mask = X["fami_tienecomputador"].isin(SIN_EQUIPO) | X["fami_tieneinternet"].isin(SIN_EQUIPO)
    Xc = X.copy()
    Xc.loc[mask, "fami_tienecomputador"] = "Si"
    Xc.loc[mask, "fami_tieneinternet"] = "Si"
    return Xc, mask


def escenario_combinado(X: pd.DataFrame, destino: str) -> tuple[pd.DataFrame, pd.Series]:
    X1, m1 = escenario_monitoria(X, destino)
    X2, m2 = escenario_equipos(X1)
    return X2, m1 | m2


def evaluar_escenarios(modelo, X: pd.DataFrame, poblacion: str,
                       umbral: float) -> pd.DataFrame:
    base = modelo.predict_proba(X)[:, 1]
    escenarios = {
        "E1a. Monitoría: >30 h -> <10 h de trabajo":
            escenario_monitoria(X, "Menos de 10 horas"),
        "E1b. Monitoría de dedicación completa: >30 h -> No trabaja":
            escenario_monitoria(X, "No trabaja"),
        "E2. Préstamo de equipo + conectividad":
            escenario_equipos(X),
        "E3. Combinado (E1a + E2)":
            escenario_combinado(X, "Menos de 10 horas"),
        "E3b. Combinado (E1b + E2)":
            escenario_combinado(X, "No trabaja"),
    }
    filas = []
    for nombre, (Xc, mask) in escenarios.items():
        nueva = modelo.predict_proba(Xc)[:, 1]
        m = mask.to_numpy()
        filas.append({
            "poblacion": poblacion,
            "escenario": nombre,
            "estudiantes_intervenidos": int(m.sum()),
            "pct_poblacion_intervenida": m.mean() * 100,
            "prob_media_antes_intervenidos": base[m].mean() * 100 if m.any() else np.nan,
            "prob_media_despues_intervenidos": nueva[m].mean() * 100 if m.any() else np.nan,
            "cambio_pp_intervenidos": (nueva[m] - base[m]).mean() * 100 if m.any() else np.nan,
            "cambio_relativo_pct_intervenidos":
                ((nueva[m].mean() / base[m].mean()) - 1) * 100 if m.any() else np.nan,
            "prob_media_antes_poblacion": base.mean() * 100,
            "prob_media_despues_poblacion": nueva.mean() * 100,
            "cambio_pp_poblacion": (nueva - base).mean() * 100,
            f"alertas_antes_u{umbral:.2f}": int((base >= umbral).sum()),
            f"alertas_despues_u{umbral:.2f}": int((nueva >= umbral).sum()),
        })
    return pd.DataFrame(filas)


def perfil_representativo(df: pd.DataFrame) -> pd.DataFrame:
    """Estudiante típico de Unipamplona con trabajo > 30 h y sin computador:
    moda de cada variable en la sede y mediana de edad."""
    up = df[df["es_unipamplona"] == 1] if (df["es_unipamplona"] == 1).any() else df
    perfil = {c: up[c].mode().iloc[0] for c in PREDICTORAS_CATEGORICAS}
    perfil["edad"] = int(up["edad"].median())
    perfil["estu_horassemanatrabaja"] = "Más de 30 horas"
    perfil["fami_tienecomputador"] = "No"
    perfil["fami_tieneinternet"] = "No"
    return pd.DataFrame([perfil])[PREDICTORAS]


def grafico_escenarios(tabla: pd.DataFrame) -> None:
    t = tabla[tabla["poblacion"].str.startswith("Unipamplona")]
    if t.empty:
        t = tabla[tabla["poblacion"].str.startswith("Nacional")]
    t = t.iloc[::-1]
    fig, ax = plt.subplots(figsize=(11, 5))
    y = np.arange(len(t))
    ax.hlines(y, t["prob_media_antes_intervenidos"], t["prob_media_despues_intervenidos"],
              color=COLOR_NEUTRO, lw=2)
    ax.scatter(t["prob_media_antes_intervenidos"], y, color=COLOR_RIESGO, s=70, zorder=3,
               label="Antes de intervenir")
    ax.scatter(t["prob_media_despues_intervenidos"], y, color=COLOR_OK, s=70, zorder=3,
               label="Después de intervenir")
    for i, r in enumerate(t.itertuples()):
        x = max(r.prob_media_antes_intervenidos, r.prob_media_despues_intervenidos)
        ax.text(x + 0.6, i, f"{r.cambio_pp_intervenidos:+.1f} pp (n={r.estudiantes_intervenidos})",
                va="center", fontsize=9)
    ax.set_yticks(y)
    ax.set_yticklabels(t["escenario"], fontsize=9)
    ax.set_xlabel("Probabilidad media de riesgo de los estudiantes intervenidos (%)")
    ax.set_title(f"Escenarios contrafactuales - {t['poblacion'].iloc[0]}")
    lo = min(t["prob_media_antes_intervenidos"].min(), t["prob_media_despues_intervenidos"].min())
    hi = max(t["prob_media_antes_intervenidos"].max(), t["prob_media_despues_intervenidos"].max())
    ax.set_xlim(max(0, lo - 5), min(100, hi + 12))
    ax.legend(loc="lower right")
    fig.savefig(DIR_FIG / "19_prescriptivo_escenarios.png", dpi=DPI, bbox_inches="tight",
                facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------------------
# F2. Sensibilidad del umbral
# ---------------------------------------------------------------------------
def sensibilidad_umbral(y_true: pd.Series, prob: np.ndarray) -> pd.DataFrame:
    filas = []
    for u in UMBRALES:
        pred = (prob >= u).astype(int)
        filas.append({
            "umbral": u,
            "precision": precision_score(y_true, pred, zero_division=0),
            "recall": recall_score(y_true, pred, zero_division=0),
            "f1": f1_score(y_true, pred, zero_division=0),
            "alertas_pct": pred.mean() * 100,
            "falsos_negativos": int(((pred == 0) & (y_true == 1)).sum()),
            "falsos_positivos": int(((pred == 1) & (y_true == 0)).sum()),
        })
    return pd.DataFrame(filas)


def elegir_umbral(sens: pd.DataFrame) -> float:
    """Umbral más alto que todavía cumple el recall mínimo institucional:
    garantiza la cobertura de estudiantes en riesgo con el menor número de
    falsas alarmas (mayor precision) posible."""
    ok = sens[sens["recall"] >= RECALL_MINIMO]
    fila = ok.loc[ok["umbral"].idxmax()] if len(ok) else sens.loc[sens["f1"].idxmax()]
    return float(fila["umbral"])


def grafico_umbral(sens: pd.DataFrame, umbral: float) -> None:
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.plot(sens["umbral"], sens["precision"], color=COLOR_OK, lw=2, marker="o", label="Precision")
    ax.plot(sens["umbral"], sens["recall"], color=COLOR_RIESGO, lw=2, marker="o", label="Recall")
    ax.plot(sens["umbral"], sens["f1"], color=COLOR_3, lw=2, marker="o", label="F1-Score")
    ax.axvline(umbral, color="#191919", ls="--", lw=1.2,
               label=f"Umbral operativo = {umbral:.2f}")
    ax.axhline(RECALL_MINIMO, color=COLOR_NEUTRO, ls=":", lw=1.2,
               label=f"Recall mínimo = {RECALL_MINIMO:.2f}")
    ax.set_xlabel("Umbral de decisión (probabilidad de riesgo)")
    ax.set_ylabel("Valor de la métrica (0-1)")
    ax.set_ylim(0, 1.02)
    ax.set_title("Sensibilidad del umbral de decisión - conjunto de prueba")
    ax.legend(loc="lower left", fontsize=9)
    fig.savefig(DIR_FIG / "20_prescriptivo_sensibilidad_umbral.png", dpi=DPI,
                bbox_inches="tight", facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> None:
    if not RUTA_MODELO.exists():
        sys.exit(f"No se encontró {RUTA_MODELO}. Ejecute primero src/modelo.py")
    DIR_FIG.mkdir(parents=True, exist_ok=True)
    DIR_TABLAS.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")
    plt.rcParams.update({"axes.titleweight": "bold", "axes.titlesize": 13,
                         "legend.frameon": False, "axes.edgecolor": "#cccccc"})

    modelo = joblib.load(RUTA_MODELO)
    df = pd.read_csv(RUTA_LIMPIO, dtype={c: str for c in PREDICTORAS_CATEGORICAS})
    X, y = obtener_X_y(df)
    es_up = df["es_unipamplona"] == 1
    print(f"Modelo: {RUTA_MODELO.relative_to(RAIZ)} | datos: {len(df):,} estudiantes "
          f"({int(es_up.sum())} de la Universidad de Pamplona)")

    # --- F2 primero: el umbral operativo se usa en los escenarios -----------
    _, X_test, _, y_test = particion(X, y)
    p_test = modelo.predict_proba(X_test)[:, 1]
    sens = sensibilidad_umbral(y_test, p_test)
    umbral = elegir_umbral(sens)
    sens.to_csv(DIR_TABLAS / "sensibilidad_umbral.csv", index=False, encoding="utf-8")
    grafico_umbral(sens, umbral)

    # --- F1. Escenarios ------------------------------------------------------
    linea("F1. ESCENARIOS CONTRAFACTUALES (¿Qué pasaría si...?)")
    imprimir_parrafo("Se modifican sólo las variables controlables por la universidad, "
                     "manteniendo constantes las demás características de cada estudiante, "
                     "y se recalcula la probabilidad con el pipeline entrenado.")
    tablas = [evaluar_escenarios(modelo, X, "Nacional (Ing. Sistemas)", umbral)]
    if es_up.any():
        tablas.insert(0, evaluar_escenarios(modelo, X[es_up.to_numpy()],
                                            "Unipamplona (Villa del Rosario)", umbral))
    esc = pd.concat(tablas, ignore_index=True)
    esc.to_csv(DIR_TABLAS / "escenarios_contrafactuales.csv", index=False, encoding="utf-8")
    cols = ["escenario", "estudiantes_intervenidos", "prob_media_antes_intervenidos",
            "prob_media_despues_intervenidos", "cambio_pp_intervenidos",
            "cambio_relativo_pct_intervenidos", "cambio_pp_poblacion",
            f"alertas_antes_u{umbral:.2f}", f"alertas_despues_u{umbral:.2f}"]
    for pob, g in esc.groupby("poblacion", sort=False):
        print(f"\n >> Población: {pob}  (probabilidad = %, cambio en puntos porcentuales)")
        with pd.option_context("display.width", 200, "display.max_colwidth", 60):
            print(g[cols].round(2).to_string(index=False))
    grafico_escenarios(esc)

    perfil = perfil_representativo(df)
    p0 = modelo.predict_proba(perfil)[0, 1]
    filas_perfil = [("Perfil base (trabaja >30 h, sin computador ni internet)", p0)]
    for nombre, f in [
        ("E1a. Monitoría -> <10 h", lambda d: escenario_monitoria(d, "Menos de 10 horas")[0]),
        ("E1b. Monitoría -> No trabaja", lambda d: escenario_monitoria(d, "No trabaja")[0]),
        ("E2. Equipo + conectividad", lambda d: escenario_equipos(d)[0]),
        ("E3. Combinado (E1a + E2)", lambda d: escenario_combinado(d, "Menos de 10 horas")[0]),
        ("E3b. Combinado (E1b + E2)", lambda d: escenario_combinado(d, "No trabaja")[0]),
    ]:
        filas_perfil.append((nombre, modelo.predict_proba(f(perfil))[0, 1]))
    print("\n >> Estudiante representativo de Unipamplona (moda de la sede, "
          f"edad {int(perfil['edad'].iloc[0])}, {perfil['fami_estratovivienda'].iloc[0]}):")
    for nombre, p in filas_perfil:
        delta = "" if nombre.startswith("Perfil") else f"  ({(p - p0) * 100:+.1f} pp)"
        print(f"   {nombre:<58} {p * 100:5.1f}%{delta}")

    ref = esc[esc["poblacion"] == esc["poblacion"].iloc[0]].set_index("escenario")
    e1a = ref.loc["E1a. Monitoría: >30 h -> <10 h de trabajo", "cambio_pp_intervenidos"]
    e1b = ref.loc["E1b. Monitoría de dedicación completa: >30 h -> No trabaja",
                  "cambio_pp_intervenidos"]
    e2 = ref.loc["E2. Préstamo de equipo + conectividad", "cambio_pp_intervenidos"]
    ors = {}
    ruta_or = DIR_TABLAS / "odds_ratios.csv"
    if ruta_or.exists():
        t_or = pd.read_csv(ruta_or).set_index("termino")["odds_ratio"]
        for cat in ["Menos de 10 horas", "Más de 30 horas"]:
            ors[cat] = t_or.get(f"estu_horassemanatrabaja={cat}", np.nan)
    texto_or = (f" (OR {ors['Menos de 10 horas']:.2f} vs {ors['Más de 30 horas']:.2f} frente a "
                "'No trabaja')" if ors else "")
    print()
    imprimir_parrafo(
        f"Lectura: pasar de >30 h a <10 h de trabajo cambia la probabilidad en {e1a:+.1f} pp. "
        "El modelo, que ya controla edad, estrato y financiación, asigna a 'Menos de 10 horas' "
        f"un riesgo igual o mayor que a 'Más de 30 horas'{texto_or}: el beneficio aparece sólo "
        f"si el apoyo libera por completo al estudiante del empleo ({e1b:+.1f} pp). El préstamo "
        f"de equipo y conectividad cambia la probabilidad en {e2:+.1f} pp en quienes carecen de "
        "ellos y es la intervención individual más efectiva.")

    # --- F2. Umbral ----------------------------------------------------------
    linea("F2. SENSIBILIDAD DEL UMBRAL DE DECISIÓN (conjunto de prueba)")
    with pd.option_context("display.width", 160):
        print(sens.round(4).to_string(index=False))
    fila_u = sens.set_index("umbral").loc[umbral]
    fila_05 = sens.set_index("umbral").loc[0.5]
    print()
    imprimir_parrafo(
        f"Umbral operativo recomendado = {umbral:.2f} (el más alto con recall >= "
        f"{RECALL_MINIMO:.2f}, es decir, el que menos falsas alarmas genera sin perder "
        f"cobertura; F1 = {fila_u['f1']:.3f}, {fila_u['alertas_pct']:.0f}% de alertas). "
        f"Frente a 0,50, el recall sube de {fila_05['recall']:.3f} a {fila_u['recall']:.3f} y "
        f"los falsos negativos bajan de {int(fila_05['falsos_negativos'])} a "
        f"{int(fila_u['falsos_negativos'])}, a cambio de que la precision pase de "
        f"{fila_05['precision']:.3f} a {fila_u['precision']:.3f}. En una alerta temprana "
        "es preferible ofrecer tutoría a algunos estudiantes sin riesgo real que dejar sin "
        "apoyo a quienes sí lo necesitan.")

    # --- F3. Matriz impacto-esfuerzo ----------------------------------------
    linea("F3. MATRIZ IMPACTO-ESFUERZO")
    e3 = ref.loc["E3. Combinado (E1a + E2)", "cambio_pp_intervenidos"]
    e3b = ref.loc["E3b. Combinado (E1b + E2)", "cambio_pp_intervenidos"]
    rec_u = fila_u["recall"]
    matriz = pd.DataFrame([
        {"intervencion": "Ajustar umbral de alerta temprana", "variable": "umbral",
         "impacto_estimado": f"recall {fila_05['recall']:.2f} -> {rec_u:.2f}",
         "impacto": "Alto", "esfuerzo": "Bajo", "cuadrante": "Victoria rápida",
         "prioridad": 1},
        {"intervencion": "Préstamo de portátiles + plan de datos", "variable":
         "fami_tienecomputador, fami_tieneinternet",
         "impacto_estimado": f"{e2:+.1f} pp en intervenidos", "impacto": "Medio",
         "esfuerzo": "Medio", "cuadrante": "Victoria rápida", "prioridad": 2},
        {"intervencion": "Tutorías focalizadas a estudiantes con alerta", "variable":
         "probabilidad del modelo", "impacto_estimado": "Atiende a la población en riesgo",
         "impacto": "Alto", "esfuerzo": "Medio", "cuadrante": "Proyecto estratégico",
         "prioridad": 3},
        {"intervencion": "Monitoría de dedicación completa (sustituye el empleo)",
         "variable": "estu_horassemanatrabaja", "impacto_estimado": f"{e1b:+.1f} pp en intervenidos",
         "impacto": "Alto" if e1b <= -5 else "Medio", "esfuerzo": "Alto",
         "cuadrante": "Proyecto estratégico", "prioridad": 4},
        {"intervencion": "Paquete combinado (monitoría completa + equipo)",
         "variable": "trabajo + tecnología", "impacto_estimado": f"{e3b:+.1f} pp en intervenidos",
         "impacto": "Alto", "esfuerzo": "Alto", "cuadrante": "Proyecto estratégico",
         "prioridad": 5},
        {"intervencion": "Monitoría parcial (>30 h -> <10 h)", "variable":
         "estu_horassemanatrabaja", "impacto_estimado": f"{e1a:+.1f} pp (E3: {e3:+.1f} pp)",
         "impacto": "Bajo", "esfuerzo": "Alto", "cuadrante": "Evitar / replantear",
         "prioridad": 6},
    ])
    matriz.to_csv(DIR_TABLAS / "matriz_impacto_esfuerzo.csv", index=False, encoding="utf-8")
    with pd.option_context("display.width", 200, "display.max_colwidth", 55):
        print(matriz[["prioridad", "intervencion", "impacto_estimado", "impacto", "esfuerzo",
                      "cuadrante"]].to_string(index=False))

    # --- F4. KPIs ------------------------------------------------------------
    linea("F4. KPIs CON METAS MEDIBLES A 1 AÑO")
    tasa_up = df.loc[es_up, OBJETIVO].mean() * 100 if es_up.any() else df[OBJETIVO].mean() * 100
    sin_equipo_up = int(escenario_equipos(X[es_up.to_numpy()])[1].sum()) if es_up.any() else 0
    kpis = pd.DataFrame([
        {"kpi": "Tasa de estudiantes con puntaje global < 150 (Unipamplona)",
         "linea_base": f"{tasa_up:.1f}%", "meta_1_anio": f"<= {tasa_up - 5:.1f}% (-5 pp)",
         "fuente": "Resultados ICFES del siguiente periodo"},
        {"kpi": "Recall de la alerta temprana en el periodo siguiente",
         "linea_base": f"{fila_05['recall']:.2f} (umbral 0,50)", "meta_1_anio": f">= {RECALL_MINIMO:.2f}",
         "fuente": "Predicción vs resultado real"},
        {"kpi": "Cobertura de tutoría en estudiantes con alerta",
         "linea_base": "Sin programa focalizado", "meta_1_anio": ">= 80% de los alertados",
         "fuente": "Registro de asistencia a tutorías"},
        {"kpi": "Estudiantes sin computador/internet con equipo asignado",
         "linea_base": f"{sin_equipo_up} estudiantes sin acceso", "meta_1_anio": "100% atendidos",
         "fuente": "Inventario de préstamo de equipos"},
        {"kpi": "Puntaje global promedio de la cohorte",
         "linea_base": (f"{df.loc[es_up, 'puntaje_global'].mean():.1f} puntos" if es_up.any()
                        else f"{df['puntaje_global'].mean():.1f} puntos"),
         "meta_1_anio": "+5 puntos", "fuente": "Resultados ICFES"},
        {"kpi": "AUC del modelo recalibrado con el nuevo periodo",
         "linea_base": f"{pd.read_csv(DIR_TABLAS / 'metricas_modelo.csv', index_col=0).loc['Modelo - Test', 'roc_auc']:.3f}",
         "meta_1_anio": ">= 0,72", "fuente": "Reentrenamiento anual"},
    ])
    kpis.to_csv(DIR_TABLAS / "kpis_intervencion.csv", index=False, encoding="utf-8")
    with pd.option_context("display.width", 200, "display.max_colwidth", 60):
        print(kpis.to_string(index=False))

    # --- F5. Ética -----------------------------------------------------------
    linea("F5. CONSIDERACIONES ÉTICAS")
    for t in [
        "Correlación no es causalidad: los escenarios son simulaciones del modelo, no efectos "
        "causales demostrados. Deben validarse con un piloto (p. ej. grupo intervenido vs grupo "
        "de comparación) antes de escalar las políticas.",
        "Evitar la estigmatización socioeconómica: el estrato, la educación de los padres o el "
        "tipo de institución no son decisiones del estudiante. La alerta sirve para ofrecer "
        "apoyo voluntario, nunca para restringir admisiones, becas o cupos.",
        "Uso confidencial: la probabilidad individual sólo la conocen la dirección de programa "
        "y bienestar; no se publica ni se comunica como etiqueta de 'bajo rendimiento'.",
        "Equidad: revisar cada periodo que el recall sea similar por género y estrato para que "
        "ningún grupo quede sistemáticamente sin apoyo.",
        "Transparencia y supervisión humana: el estudiante puede conocer qué factores pesan en "
        "su alerta y la decisión final de intervenir la toma una persona.",
        "Protección de datos (Ley 1581 de 2012): uso de datos anonimizados del ICFES con fines "
        "académicos e institucionales.",
    ]:
        imprimir_parrafo("- " + t)

    # --- F6. Criterios de éxito (Sección A) ---------------------------------
    linea("F6. VERIFICACIÓN DE LOS CRITERIOS DE ÉXITO (Sección A)")
    met = pd.read_csv(DIR_TABLAS / "metricas_modelo.csv", index_col=0)
    cv = pd.read_csv(DIR_TABLAS / "validacion_cruzada.csv")
    auc_test = met.loc["Modelo - Test", "roc_auc"]
    brecha = met.loc["Modelo - Train", "roc_auc"] - auc_test
    base = met.loc["Línea base - Test"]
    n_esc = esc["escenario"].nunique()
    criterios = [
        ("Sin fuga de información (sin MOD_* ni puntaje_global en X)",
         not set(COLUMNAS_FUGA) & set(X.columns), f"{X.shape[1]} predictoras"),
        (f"AUC en prueba >= {CRITERIOS_EXITO['auc_minimo']:.2f}",
         auc_test >= CRITERIOS_EXITO["auc_minimo"], f"AUC = {auc_test:.3f}"),
        (f"AUC en validación cruzada (k=5) >= {CRITERIOS_EXITO['auc_minimo']:.2f}",
         cv["roc_auc"].mean() >= CRITERIOS_EXITO["auc_minimo"],
         f"{cv['roc_auc'].mean():.3f} ± {cv['roc_auc'].std(ddof=1):.3f}"),
        ("Supera la línea base (most_frequent) en F1 y AUC",
         met.loc["Modelo - Test", "f1"] > base["f1"] and auc_test > base["roc_auc"],
         f"F1 {met.loc['Modelo - Test', 'f1']:.3f} vs {base['f1']:.3f}; "
         f"AUC {auc_test:.3f} vs {base['roc_auc']:.3f}"),
        (f"Sin sobreajuste (|brecha AUC| < {CRITERIOS_EXITO['brecha_max_train_test_auc']:.2f})",
         abs(brecha) < CRITERIOS_EXITO["brecha_max_train_test_auc"], f"brecha = {brecha:+.4f}"),
        (f"Recall >= {CRITERIOS_EXITO['recall_minimo']:.2f} con el umbral operativo",
         fila_u["recall"] >= CRITERIOS_EXITO["recall_minimo"],
         f"recall = {fila_u['recall']:.3f} (umbral {umbral:.2f})"),
        ("Modelo interpretable (Odds Ratios con IC 95% y p-valor)",
         (DIR_TABLAS / "odds_ratios.csv").exists(), "reports/tablas/odds_ratios.csv"),
        (f">= {CRITERIOS_EXITO['escenarios_minimos']} escenarios contrafactuales simulados",
         n_esc >= CRITERIOS_EXITO["escenarios_minimos"], f"{n_esc} escenarios"),
        ("Modelo serializado para la app (Sección G)", RUTA_MODELO.exists(),
         str(RUTA_MODELO.relative_to(RAIZ))),
    ]
    cumplidos = 0
    for desc, ok, evid in criterios:
        cumplidos += bool(ok)
        print(f" [{'CUMPLE' if ok else 'NO CUMPLE':^9}] {desc:<62} {evid}")
    print(f"\n Criterios cumplidos: {cumplidos}/{len(criterios)}")
    print(f" Figuras: 19_prescriptivo_escenarios.png, 20_prescriptivo_sensibilidad_umbral.png "
          f"({DPI} DPI)")


if __name__ == "__main__":
    main()
