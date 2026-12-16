# -*- coding: utf-8 -*-
"""
Unipamplona SaberPro Analytics - Sección G (Proyecto funcional)
Aplicación web en Streamlit para la Dirección del Programa de Ingeniería de
Sistemas, Universidad de Pamplona - Sede Villa del Rosario.

Ejecutar desde la raíz del repositorio:
    streamlit run app.py

Requiere haber ejecutado antes (o usa los archivos ya incluidos en el repo):
    python src/preprocesamiento.py
    python src/analisis_estadistico.py
    python src/modelo.py
    python src/prescriptivo.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import altair as alt
import joblib
import numpy as np
import pandas as pd
import streamlit as st

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "src"))

from modelo import (  # noqa: E402
    RUTA_MODELO, UMBRAL_ALTO, UMBRAL_OPERATIVO, predecir,
)
from preprocesamiento import (  # noqa: E402
    OBJETIVO, PREDICTORAS, PREDICTORAS_CATEGORICAS, RUTA_LIMPIO, obtener_X_y,
)

DIR_FIG = RAIZ / "reports" / "figures"
DIR_TABLAS = RAIZ / "reports" / "tablas"

AZUL, NARANJA, GRIS, VERDE = "#257de0", "#f47230", "#8c8c8c", "#00b894"

st.set_page_config(
    page_title="Unipamplona SaberPro Analytics",
    page_icon="🎓",
    layout="wide",
)

st.markdown(
    """
    <style>
      .block-container {padding-top: 1.6rem; max-width: 1280px;}
      .encabezado {border-left: 6px solid #257de0; padding: .3rem 0 .3rem 1rem; margin-bottom: .6rem;}
      .encabezado h1 {font-size: 1.85rem; margin: 0;}
      .encabezado p {color: #666; margin: .2rem 0 0 0;}
      div[data-testid="stMetric"] {background: #f6f8fb; border: 1px solid #e6e9ef;
                                   border-radius: 10px; padding: .7rem .9rem;}
      .alerta {border-radius: 12px; padding: 1rem 1.2rem; color: #191919;}
      .alerta h3 {margin: 0 0 .2rem 0;}
      .alto {background: #fde4d6; border: 1px solid #f47230;}
      .medio {background: #fff3d1; border: 1px solid #f2a600;}
      .bajo {background: #dceefe; border: 1px solid #257de0;}
      .nota {color: #666; font-size: .86rem;}
    </style>
    """,
    unsafe_allow_html=True,
)

ETIQUETAS = {
    "edad": "Edad (años)",
    "estu_genero": "Género",
    "fami_estratovivienda": "Estrato de la vivienda",
    "estu_horassemanatrabaja": "Horas de trabajo semanales",
    "fami_tienecomputador": "¿Tiene computador en casa?",
    "fami_tieneinternet": "¿Tiene internet en casa?",
    "fami_tienelavadora": "¿Tiene lavadora en casa?",
    "fami_tieneautomovil": "¿La familia tiene automóvil?",
    "fami_educacionpadre": "Educación del padre",
    "fami_educacionmadre": "Educación de la madre",
    "estu_valormatriculauniversidad": "Valor de la matrícula",
    "estu_pagomatriculabeca": "¿Paga la matrícula con beca?",
    "estu_pagomatriculacredito": "¿Paga la matrícula con crédito?",
    "estu_pagomatriculapadres": "¿Los padres pagan la matrícula?",
    "estu_pagomatriculapropio": "¿Paga la matrícula con recursos propios?",
    "inst_origen": "Origen de la institución",
    "inst_caracter_academico": "Carácter académico de la institución",
}

ORDEN = {
    "fami_estratovivienda": ["Estrato 1", "Estrato 2", "Estrato 3", "Estrato 4", "Estrato 5",
                             "Estrato 6", "Sin Estrato", "Sin información"],
    "estu_horassemanatrabaja": ["No trabaja", "Menos de 10 horas", "Entre 11 y 20 horas",
                                "Entre 21 y 30 horas", "Más de 30 horas", "Sin información"],
    "fami_educacionpadre": [
        "Ninguno", "Primaria incompleta", "Primaria completa",
        "Secundaria (Bachillerato) incompleta", "Secundaria (Bachillerato) completa",
        "Técnica o tecnológica incompleta", "Técnica o tecnológica completa",
        "Educación profesional incompleta", "Educación profesional completa", "Postgrado",
        "No sabe / No aplica"],
    "estu_valormatriculauniversidad": [
        "No pagó matrícula", "Menos de 500 mil", "Entre 500 mil y menos de 1 millón",
        "Entre 1 millón y menos de 2.5 millones", "Entre 2.5 millones y menos de 4 millones",
        "Entre 4 millones y menos de 5.5 millones", "Entre 5.5 millones y menos de 7 millones",
        "Más de 7 millones"],
}
ORDEN["fami_educacionmadre"] = ORDEN["fami_educacionpadre"]


# ---------------------------------------------------------------------------
# Carga de datos y modelo (en caché)
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def cargar_datos() -> pd.DataFrame:
    return pd.read_csv(RUTA_LIMPIO, dtype={c: str for c in PREDICTORAS_CATEGORICAS})


@st.cache_resource(show_spinner="Cargando el modelo...")
def cargar_modelo():
    try:
        return joblib.load(RUTA_MODELO)
    except Exception:  # versión de scikit-learn distinta o archivo ausente: reentrenar
        import modelo as mod
        mod.main()
        return joblib.load(RUTA_MODELO)


@st.cache_data(show_spinner=False)
def leer_tabla(nombre: str, **kwargs) -> pd.DataFrame | None:
    ruta = DIR_TABLAS / nombre
    return pd.read_csv(ruta, **kwargs) if ruta.exists() else None


@st.cache_data(show_spinner=False)
def probabilidades(_modelo, X: pd.DataFrame) -> np.ndarray:
    return _modelo.predict_proba(X)[:, 1]


def num(x: float, d: int = 1) -> str:
    """Formato numérico en español (coma decimal)."""
    return f"{x:.{d}f}".replace(".", ",")


def opciones(df: pd.DataFrame, col: str) -> list[str]:
    presentes = df[col].dropna().unique().tolist()
    if col in ORDEN:
        base = [c for c in ORDEN[col] if c in presentes]
        return base + sorted(c for c in presentes if c not in base)
    return sorted(presentes)


def figura(nombre: str, pie: str | None = None) -> None:
    ruta = DIR_FIG / nombre
    if ruta.exists():
        st.image(str(ruta), caption=pie, width="stretch")
    else:
        st.info(f"Figura no encontrada: reports/figures/{nombre}. Ejecute los scripts de src/.")


df = cargar_datos()
modelo = cargar_modelo()
X_all, y_all = obtener_X_y(df)
prob_all = probabilidades(modelo, X_all)
es_up = (df["es_unipamplona"] == 1).to_numpy()

# ---------------------------------------------------------------------------
# Encabezado y barra lateral
# ---------------------------------------------------------------------------
st.markdown(
    """
    <div class="encabezado">
      <h1>🎓 Unipamplona SaberPro Analytics</h1>
      <p>Sistema de alerta temprana de riesgo académico en Saber Pro ·
         Programa de Ingeniería de Sistemas · Universidad de Pamplona, Sede Villa del Rosario</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("⚙️ Configuración")
    umbral = st.slider("Umbral de alerta (probabilidad)", 0.30, 0.70, UMBRAL_OPERATIVO, 0.05,
                       help="0,40 es el umbral recomendado en la Sección F: recall de 0,84 "
                            "en el conjunto de prueba.")
    st.caption(f"Nivel **Alto** desde {num(max(UMBRAL_ALTO, umbral), 2)} · **Medio** desde "
               f"{num(umbral, 2)} · **Bajo** por debajo.")
    st.divider()
    st.markdown("**Datos:** ICFES Saber Pro, Ingeniería de Sistemas presencial "
                "(periodos 2021-2 y 2022-2 tras la limpieza), datos.gov.co.")
    st.markdown("**Modelo:** regresión logística con 17 predictores previos al examen, "
                "sin fuga de información.")
    st.caption("Las alertas orientan apoyos voluntarios; no deben usarse para excluir "
               "ni etiquetar estudiantes.")

tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Panorama descriptivo",
    "🧠 Modelo y factores de riesgo",
    "🧑‍🎓 Diagnóstico individual",
    "🏛️ Simulador de políticas",
])

# ---------------------------------------------------------------------------
# Pestaña 1 - EDA
# ---------------------------------------------------------------------------
with tab1:
    tasa_nal = df[OBJETIVO].mean() * 100
    tasa_up = df.loc[es_up, OBJETIVO].mean() * 100 if es_up.any() else float("nan")
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Estudiantes analizados", f"{len(df):,}".replace(",", "."))
    c2.metric("Riesgo nacional", f"{tasa_nal:.1f} %".replace(".", ","),
              help="Puntaje global < 150 (promedio de los 5 módulos genéricos)")
    c3.metric("Riesgo Unipamplona", f"{tasa_up:.1f} %".replace(".", ","),
              delta=f"{tasa_up - tasa_nal:+.1f} pp vs. nacional".replace(".", ","),
              delta_color="inverse", help=f"{int(es_up.sum())} estudiantes de la U. de Pamplona")
    c4.metric("Puntaje global promedio", f"{df['puntaje_global'].mean():.1f}".replace(".", ","))
    c5.metric("Edad mediana", f"{df['edad'].median():.0f} años")

    st.subheader("¿Dónde se concentra el riesgo?")
    f1, f2 = st.columns([1, 2])
    with f1:
        variable = st.selectbox("Variable", PREDICTORAS_CATEGORICAS,
                                format_func=lambda c: ETIQUETAS[c].replace("¿", "").replace("?", ""),
                                index=PREDICTORAS_CATEGORICAS.index("fami_estratovivienda"))
        poblacion = st.radio("Población", ["Nacional", "Unipamplona"], horizontal=True)
        periodos = st.multiselect("Periodos", sorted(df["periodo"].unique()),
                                  default=sorted(df["periodo"].unique()))
    sub = df[df["periodo"].isin(periodos)]
    if poblacion == "Unipamplona":
        sub = sub[sub["es_unipamplona"] == 1]
    with f2:
        if sub.empty:
            st.warning("No hay estudiantes con esos filtros.")
        else:
            t = (sub.groupby(variable)[OBJETIVO].agg(["mean", "size"]).reset_index()
                 .rename(columns={variable: "categoria", "mean": "tasa", "size": "n"}))
            t["tasa"] *= 100
            orden = [c for c in opciones(df, variable) if c in t["categoria"].tolist()]
            barras = alt.Chart(t).mark_bar(color=NARANJA, cornerRadiusEnd=4).encode(
                x=alt.X("tasa:Q", title="Estudiantes en riesgo (%)", scale=alt.Scale(domain=[0, 100])),
                y=alt.Y("categoria:N", sort=orden, title=None, axis=alt.Axis(labelLimit=320)),
                tooltip=[alt.Tooltip("categoria:N", title="Categoría"),
                         alt.Tooltip("tasa:Q", title="Riesgo (%)", format=".1f"),
                         alt.Tooltip("n:Q", title="Estudiantes")],
            )
            regla = alt.Chart(pd.DataFrame({"x": [sub[OBJETIVO].mean() * 100]})).mark_rule(
                color="#191919", strokeDash=[4, 4]).encode(x="x:Q")
            st.altair_chart((barras + regla).properties(height=max(220, 34 * len(t))),
                            width="stretch")
            st.caption(f"{len(sub):,} estudiantes. La línea punteada es la tasa de riesgo "
                       "de la población filtrada.".replace(",", "."))

    st.subheader("Gráficos del análisis estadístico (Sección D)")
    graficos = {
        "Distribución del puntaje global": "02_univ_hist_puntaje_global.png",
        "Riesgo por condiciones socioeconómicas": "05_biv_riesgo_socioeconomico.png",
        "Riesgo por tecnología y financiación": "06_biv_riesgo_tecnologia_matricula.png",
        "Unipamplona vs. resto del país": "10_biv_unipamplona_vs_pais.png",
        "Estrato x horas de trabajo": "11_multi_heatmap_estrato_horas.png",
        "Fuerza de asociación (V de Cramér)": "14_multi_ranking_asociacion.png",
        "Edad según riesgo": "08_biv_edad_vs_riesgo.png",
        "Matriz de V de Cramér": "12_multi_matriz_cramer_v.png",
    }
    elegido = st.selectbox("Gráfico", list(graficos))
    figura(graficos[elegido])
    ruta_h = RAIZ / "reports" / "hallazgos_principales.md"
    if ruta_h.exists():
        with st.expander("Los 5 hallazgos principales"):
            st.markdown(ruta_h.read_text(encoding="utf-8").split("\n", 1)[1])

# ---------------------------------------------------------------------------
# Pestaña 2 - Modelo
# ---------------------------------------------------------------------------
with tab2:
    met = leer_tabla("metricas_modelo.csv", index_col=0)
    cv = leer_tabla("validacion_cruzada.csv")
    sens = leer_tabla("sensibilidad_umbral.csv")
    if met is not None:
        mt, mb = met.loc["Modelo - Test"], met.loc["Línea base - Test"]
        fila_u = None
        if sens is not None:
            cerca = (sens["umbral"] - umbral).abs().idxmin()
            fila_u = sens.loc[cerca]
        c = st.columns(5)
        c[0].metric("ROC-AUC (prueba)", num(mt['roc_auc'], 3),
                    delta=f"+{num(mt['roc_auc'] - mb['roc_auc'], 3)} vs. base")
        if fila_u is not None:
            c[1].metric(f"Recall (umbral {num(fila_u['umbral'], 2)})", num(fila_u['recall'], 3))
            c[2].metric(f"Precision (umbral {num(fila_u['umbral'], 2)})", num(fila_u['precision'], 3))
            c[3].metric(f"F1 (umbral {num(fila_u['umbral'], 2)})", num(fila_u['f1'], 3))
        if cv is not None:
            c[4].metric("AUC validación cruzada", num(cv['roc_auc'].mean(), 3),
                        delta=f"± {num(cv['roc_auc'].std(ddof=1), 3)} (k=5)", delta_color="off")
        cumple_auc = mt["roc_auc"] >= 0.72
        cumple_rec = fila_u is not None and fila_u["recall"] >= 0.70
        st.markdown(
            f"**Criterios de éxito (Sección A):** ROC-AUC ≥ 0,72 → "
            f"{'✅ cumple' if cumple_auc else '❌ no cumple'} · Recall ≥ 0,70 → "
            f"{'✅ cumple' if cumple_rec else '❌ no cumple'}")
        with st.expander("Métricas completas: entrenamiento, prueba y línea base"):
            st.dataframe(met.drop(columns="brecha_train_test", errors="ignore").round(4),
                         width="stretch")
            st.caption("La línea base (DummyClassifier most_frequent) siempre predice "
                       "'Satisfactorio'. Train y Test casi iguales: no hay sobreajuste.")

    g1, g2 = st.columns(2)
    with g1:
        figura("16_modelo_matriz_confusion.png", "Matriz de confusión (umbral 0,50)")
    with g2:
        figura("17_modelo_curva_roc.png", "Curva ROC en el conjunto de prueba")
    if sens is not None:
        st.subheader("Precision, Recall y F1 según el umbral")
        largo = sens.melt(id_vars="umbral", value_vars=["precision", "recall", "f1"],
                          var_name="métrica", value_name="valor")
        lineas = alt.Chart(largo).mark_line(point=True, strokeWidth=2).encode(
            x=alt.X("umbral:Q", title="Umbral de decisión"),
            y=alt.Y("valor:Q", title="Valor (0-1)", scale=alt.Scale(domain=[0, 1])),
            color=alt.Color("métrica:N", scale=alt.Scale(domain=["precision", "recall", "f1"],
                                                         range=[AZUL, NARANJA, VERDE])),
            tooltip=["umbral", "métrica", alt.Tooltip("valor:Q", format=".3f")],
        )
        regla = alt.Chart(pd.DataFrame({"u": [umbral]})).mark_rule(
            color="#191919", strokeDash=[4, 4]).encode(x="u:Q")
        st.altair_chart((lineas + regla).properties(height=300), width="stretch")

    st.subheader("Factores de riesgo: Odds Ratios")
    orr = leer_tabla("odds_ratios.csv")
    if orr is not None:
        orr = orr[orr["termino"] != "const"].copy()
        especiales = {"edad": ("Edad", "Por cada desviación estándar (~5 años)"),
                      "sin_informacion_hogar": ("No respondió el bloque de hogar",
                                                "Sin información en estrato o bienes")}
        orr["variable"] = orr["termino"].map(
            lambda t: especiales[t][0] if t in especiales else
            ETIQUETAS.get(t.split("=")[0], t).replace("¿", "").replace("?", ""))
        orr["categoria"] = orr["termino"].map(
            lambda t: especiales[t][1] if t in especiales else t.split("=", 1)[-1])
        orr["efecto"] = np.where(orr["odds_ratio"] > 1, "Aumenta el riesgo", "Reduce el riesgo")
        orr["interpretacion"] = np.where(
            orr["odds_ratio"] > 1,
            "Odds de riesgo x" + orr["odds_ratio"].round(2).astype(str),
            "Odds de riesgo -" + ((1 - orr["odds_ratio"]) * 100).round(0).astype(int).astype(str) + " %")
        solo_sig = st.toggle("Mostrar solo factores significativos (p < 0,05)", value=True)
        vista = orr[orr["p_valor"] < 0.05] if solo_sig else orr
        vista = vista.sort_values("odds_ratio", ascending=False)
        st.dataframe(
            vista[["variable", "categoria", "odds_ratio", "ic95_inf", "ic95_sup", "p_valor",
                   "efecto", "interpretacion"]],
            column_config={
                "variable": "Variable", "categoria": "Categoría (vs. referencia)",
                "odds_ratio": st.column_config.NumberColumn("OR", format="%.2f"),
                "ic95_inf": st.column_config.NumberColumn("IC 95 % inf.", format="%.2f"),
                "ic95_sup": st.column_config.NumberColumn("IC 95 % sup.", format="%.2f"),
                "p_valor": st.column_config.NumberColumn("p-valor", format="%.4f"),
                "efecto": "Efecto", "interpretacion": "Lectura",
            },
            hide_index=True, width="stretch", height=380)
        st.caption("Cada OR compara la categoría con su referencia (Estrato 1, No trabaja, "
                   "tiene computador, educación Secundaria completa, Universidad...) manteniendo "
                   "el resto constante. Las asociaciones no implican causalidad.")
        figura("18_modelo_odds_ratios.png")

# ---------------------------------------------------------------------------
# Pestaña 3 - Diagnóstico individual
# ---------------------------------------------------------------------------
def recomendaciones(perfil: dict, prob: float) -> list[str]:
    r = []
    if prob >= max(UMBRAL_ALTO, umbral):
        r.append("📚 **Tutoría académica intensiva** en razonamiento cuantitativo, lectura "
                 "crítica e inglés, con simulacros Saber Pro cada mes.")
    elif prob >= umbral:
        r.append("📝 **Taller de preparación Saber Pro** y seguimiento del docente consejero.")
    else:
        r.append("✅ Perfil sin alerta: mantener el acompañamiento regular y los simulacros "
                 "generales del programa.")
    if perfil["fami_tienecomputador"] != "Si" or perfil["fami_tieneinternet"] != "Si":
        r.append("💻 **Préstamo de portátil y plan de datos** (programa de conectividad).")
    if perfil["estu_horassemanatrabaja"] in ("Entre 21 y 30 horas", "Más de 30 horas"):
        r.append("🕒 **Beca de monitoría de dedicación completa** para reducir la dependencia "
                 "del empleo externo; horarios flexibles de tutoría.")
    if perfil["fami_estratovivienda"] in ("Estrato 1", "Estrato 2", "Sin Estrato"):
        r.append("🤝 **Bienestar universitario:** apoyo alimentario, transporte y "
                 "convocatorias de becas socioeconómicas.")
    if perfil["estu_pagomatriculacredito"] == "Si" or perfil["estu_pagomatriculapropio"] == "Si":
        r.append("💰 **Orientación financiera** sobre descuentos y becas de matrícula.")
    return r


with tab3:
    st.markdown("Ingrese el perfil del estudiante. El modelo usa solo información previa al "
                "examen y calcula su probabilidad de obtener un puntaje global menor a 150.")
    up = df[df["es_unipamplona"] == 1]
    base = up if len(up) else df

    def por_defecto(col):
        ops = opciones(df, col)
        moda = base[col].mode().iloc[0]
        return ops.index(moda) if moda in ops else 0

    with st.form("formulario_estudiante"):
        a, b, c = st.columns(3)
        with a:
            st.markdown("**Datos personales y laborales**")
            edad = st.number_input(ETIQUETAS["edad"], 17, 70, int(base["edad"].median()))
            genero = st.selectbox(ETIQUETAS["estu_genero"], opciones(df, "estu_genero"),
                                  index=por_defecto("estu_genero"),
                                  format_func=lambda v: {"M": "Masculino", "F": "Femenino"}.get(v, v))
            horas = st.selectbox(ETIQUETAS["estu_horassemanatrabaja"],
                                 opciones(df, "estu_horassemanatrabaja"),
                                 index=por_defecto("estu_horassemanatrabaja"))
            estrato = st.selectbox(ETIQUETAS["fami_estratovivienda"],
                                   opciones(df, "fami_estratovivienda"),
                                   index=por_defecto("fami_estratovivienda"))
        with b:
            st.markdown("**Hogar y tecnología**")
            pc = st.radio(ETIQUETAS["fami_tienecomputador"], opciones(df, "fami_tienecomputador"),
                          index=por_defecto("fami_tienecomputador"), horizontal=True)
            net = st.radio(ETIQUETAS["fami_tieneinternet"], opciones(df, "fami_tieneinternet"),
                           index=por_defecto("fami_tieneinternet"), horizontal=True)
            lav = st.radio(ETIQUETAS["fami_tienelavadora"], opciones(df, "fami_tienelavadora"),
                           index=por_defecto("fami_tienelavadora"), horizontal=True)
            auto = st.radio(ETIQUETAS["fami_tieneautomovil"], opciones(df, "fami_tieneautomovil"),
                            index=por_defecto("fami_tieneautomovil"), horizontal=True)
            padre = st.selectbox(ETIQUETAS["fami_educacionpadre"], opciones(df, "fami_educacionpadre"),
                                 index=por_defecto("fami_educacionpadre"))
            madre = st.selectbox(ETIQUETAS["fami_educacionmadre"], opciones(df, "fami_educacionmadre"),
                                 index=por_defecto("fami_educacionmadre"))
        with c:
            st.markdown("**Financiación e institución**")
            valor = st.selectbox(ETIQUETAS["estu_valormatriculauniversidad"],
                                 opciones(df, "estu_valormatriculauniversidad"),
                                 index=por_defecto("estu_valormatriculauniversidad"))
            beca = st.radio(ETIQUETAS["estu_pagomatriculabeca"], ["No", "Si"],
                            index=["No", "Si"].index(base["estu_pagomatriculabeca"].mode().iloc[0]),
                            horizontal=True)
            credito = st.radio(ETIQUETAS["estu_pagomatriculacredito"], ["No", "Si"],
                               index=["No", "Si"].index(base["estu_pagomatriculacredito"].mode().iloc[0]),
                               horizontal=True)
            padres = st.radio(ETIQUETAS["estu_pagomatriculapadres"], ["No", "Si"],
                              index=["No", "Si"].index(base["estu_pagomatriculapadres"].mode().iloc[0]),
                              horizontal=True)
            propio = st.radio(ETIQUETAS["estu_pagomatriculapropio"], ["No", "Si"],
                              index=["No", "Si"].index(base["estu_pagomatriculapropio"].mode().iloc[0]),
                              horizontal=True)
            origen = st.selectbox(ETIQUETAS["inst_origen"], opciones(df, "inst_origen"),
                                  index=por_defecto("inst_origen"))
            caracter = st.selectbox(ETIQUETAS["inst_caracter_academico"],
                                    opciones(df, "inst_caracter_academico"),
                                    index=por_defecto("inst_caracter_academico"))
        enviado = st.form_submit_button("Calcular riesgo", type="primary", width="stretch")

    st.caption("Valores iniciales: perfil más frecuente de los estudiantes de Unipamplona en el dataset.")
    datos_estudiante = {
        "edad": int(edad), "estu_genero": genero, "fami_estratovivienda": estrato,
        "estu_horassemanatrabaja": horas, "fami_tienecomputador": pc, "fami_tieneinternet": net,
        "fami_tienelavadora": lav, "fami_tieneautomovil": auto, "fami_educacionpadre": padre,
        "fami_educacionmadre": madre, "estu_valormatriculauniversidad": valor,
        "estu_pagomatriculabeca": beca, "estu_pagomatriculacredito": credito,
        "estu_pagomatriculapadres": padres, "estu_pagomatriculapropio": propio,
        "inst_origen": origen, "inst_caracter_academico": caracter,
    }
    if enviado or "ultimo_resultado" in st.session_state:
        if enviado:
            st.session_state["ultimo_resultado"] = datos_estudiante
        perfil = st.session_state["ultimo_resultado"]
        res = predecir(perfil, modelo, umbral=umbral)
        p = res["probabilidad_riesgo"]
        clase = {"Alto": "alto", "Medio": "medio", "Bajo": "bajo"}[res["nivel"]]
        icono = {"Alto": "🔴", "Medio": "🟠", "Bajo": "🔵"}[res["nivel"]]
        r1, r2 = st.columns([1, 2])
        with r1:
            st.markdown(
                f"""<div class="alerta {clase}">
                <h3>{icono} Riesgo {res['nivel'].lower()}</h3>
                <div style="font-size:2.4rem;font-weight:700">{num(p * 100)} %</div>
                <div>probabilidad de obtener un puntaje global &lt; 150</div>
                <div class="nota">Umbral de alerta: {num(umbral, 2)} ·
                promedio nacional: {num(prob_all.mean() * 100)} %</div></div>""",
                unsafe_allow_html=True)
        with r2:
            st.markdown("**Recomendaciones personalizadas**")
            for t in recomendaciones(perfil, p):
                st.markdown(f"- {t}")
        # ¿Qué pasaría si...? para este estudiante
        cambios = {
            "Con portátil e internet": {"fami_tienecomputador": "Si", "fami_tieneinternet": "Si"},
            "Sin empleo (monitoría completa)": {"estu_horassemanatrabaja": "No trabaja"},
            "Ambos apoyos": {"fami_tienecomputador": "Si", "fami_tieneinternet": "Si",
                             "estu_horassemanatrabaja": "No trabaja"},
        }
        filas = [{"escenario": "Situación actual", "probabilidad": p * 100}]
        for nombre, cambio in cambios.items():
            q = predecir({**perfil, **cambio}, modelo, umbral=umbral)["probabilidad_riesgo"]
            filas.append({"escenario": nombre, "probabilidad": q * 100})
        t = pd.DataFrame(filas)
        t["cambio"] = t["probabilidad"] - p * 100
        st.markdown("**¿Qué pasaría si la universidad lo apoya?**")
        graf = alt.Chart(t).mark_bar(cornerRadiusEnd=4).encode(
            x=alt.X("probabilidad:Q", title="Probabilidad de riesgo (%)",
                    scale=alt.Scale(domain=[0, 100])),
            y=alt.Y("escenario:N", sort=None, title=None, axis=alt.Axis(labelLimit=320)),
            color=alt.condition(alt.datum.escenario == "Situación actual",
                                alt.value(NARANJA), alt.value(AZUL)),
            tooltip=["escenario", alt.Tooltip("probabilidad:Q", format=".1f"),
                     alt.Tooltip("cambio:Q", title="Cambio (pp)", format="+.1f")],
        )
        texto = graf.mark_text(align="left", dx=4, color="#191919").encode(
            text=alt.Text("probabilidad:Q", format=".1f"))
        st.altair_chart((graf + texto).properties(height=180), width="stretch")
        st.caption("Simulación del modelo (asociación, no efecto causal garantizado).")

# ---------------------------------------------------------------------------
# Pestaña 4 - Simulador de políticas
# ---------------------------------------------------------------------------
with tab4:
    st.markdown("Simule el efecto esperado de dos programas institucionales sobre la tasa de "
                "riesgo prevista. Cada estudiante elegible recibe el apoyo con la probabilidad "
                "de cobertura indicada; se reporta el valor esperado.")
    p1, p2 = st.columns(2)
    with p1:
        pob = st.radio("Población objetivo", ["Unipamplona (Villa del Rosario)", "Nacional"],
                       horizontal=True, key="pob_sim")
        st.markdown("**Programa 1 · Becas de monitoría interna**")
        horas_elegibles = st.multiselect(
            "Estudiantes elegibles (horas de trabajo actuales)",
            ["Más de 30 horas", "Entre 21 y 30 horas", "Entre 11 y 20 horas"],
            default=["Más de 30 horas"])
        destino = st.selectbox("Carga laboral tras la beca",
                               ["No trabaja", "Menos de 10 horas"],
                               help="En el modelo, pasar a 'Menos de 10 horas' no reduce el "
                                    "riesgo; el efecto aparece al dejar el empleo externo.")
        cob1 = st.slider("Cobertura de la beca (%)", 0, 100, 50, 5)
    with p2:
        st.markdown("**Programa 2 · Préstamo de equipos y conectividad**")
        st.caption("Elegibles: estudiantes sin computador o sin internet en casa.")
        cob2 = st.slider("Cobertura del préstamo (%)", 0, 100, 100, 5)

    mask_pob = es_up if pob.startswith("Unipamplona") else np.ones(len(df), dtype=bool)
    Xp = X_all[mask_pob].reset_index(drop=True)
    base_p = prob_all[mask_pob]
    el1 = Xp["estu_horassemanatrabaja"].isin(horas_elegibles).to_numpy()
    el2 = (Xp["fami_tienecomputador"].ne("Si") | Xp["fami_tieneinternet"].ne("Si")).to_numpy()

    def con_cambios(X, horas_c, equipo_c):
        Xc = X.copy()
        if horas_c:
            Xc.loc[el1, "estu_horassemanatrabaja"] = destino
        if equipo_c:
            Xc.loc[el2, "fami_tienecomputador"] = "Si"
            Xc.loc[el2, "fami_tieneinternet"] = "Si"
        return modelo.predict_proba(Xc)[:, 1]

    p_h = con_cambios(Xp, True, False)
    p_e = con_cambios(Xp, False, True)
    p_he = con_cambios(Xp, True, True)
    a1, a2 = cob1 / 100, cob2 / 100
    # valor esperado con asignación independiente de ambos programas
    esperado = ((1 - a1) * (1 - a2) * base_p + a1 * (1 - a2) * p_h
                + (1 - a1) * a2 * p_e + a1 * a2 * p_he)

    antes, despues = base_p.mean() * 100, esperado.mean() * 100
    alertas_antes = int((base_p >= umbral).sum())
    alertas_despues = float(((1 - a1) * (1 - a2) * (base_p >= umbral) + a1 * (1 - a2) * (p_h >= umbral)
                             + (1 - a1) * a2 * (p_e >= umbral) + a1 * a2 * (p_he >= umbral)).sum())
    m = st.columns(5)
    m[0].metric("Riesgo previsto actual", f"{num(antes)} %")
    m[1].metric("Riesgo con programas", f"{num(despues)} %",
                delta=f"{'+' if despues >= antes else '-'}{num(abs(despues - antes), 2)} pp",
                delta_color="inverse")
    m[2].metric(f"Alertas (umbral {num(umbral, 2)})", f"{alertas_antes} → {alertas_despues:.0f}",
                delta=f"{alertas_despues - alertas_antes:+.0f}", delta_color="inverse")
    m[3].metric("Becas esperadas", f"{a1 * el1.sum():.0f} de {int(el1.sum())}")
    m[4].metric("Equipos esperados", f"{a2 * el2.sum():.0f} de {int(el2.sum())}")

    st.markdown("**Efecto en los estudiantes elegibles (cobertura total)**")
    filas = []
    if el1.any():
        filas.append({"programa": f"Monitoría → {destino}", "n": int(el1.sum()),
                      "antes": base_p[el1].mean() * 100, "despues": p_h[el1].mean() * 100})
    if el2.any():
        filas.append({"programa": "Equipo + conectividad", "n": int(el2.sum()),
                      "antes": base_p[el2].mean() * 100, "despues": p_e[el2].mean() * 100})
    ambos = el1 | el2
    if ambos.any():
        filas.append({"programa": "Ambos programas", "n": int(ambos.sum()),
                      "antes": base_p[ambos].mean() * 100, "despues": p_he[ambos].mean() * 100})
    if filas:
        t = pd.DataFrame(filas)
        t["cambio_pp"] = t["despues"] - t["antes"]
        largo = t.melt(id_vars=["programa", "n", "cambio_pp"], value_vars=["antes", "despues"],
                       var_name="momento", value_name="prob")
        largo["momento"] = largo["momento"].map({"antes": "Antes", "despues": "Después"})
        graf = alt.Chart(largo).mark_bar(cornerRadiusEnd=3).encode(
            y=alt.Y("programa:N", title=None, axis=alt.Axis(labelLimit=320)),
            yOffset=alt.YOffset("momento:N", sort=["Antes", "Después"]),
            x=alt.X("prob:Q", title="Probabilidad media de riesgo (%)",
                    scale=alt.Scale(domain=[0, 100])),
            color=alt.Color("momento:N", scale=alt.Scale(domain=["Antes", "Después"],
                                                         range=[NARANJA, AZUL]), title=None),
            tooltip=["programa", "momento", alt.Tooltip("prob:Q", format=".1f"),
                     alt.Tooltip("cambio_pp:Q", title="Cambio (pp)", format="+.1f"),
                     alt.Tooltip("n:Q", title="Elegibles")],
        ).properties(height=70 * len(t) + 40)
        st.altair_chart(graf, width="stretch")
        st.dataframe(t.rename(columns={"programa": "Programa", "n": "Elegibles",
                                       "antes": "Antes (%)", "despues": "Después (%)",
                                       "cambio_pp": "Cambio (pp)"}).round(2),
                     hide_index=True, width="stretch")
    else:
        st.info("No hay estudiantes elegibles con la selección actual.")

    mat = leer_tabla("matriz_impacto_esfuerzo.csv")
    if mat is not None:
        with st.expander("Matriz impacto-esfuerzo (Sección F)"):
            st.dataframe(mat, hide_index=True, width="stretch")
    st.caption("⚠️ Correlación no es causalidad: valide cada programa con un piloto antes de "
               "escalarlo. Las alertas son confidenciales y solo sirven para ofrecer apoyo.")
