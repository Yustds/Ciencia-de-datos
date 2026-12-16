# -*- coding: utf-8 -*-
"""
Unipamplona SaberPro Analytics
Sección C - Preprocesamiento y calidad de datos.

Flujo (ejecutar desde la raíz del repositorio):
    python src/preprocesamiento.py

Entradas:
    data/raw/saber_pro_raw.csv            (10.018 filas x 57 columnas, ICFES)

Salidas:
    data/processed/saber_pro_limpio.csv   Dataset limpio (snake_case)
    data/processed/log_limpieza.csv       Auditoría paso a paso de la limpieza
    data/processed/perfil_calidad_antes.csv
    data/processed/perfil_calidad_despues.csv
    data/processed/estadistica_descriptiva.csv
    data/processed/frecuencias_categoricas.csv

Decisiones clave:
    * puntaje_global = promedio aritmético de los 5 módulos genéricos.
    * riesgo_bajo_desempeno = 1 si puntaje_global < 150, 0 si >= 150.
    * Anti-fuga: las 7 columnas MOD_* NO se exportan. puntaje_global se
      conserva sólo para el EDA (Sección D) y DEBE excluirse antes de
      entrenar; use obtener_X_y() o la constante COLUMNAS_FUGA.
"""

from __future__ import annotations

import re
import sys
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

# Consola de Windows (cp1252): forzar UTF-8 para imprimir tildes y símbolos
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# ---------------------------------------------------------------------------
# Rutas y constantes
# ---------------------------------------------------------------------------
RAIZ = Path(__file__).resolve().parents[1]
RUTA_RAW = RAIZ / "data" / "raw" / "saber_pro_raw.csv"
DIR_PROCESSED = RAIZ / "data" / "processed"
RUTA_LIMPIO = DIR_PROCESSED / "saber_pro_limpio.csv"
RUTA_LOG = DIR_PROCESSED / "log_limpieza.csv"

UMBRAL_RIESGO = 150
EDAD_MIN, EDAD_MAX = 17, 70

MODULOS_PUNTAJE = [
    "MOD_RAZONA_CUANTITAT_PUNT",
    "MOD_LECTURA_CRITICA_PUNT",
    "MOD_COMPETEN_CIUDADA_PUNT",
    "MOD_INGLES_PUNT",
    "MOD_COMUNI_ESCRITA_PUNT",
]
COLUMNAS_MOD = MODULOS_PUNTAJE + ["MOD_COMUNI_ESCRITA_DESEM", "MOD_INGLES_DESEM"]

# 16 predictoras categóricas (nombres originales del ICFES)
PREDICTORAS_CATEGORICAS_RAW = [
    "ESTU_GENERO",
    "FAMI_ESTRATOVIVIENDA",
    "ESTU_HORASSEMANATRABAJA",
    "FAMI_TIENECOMPUTADOR",
    "FAMI_TIENEINTERNET",
    "FAMI_TIENELAVADORA",
    "FAMI_TIENEAUTOMOVIL",
    "FAMI_EDUCACIONPADRE",
    "FAMI_EDUCACIONMADRE",
    "ESTU_VALORMATRICULAUNIVERSIDAD",
    "ESTU_PAGOMATRICULABECA",
    "ESTU_PAGOMATRICULACREDITO",
    "ESTU_PAGOMATRICULAPADRES",
    "ESTU_PAGOMATRICULAPROPIO",
    "INST_ORIGEN",
    "INST_CARACTER_ACADEMICO",
]
# Informativas (EDA / filtros institucionales). No se usan como predictoras.
INFORMATIVAS_RAW = ["PERIODO", "INST_NOMBRE_INSTITUCION", "ESTU_DEPTO_RESIDE"]
AUXILIARES_RAW = ["ESTU_CONSECUTIVO", "ESTU_FECHANACIMIENTO"]


def a_snake_case(nombre: str) -> str:
    """'ESTU_GENERO' -> 'estu_genero'; quita tildes y caracteres especiales."""
    s = unicodedata.normalize("NFKD", str(nombre)).encode("ascii", "ignore").decode()
    s = re.sub(r"[^0-9a-zA-Z]+", "_", s).strip("_").lower()
    return re.sub(r"_+", "_", s)


# Nombres finales (snake_case) para usar en las Secciones D, E, F y G
PREDICTORAS_CATEGORICAS = [a_snake_case(c) for c in PREDICTORAS_CATEGORICAS_RAW]
PREDICTORAS_NUMERICAS = ["edad"]
PREDICTORAS = PREDICTORAS_NUMERICAS + PREDICTORAS_CATEGORICAS  # 17 variables
INFORMATIVAS = [a_snake_case(c) for c in INFORMATIVAS_RAW] + ["es_unipamplona"]
OBJETIVO = "riesgo_bajo_desempeno"
COLUMNAS_FUGA = ["puntaje_global"] + [a_snake_case(c) for c in COLUMNAS_MOD]

CAT_SIN_INFO = "Sin información"


# ---------------------------------------------------------------------------
# Registro de auditoría (log de limpieza)
# ---------------------------------------------------------------------------
class LogLimpieza:
    """Acumula cada transformación con filas antes/después y su justificación."""

    def __init__(self) -> None:
        self.registros: list[dict] = []

    def registrar(self, etapa, accion, columna, filas_antes, filas_despues,
                  registros_afectados, justificacion) -> None:
        self.registros.append({
            "paso": len(self.registros) + 1,
            "etapa": etapa,
            "accion": accion,
            "columna": columna,
            "filas_antes": int(filas_antes),
            "filas_despues": int(filas_despues),
            "registros_afectados": int(registros_afectados),
            "justificacion": justificacion,
        })
        print(f"  [{len(self.registros):02d}] {etapa} | {accion} | {columna} "
              f"| afectados={registros_afectados}")

    def a_dataframe(self) -> pd.DataFrame:
        return pd.DataFrame(self.registros)


# ---------------------------------------------------------------------------
# C1. Perfil de calidad
# ---------------------------------------------------------------------------
def perfil_calidad(df: pd.DataFrame, titulo: str = "Perfil de calidad",
                   mostrar: bool = True) -> pd.DataFrame:
    """Resumen de calidad por columna: tipo, nulos, únicos, moda y ejemplo.

    Devuelve un DataFrame (una fila por columna) y, si mostrar=True, imprime
    un resumen general (dimensiones, duplicados, memoria y top de nulos).
    """
    n = len(df)
    filas = []
    for col in df.columns:
        serie = df[col]
        no_nulos = serie.dropna()
        moda = no_nulos.mode()
        filas.append({
            "columna": col,
            "tipo": str(serie.dtype),
            "no_nulos": int(serie.notna().sum()),
            "nulos": int(serie.isna().sum()),
            "pct_nulos": round(serie.isna().mean() * 100, 2) if n else 0.0,
            "valores_unicos": int(serie.nunique(dropna=True)),
            "moda": moda.iloc[0] if len(moda) else np.nan,
            "ejemplo": no_nulos.iloc[0] if len(no_nulos) else np.nan,
        })
    perfil = pd.DataFrame(filas)

    if mostrar:
        print("\n" + "=" * 78)
        print(f" {titulo}")
        print("=" * 78)
        print(f" Filas: {df.shape[0]:,} | Columnas: {df.shape[1]}")
        print(f" Filas duplicadas (exactas): {int(df.duplicated().sum())}")
        print(f" Celdas nulas: {int(df.isna().sum().sum()):,} "
              f"({df.isna().mean().mean() * 100:.2f}% del total)")
        print(f" Memoria: {df.memory_usage(deep=True).sum() / 1024 ** 2:.2f} MB")
        con_nulos = perfil[perfil["nulos"] > 0].sort_values("nulos", ascending=False)
        if len(con_nulos):
            print(f" Columnas con nulos: {len(con_nulos)}")
            print(con_nulos[["columna", "tipo", "nulos", "pct_nulos"]]
                  .head(25).to_string(index=False))
        else:
            print(" Columnas con nulos: 0")
    return perfil


# ---------------------------------------------------------------------------
# Utilidades de limpieza
# ---------------------------------------------------------------------------
def _normalizar_texto(serie: pd.Series) -> pd.Series:
    """Quita espacios sobrantes; cadenas vacías o 'nan' pasan a NaN."""
    s = serie.astype("string").str.strip().str.replace(r"\s+", " ", regex=True)
    return s.replace({"": pd.NA, "nan": pd.NA, "NaN": pd.NA, "None": pd.NA})


def _unificar_si_no(serie: pd.Series) -> pd.Series:
    mapa = {"si": "Si", "sí": "Si", "s": "Si", "yes": "Si",
            "no": "No", "n": "No"}
    return serie.map(lambda v: mapa.get(str(v).strip().lower(), v)
                     if pd.notna(v) else v)


def estadistica_descriptiva(df: pd.DataFrame, columnas: list[str]) -> pd.DataFrame:
    """Media, mediana, moda, desviación, cuartiles, IQR, asimetría y curtosis."""
    filas = []
    for col in columnas:
        x = pd.to_numeric(df[col], errors="coerce").dropna().astype(float)
        q1, q2, q3 = x.quantile([0.25, 0.50, 0.75])
        iqr = q3 - q1
        moda = x.mode()
        filas.append({
            "variable": col,
            "n": int(x.size),
            "media": x.mean(),
            "mediana": x.median(),
            "moda": moda.iloc[0] if len(moda) else np.nan,
            "desv_estandar": x.std(ddof=1),
            "varianza": x.var(ddof=1),
            "coef_variacion_pct": x.std(ddof=1) / x.mean() * 100 if x.mean() else np.nan,
            "minimo": x.min(),
            "Q1": q1,
            "Q2": q2,
            "Q3": q3,
            "IQR": iqr,
            "limite_inf_iqr": q1 - 1.5 * iqr,
            "limite_sup_iqr": q3 + 1.5 * iqr,
            "maximo": x.max(),
            "rango": x.max() - x.min(),
            "asimetria": stats.skew(x, bias=False),
            "curtosis_exceso": stats.kurtosis(x, fisher=True, bias=False),
        })
    return pd.DataFrame(filas).round(4)


def frecuencias_categoricas(df: pd.DataFrame, columnas: list[str],
                            objetivo: str = OBJETIVO) -> pd.DataFrame:
    """Frecuencia absoluta, relativa y tasa de riesgo por categoría."""
    partes = []
    for col in columnas:
        g = df.groupby(col, dropna=False, observed=True)[objetivo]
        t = pd.DataFrame({
            "frecuencia": g.size(),
            "tasa_riesgo_pct": (g.mean() * 100).round(2),
        }).reset_index().rename(columns={col: "categoria"})
        t.insert(0, "variable", col)
        t["porcentaje"] = (t["frecuencia"] / len(df) * 100).round(2)
        partes.append(t.sort_values("frecuencia", ascending=False))
    return pd.concat(partes, ignore_index=True)[
        ["variable", "categoria", "frecuencia", "porcentaje", "tasa_riesgo_pct"]]


DESCRIPCIONES = {
    "edad": ("Numérica continua", "Edad al presentar la prueba: año de PERIODO - año de ESTU_FECHANACIMIENTO", "PERIODO, ESTU_FECHANACIMIENTO"),
    "estu_genero": ("Categórica nominal", "Género del estudiante", "ESTU_GENERO"),
    "fami_estratovivienda": ("Categórica ordinal", "Estrato socioeconómico de la vivienda", "FAMI_ESTRATOVIVIENDA"),
    "estu_horassemanatrabaja": ("Categórica ordinal", "Horas semanales que trabaja el estudiante", "ESTU_HORASSEMANATRABAJA"),
    "fami_tienecomputador": ("Categórica binaria", "El hogar tiene computador", "FAMI_TIENECOMPUTADOR"),
    "fami_tieneinternet": ("Categórica binaria", "El hogar tiene servicio de internet", "FAMI_TIENEINTERNET"),
    "fami_tienelavadora": ("Categórica binaria", "El hogar tiene lavadora (proxy de nivel socioeconómico)", "FAMI_TIENELAVADORA"),
    "fami_tieneautomovil": ("Categórica binaria", "La familia tiene automóvil (proxy de nivel socioeconómico)", "FAMI_TIENEAUTOMOVIL"),
    "fami_educacionpadre": ("Categórica ordinal", "Máximo nivel educativo del padre", "FAMI_EDUCACIONPADRE"),
    "fami_educacionmadre": ("Categórica ordinal", "Máximo nivel educativo de la madre", "FAMI_EDUCACIONMADRE"),
    "estu_valormatriculauniversidad": ("Categórica ordinal", "Rango del valor de la matrícula semestral", "ESTU_VALORMATRICULAUNIVERSIDAD"),
    "estu_pagomatriculabeca": ("Categórica binaria", "Paga la matrícula con beca", "ESTU_PAGOMATRICULABECA"),
    "estu_pagomatriculacredito": ("Categórica binaria", "Paga la matrícula con crédito", "ESTU_PAGOMATRICULACREDITO"),
    "estu_pagomatriculapadres": ("Categórica binaria", "Los padres pagan la matrícula", "ESTU_PAGOMATRICULAPADRES"),
    "estu_pagomatriculapropio": ("Categórica binaria", "Paga la matrícula con recursos propios", "ESTU_PAGOMATRICULAPROPIO"),
    "inst_origen": ("Categórica nominal", "Naturaleza jurídica de la institución (oficial / no oficial)", "INST_ORIGEN"),
    "inst_caracter_academico": ("Categórica nominal", "Carácter académico de la institución", "INST_CARACTER_ACADEMICO"),
    OBJETIVO: ("Binaria (objetivo)", "1 si puntaje_global < 150; 0 si >= 150. puntaje_global = promedio de los 5 módulos genéricos", "MOD_*_PUNT (5 módulos)"),
}


def diccionario_datos(df: pd.DataFrame, df_raw: pd.DataFrame | None = None) -> pd.DataFrame:
    """Diccionario de datos de las 17 predictoras y la variable objetivo."""
    filas = []
    for col, (tipo, desc, origen) in DESCRIPCIONES.items():
        s = df[col]
        if col == "edad":
            valores = f"{int(s.min())} a {int(s.max())} años (media {s.mean():.1f})"
        elif col == OBJETIVO:
            valores = f"0 = Satisfactorio ({(s == 0).mean() * 100:.1f}%), 1 = Riesgo ({(s == 1).mean() * 100:.1f}%)"
        else:
            vc = s.value_counts()
            valores = f"{len(vc)} categorías: " + "; ".join(vc.index[:6]) + ("; ..." if len(vc) > 6 else "")
        nulos = ""
        if df_raw is not None:
            fuente = origen.split(",")[0].strip()
            if fuente in df_raw.columns:
                nulos = int(df_raw[fuente].isna().sum())
        filas.append({"variable": col, "columna_origen": origen, "tipo": tipo,
                      "descripcion": desc, "valores": valores, "nulos_originales": nulos})
    return pd.DataFrame(filas)


def obtener_X_y(df: pd.DataFrame):
    """Devuelve (X, y) para el modelo SIN columnas con fuga de información."""
    fuga = [c for c in COLUMNAS_FUGA if c in df.columns]
    X = df.drop(columns=fuga + [OBJETIVO], errors="ignore")[PREDICTORAS]
    return X, df[OBJETIVO].astype(int)


# ---------------------------------------------------------------------------
# Pipeline de limpieza
# ---------------------------------------------------------------------------
def limpiar(df_raw: pd.DataFrame, log: LogLimpieza) -> pd.DataFrame:
    df = df_raw.copy()
    n0 = len(df)
    log.registrar("C0 Carga", "Lectura del CSV original", "todas", n0, n0, 0,
                  f"Archivo ICFES con {n0} filas y {df.shape[1]} columnas "
                  "(Ingeniería de Sistemas, periodos 2021-2, 2021-3 y 2022-2).")

    # --- C2. Duplicados -----------------------------------------------------
    n = len(df)
    dup_exactos = int(df.duplicated().sum())
    df = df.drop_duplicates()
    log.registrar("C2 Duplicados", "Eliminar filas duplicadas exactas", "todas",
                  n, len(df), dup_exactos,
                  "Una fila repetida sobrerrepresenta a un estudiante y sesga "
                  "las estimaciones.")
    n = len(df)
    dup_id = int(df.duplicated(subset=["ESTU_CONSECUTIVO"]).sum())
    df = df.drop_duplicates(subset=["ESTU_CONSECUTIVO"], keep="first")
    log.registrar("C2 Duplicados", "Eliminar duplicados por identificador",
                  "ESTU_CONSECUTIVO", n, len(df), dup_id,
                  "ESTU_CONSECUTIVO identifica de forma única cada evaluación; "
                  "se conserva la primera aparición.")

    # --- C3. Variable objetivo ---------------------------------------------
    n = len(df)
    for c in MODULOS_PUNTAJE:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    nulos_mod = int(df[MODULOS_PUNTAJE].isna().any(axis=1).sum())
    df = df.dropna(subset=MODULOS_PUNTAJE)
    log.registrar("C3 Objetivo", "Validar módulos genéricos sin nulos",
                  ", ".join(MODULOS_PUNTAJE), n, len(df), nulos_mod,
                  "Sin los 5 módulos no se puede construir la variable objetivo; "
                  "no se imputa la respuesta.")
    df["puntaje_global"] = df[MODULOS_PUNTAJE].mean(axis=1).round(2)
    df[OBJETIVO] = (df["puntaje_global"] < UMBRAL_RIESGO).astype(int)
    en_riesgo = int(df[OBJETIVO].sum())
    log.registrar("C3 Objetivo", "Crear puntaje_global y riesgo_bajo_desempeno",
                  "puntaje_global, riesgo_bajo_desempeno", len(df), len(df), en_riesgo,
                  f"puntaje_global = promedio de los 5 módulos (media "
                  f"{df['puntaje_global'].mean():.2f}). Riesgo = 1 si < {UMBRAL_RIESGO}: "
                  f"{en_riesgo} estudiantes ({en_riesgo / len(df) * 100:.1f}%).")

    # --- C4. Ingeniería de edad y validación de dominio ---------------------
    fecha_nac = pd.to_datetime(df["ESTU_FECHANACIMIENTO"].astype("string").str.strip(),
                               format="%d/%m/%Y", errors="coerce")
    anio_periodo = pd.to_numeric(df["PERIODO"].astype(str).str[:4], errors="coerce")
    df["edad"] = anio_periodo - fecha_nac.dt.year
    fechas_invalidas = int(fecha_nac.isna().sum())
    log.registrar("C4 Edad", "Calcular edad = año(PERIODO) - año(nacimiento)",
                  "edad", len(df), len(df), fechas_invalidas,
                  f"Variable continua derivada. Fechas no interpretables "
                  f"(DD/MM/YYYY): {fechas_invalidas}.")

    n = len(df)
    fuera = ~df["edad"].between(EDAD_MIN, EDAD_MAX)  # incluye NaN
    edades_anomalas = sorted(df.loc[fuera, "edad"].dropna().astype(int).tolist())
    df = df.loc[~fuera].copy()
    df["edad"] = df["edad"].astype(int)
    log.registrar("C4 Edad", f"Validación de dominio: conservar {EDAD_MIN}-{EDAD_MAX} años",
                  "edad", n, len(df), int(fuera.sum()),
                  f"Edades imposibles para un estudiante de pregrado "
                  f"(valores eliminados: {edades_anomalas}); son errores de "
                  "digitación en la fecha de nacimiento.")

    q1, q3 = df["edad"].quantile([0.25, 0.75])
    iqr = q3 - q1
    lim_inf, lim_sup = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    df["edad_atipico_iqr"] = (~df["edad"].between(lim_inf, lim_sup)).astype(int)
    n_atip = int(df["edad_atipico_iqr"].sum())
    log.registrar("C4 Edad", "Detección de atípicos IQR (marcar, no eliminar)",
                  "edad", len(df), len(df), n_atip,
                  f"Q1={q1:.0f}, Q3={q3:.0f}, IQR={iqr:.0f}; límites "
                  f"[{lim_inf:.1f}, {lim_sup:.1f}]. Son edades válidas (estudiantes "
                  "que trabajan o retoman estudios), un perfil clave para el "
                  "riesgo; se conservan y se marcan en edad_atipico_iqr.")

    # --- C5. Selección de variables (anti-fuga) -----------------------------
    n_cols = df.shape[1]
    conservar = (AUXILIARES_RAW + INFORMATIVAS_RAW + PREDICTORAS_CATEGORICAS_RAW
                 + ["edad", "edad_atipico_iqr", "puntaje_global", OBJETIVO])
    df = df[conservar].copy()
    log.registrar("C5 Selección", "Seleccionar 17 predictoras + objetivo + informativas",
                  "; ".join(COLUMNAS_MOD), len(df), len(df), n_cols - df.shape[1],
                  "Se descartan las 7 columnas MOD_* (fuga de información: son "
                  "el examen mismo) y columnas administrativas o de alta "
                  "cardinalidad. puntaje_global se conserva sólo para EDA y se "
                  "excluye del modelo con obtener_X_y().")

    # --- C6. Normalización de nombres a snake_case --------------------------
    df.columns = [a_snake_case(c) for c in df.columns]
    log.registrar("C6 Nombres", "Renombrar columnas a snake_case", "todas",
                  len(df), len(df), 0,
                  "Convención homogénea (minúsculas, sin tildes) para el código "
                  "de modelado y la app.")

    # --- C7. Unificación de categorías --------------------------------------
    for col in PREDICTORAS_CATEGORICAS + ["inst_nombre_institucion", "estu_depto_reside"]:
        antes = df[col].copy()
        df[col] = _normalizar_texto(df[col])
        cambios = int(((antes.astype("string") != df[col]) & antes.notna()
                       & df[col].notna()).sum())
        if cambios:
            log.registrar("C7 Categorías", "Recortar espacios", col,
                          len(df), len(df), cambios, "Evita categorías duplicadas por espacios.")

    binarias = ["fami_tienecomputador", "fami_tieneinternet", "fami_tienelavadora",
                "fami_tieneautomovil", "estu_pagomatriculabeca",
                "estu_pagomatriculacredito", "estu_pagomatriculapadres",
                "estu_pagomatriculapropio"]
    for col in binarias:
        antes = df[col].copy()
        df[col] = _unificar_si_no(df[col])
        cambios = int(((antes != df[col]) & antes.notna()).sum())
        log.registrar("C7 Categorías", "Unificar Si/No", col, len(df), len(df), cambios,
                      "Variantes (Sí/si/S) se llevan a Si/No.")

    col = "estu_horassemanatrabaja"
    cambios = int((df[col] == "0").sum())
    df[col] = df[col].replace({"0": "No trabaja"})
    log.registrar("C7 Categorías", "Recodificar '0' como 'No trabaja'", col,
                  len(df), len(df), cambios,
                  "El código '0' significa 0 horas; se etiqueta para que sea legible.")

    col = "estu_genero"
    df[col] = df[col].str.upper().replace({"MASCULINO": "M", "FEMENINO": "F"})

    for col in ["fami_educacionpadre", "fami_educacionmadre"]:
        cambios = int(df[col].isin(["No sabe", "No Aplica", "No aplica"]).sum())
        df[col] = df[col].replace({"No sabe": "No sabe / No aplica",
                                   "No Aplica": "No sabe / No aplica",
                                   "No aplica": "No sabe / No aplica"})
        log.registrar("C7 Categorías", "Agrupar 'No sabe' y 'No Aplica'", col,
                      len(df), len(df), cambios,
                      "Ambas indican que no se conoce el nivel educativo; se "
                      "unifican para evitar categorías pequeñas redundantes.")

    # --- C8. Tratamiento de nulos -------------------------------------------
    # (a) 37 filas sin información de matrícula en las 5 variables a la vez.
    cols_matricula = ["estu_valormatriculauniversidad", "estu_pagomatriculabeca",
                      "estu_pagomatriculacredito", "estu_pagomatriculapadres",
                      "estu_pagomatriculapropio"]
    n = len(df)
    sin_matricula = df[cols_matricula].isna().all(axis=1)
    df = df.loc[~sin_matricula].copy()
    log.registrar("C8 Nulos", "Eliminar filas sin ningún dato de matrícula",
                  ", ".join(cols_matricula), n, len(df), int(sin_matricula.sum()),
                  "Las mismas filas carecen de las 5 variables de financiación a "
                  "la vez (< 0.5% del total); imputar 5 campos simultáneos "
                  "inventaría un perfil. La pérdida es despreciable.")

    # (b) Resto de nulos: regla según porcentaje.
    for col in PREDICTORAS_CATEGORICAS:
        nulos = int(df[col].isna().sum())
        if nulos == 0:
            continue
        pct = nulos / len(df) * 100
        if col in ["fami_educacionpadre", "fami_educacionmadre"]:
            df[col] = df[col].fillna("No sabe / No aplica")
            accion = "Imputar con 'No sabe / No aplica'"
            just = (f"{pct:.2f}% nulos. La ausencia de respuesta equivale "
                    "semánticamente a desconocer el nivel educativo.")
        elif pct < 1:
            moda = df[col].mode().iloc[0]
            df[col] = df[col].fillna(moda)
            accion = f"Imputar con la moda ('{moda}')"
            just = (f"{pct:.2f}% nulos (< 1%): la moda no altera la distribución "
                    "de forma apreciable.")
        else:
            df[col] = df[col].fillna(CAT_SIN_INFO)
            accion = f"Imputar con categoría '{CAT_SIN_INFO}'"
            just = (f"{pct:.2f}% nulos (>= 1%): imputar la moda sesgaría la "
                    "variable (p. ej. 'No' en automóvil). La no respuesta puede "
                    "no ser aleatoria (MNAR), así que se conserva como categoría "
                    "propia y el modelo estima su efecto.")
        log.registrar("C8 Nulos", accion, col, len(df), len(df), nulos, just)

    # --- C9. Tipos de datos -------------------------------------------------
    df["periodo"] = df["periodo"].astype(int)
    df["edad"] = df["edad"].astype(int)
    df["edad_atipico_iqr"] = df["edad_atipico_iqr"].astype(int)
    df[OBJETIVO] = df[OBJETIVO].astype(int)
    df["es_unipamplona"] = df["inst_nombre_institucion"].str.contains(
        "PAMPLONA", case=False, na=False).astype(int)
    for col in PREDICTORAS_CATEGORICAS + ["inst_nombre_institucion", "estu_depto_reside"]:
        df[col] = df[col].astype(str)
    df = df.drop(columns=["estu_fechanacimiento"])
    log.registrar("C9 Tipos", "Ajustar tipos y crear es_unipamplona",
                  "periodo, edad, riesgo_bajo_desempeno, categóricas",
                  len(df), len(df), int(df["es_unipamplona"].sum()),
                  "Enteros para numéricas/objetivo y texto para categóricas. "
                  "es_unipamplona (informativa) marca a los estudiantes de la "
                  "Universidad de Pamplona para el análisis institucional. Se "
                  "elimina la fecha de nacimiento ya transformada en edad.")

    orden = (["estu_consecutivo"] + INFORMATIVAS + PREDICTORAS
             + ["edad_atipico_iqr", "puntaje_global", OBJETIVO])
    df = df[orden].reset_index(drop=True)
    log.registrar("C10 Exportación", "Dataset final", "todas", n0, len(df),
                  n0 - len(df),
                  f"Se conservan {len(df)} de {n0} filas "
                  f"({len(df) / n0 * 100:.2f}%) y {df.shape[1]} columnas.")
    return df


def main() -> pd.DataFrame:
    if not RUTA_RAW.exists():
        sys.exit(f"No se encontró {RUTA_RAW}. Copie el CSV del ICFES en data/raw/.")
    DIR_PROCESSED.mkdir(parents=True, exist_ok=True)

    df_raw = pd.read_csv(RUTA_RAW, low_memory=False)
    perfil_antes = perfil_calidad(df_raw, "PERFIL DE CALIDAD - ANTES DE LIMPIAR")
    perfil_antes.to_csv(DIR_PROCESSED / "perfil_calidad_antes.csv", index=False,
                        encoding="utf-8")

    print("\n" + "=" * 78 + "\n LIMPIEZA\n" + "=" * 78)
    log = LogLimpieza()
    df = limpiar(df_raw, log)

    perfil_despues = perfil_calidad(df, "PERFIL DE CALIDAD - DESPUÉS DE LIMPIAR")
    perfil_despues.to_csv(DIR_PROCESSED / "perfil_calidad_despues.csv", index=False,
                          encoding="utf-8")

    desc = estadistica_descriptiva(df, ["edad", "puntaje_global"])
    desc.to_csv(DIR_PROCESSED / "estadistica_descriptiva.csv", index=False,
                encoding="utf-8")
    print("\n" + "=" * 78 + "\n ESTADÍSTICA DESCRIPTIVA (numéricas)\n" + "=" * 78)
    print(desc.set_index("variable").T.to_string())

    freq = frecuencias_categoricas(df, PREDICTORAS_CATEGORICAS)
    freq.to_csv(DIR_PROCESSED / "frecuencias_categoricas.csv", index=False,
                encoding="utf-8")
    print("\n Distribución de la variable objetivo:")
    dist = df[OBJETIVO].value_counts().sort_index()
    for k, v in dist.items():
        etiqueta = "Riesgo (1)" if k == 1 else "Satisfactorio (0)"
        print(f"   {etiqueta:<18} {v:>6,}  ({v / len(df) * 100:.2f}%)")

    log_df = log.a_dataframe()
    log_df.to_csv(RUTA_LOG, index=False, encoding="utf-8")
    df.to_csv(RUTA_LIMPIO, index=False, encoding="utf-8")

    X, y = obtener_X_y(df)
    assert not set(COLUMNAS_FUGA) & set(X.columns), "Fuga de información detectada"
    assert X.shape[1] == 17 and X.isna().sum().sum() == 0

    print("\n" + "=" * 78)
    print(f" Exportado: {RUTA_LIMPIO.relative_to(RAIZ)}  {df.shape}")
    print(f" Exportado: {RUTA_LOG.relative_to(RAIZ)}  ({len(log_df)} pasos)")
    print(f" Matriz para el modelo (sin fuga): X={X.shape}, y={y.shape}")
    print("=" * 78)
    return df


if __name__ == "__main__":
    main()
