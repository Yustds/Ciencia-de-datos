# -*- coding: utf-8 -*-
"""
Genera Manual_Completo_Proyecto_y_Pagina_Web.docx en la raíz del proyecto:
explicación desde cero de las carpetas, los datos, las librerías, la app (app.py)
y la función predecir(). Lee requirements.txt y el log de limpieza reales.

    pip install python-docx
    python scripts/generar_manual_proyecto.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from word_utils import (cita, codigo, nuevo_documento, parrafo, portada,  # noqa: E402
                        salto, tabla, vinetas)

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "Manual_Completo_Proyecto_y_Pagina_Web.docx"

# Qué hace cada librería y por qué se eligió (las versiones se leen de requirements.txt)
LIBRERIAS = {
    "numpy": ("Hace cálculos con arreglos de números muy rápido (vectores y matrices).",
              "Es la base de pandas, scikit-learn y matplotlib; no hay alternativa real en Python. "
              "En la app calcula el valor esperado del simulador."),
    "pandas": ("Maneja tablas (DataFrames): leer el CSV, filtrar, agrupar, contar nulos y exportar.",
               "Es el estándar para datos tabulares. Polars es más rápido, pero para 10.018 filas no hace falta "
               "y pandas es lo que se enseña y se integra con todo lo demás."),
    "scipy": ("Pruebas estadísticas: chi-cuadrado, t de Welch, Mann-Whitney, Shapiro y asimetría.",
              "Trae las pruebas inferenciales listas y probadas; hacerlas a mano sería propenso a errores."),
    "scikit-learn": ("Construye el modelo: Pipeline, StandardScaler, OneHotEncoder, LogisticRegression, "
                     "métricas, partición 80/20 y validación cruzada.",
                     "Es la librería de machine learning más usada y su Pipeline evita la fuga de información "
                     "en el preprocesamiento. TensorFlow o PyTorch son para redes neuronales, que aquí no se usan."),
    "statsmodels": ("Ajusta la regresión logística «estadística» (Logit) con p-valores e intervalos de "
                    "confianza, y calcula el VIF.",
                    "scikit-learn no entrega p-valores ni intervalos; statsmodels sí, y los necesitaba para los "
                    "Odds Ratios con IC 95 %."),
    "matplotlib": ("Dibuja las gráficas y las guarda como PNG a 300 DPI en reports/figures/.",
                   "Es la librería base de gráficos en Python y da control total del diseño para un documento."),
    "seaborn": ("Simplifica gráficos estadísticos (mapas de calor, violines, boxplots) encima de matplotlib.",
                "Ahorra mucho código frente a matplotlib puro y da un estilo limpio por defecto."),
    "joblib": ("Guarda el modelo entrenado en un archivo (.joblib) y lo vuelve a cargar.",
               "Es la forma recomendada por scikit-learn para guardar modelos con arreglos grandes; pickle "
               "funciona pero es menos eficiente."),
    "streamlit": ("Convierte un script de Python en una página web interactiva (la app de 4 pestañas).",
                  "Permite hacer la app sin saber HTML, CSS ni JavaScript. Flask o Django exigirían construir el "
                  "frontend aparte; Dash es más verboso."),
    "altair": ("Dibuja las gráficas interactivas de la app (barras con tooltip al pasar el mouse).",
               "Streamlit lo trae integrado y produce gráficos interactivos con poco código; Plotly también "
               "serviría, pero sería otra dependencia pesada."),
    "jupyter": ("Abre y ejecuta el cuaderno notebook_proyecto_final.ipynb en el navegador.",
                "Es el formato estándar de cuadernos y el mismo que usa Google Colab."),
    "markdown": ("Convierte el documento técnico escrito en Markdown a HTML.",
                 "Es la librería de referencia en Python para Markdown, con extensiones de tablas."),
    "weasyprint": ("Convierte ese HTML en el PDF con formato APA 7 (márgenes, numeración, índices).",
                   "Soporta CSS de impresión (márgenes, números de página, saltos), algo que xhtml2pdf maneja "
                   "mal; reportlab obligaría a maquetar cada línea a mano."),
    "python-pptx": ("Genera la presentación .pptx de 12 diapositivas.",
                    "Es la única librería madura en Python para crear PowerPoint sin tener Office instalado."),
}


def leer_requirements() -> list[tuple[str, str]]:
    pares = []
    for linea in (RAIZ / "requirements.txt").read_text(encoding="utf-8").splitlines():
        m = re.match(r"^([A-Za-z0-9_.\-]+)==([^\s#]+)", linea.strip())
        if m:
            pares.append((m.group(1), m.group(2)))
    return pares


def main() -> None:
    log = pd.read_csv(RAIZ / "data" / "processed" / "log_limpieza.csv")
    reqs = leer_requirements()
    doc = nuevo_documento()
    portada(doc, "Manual completo del proyecto y de la página web",
            "Unipamplona SaberPro Analytics explicado desde cero",
            ["Juan Diego Sepúlveda Pallares", "Ciencia de Datos · Proyecto final",
             "Villa del Rosario, Norte de Santander · Diciembre de 2026"])

    # ------------------------------------------------------------------ 0
    doc.add_heading("Antes de empezar: el proyecto en una página", level=1)
    parrafo(doc, "Este manual explica el proyecto como si nunca lo hubiera visto. No asume que sepa qué es un "
                 "DataFrame, un modelo o Streamlit. Todo lo que dice sale de los archivos reales del repositorio: "
                 "los nombres de funciones, variables y versiones son exactamente los del código.")
    parrafo(doc, "**La idea en tres frases.** Tomé los resultados oficiales de Saber Pro de 10.018 estudiantes de "
                 "Ingeniería de Sistemas de todo Colombia. Con 17 datos que se conocen antes del examen (edad, "
                 "estrato, trabajo, computador, cómo paga la matrícula, etc.) entrené un modelo que calcula la "
                 "probabilidad de que un estudiante saque menos de 150 puntos. Luego puse ese modelo en una página "
                 "web para que el Director del Programa pueda diagnosticar estudiantes y simular apoyos.")
    parrafo(doc, "**El recorrido de los datos**, de principio a fin:")
    codigo(doc, "data/raw/saber_pro_raw.csv          (10.018 filas x 57 columnas, del ICFES)\n"
                "        |  python src/preprocesamiento.py   -> limpia y crea la variable objetivo\n"
                "data/processed/saber_pro_limpio.csv  (9.978 filas x 25 columnas)\n"
                "        |  python src/analisis_estadistico.py -> 15 gráficas y pruebas estadísticas\n"
                "        |  python src/modelo.py             -> entrena y guarda el modelo\n"
                "models/modelo_riesgo_saberpro.joblib\n"
                "        |  python src/prescriptivo.py       -> escenarios, umbral y KPIs\n"
                "reports/tablas/*.csv + reports/figures/*.png\n"
                "        |  streamlit run app.py             -> página web de 4 pestañas")

    # ------------------------------------------------------------------ 1
    doc.add_heading("1. Mapa completo del proyecto", level=1)
    parrafo(doc, "Piense en el proyecto como una cocina: `data/` es la despensa (ingredientes), `src/` son las "
                 "recetas, `models/` es el plato ya preparado y guardado en la nevera, `reports/` es lo que se "
                 "presenta al cliente y `app.py` es el mesero que atiende al usuario.")
    tabla(doc, ["Carpeta o archivo", "Qué es, en palabras simples"], [
        ["`data/raw/saber_pro_raw.csv`", "El archivo original del ICFES, sin tocar. Nunca se modifica: si algo sale "
                                         "mal, se puede repetir todo desde aquí."],
        ["`data/processed/`", "Lo que produce la limpieza: `saber_pro_limpio.csv` (datos listos), `log_limpieza.csv` "
                              "(los 33 pasos de limpieza con su justificación), los perfiles de calidad antes y "
                              "después, la estadística descriptiva y las frecuencias por categoría."],
        ["`models/modelo_riesgo_saberpro.joblib`", "El modelo ya entrenado, guardado en un archivo. La app lo carga "
                                                    "en vez de entrenar de nuevo cada vez."],
        ["`src/preprocesamiento.py`", "Sección C. Lee el CSV crudo, revisa la calidad, limpia, calcula "
                                      "`puntaje_global`, `riesgo_bajo_desempeno` y `edad`, y exporta todo."],
        ["`src/analisis_estadistico.py`", "Sección D. Hace las 15 gráficas del análisis exploratorio, las pruebas "
                                          "chi-cuadrado y de edad, y escribe los 5 hallazgos."],
        ["`src/modelo.py`", "Sección E. Revisa el VIF, entrena el pipeline de regresión logística, lo evalúa, calcula "
                            "los Odds Ratios, guarda el modelo y define la función `predecir()`."],
        ["`src/prescriptivo.py`", "Sección F. Simula escenarios («¿qué pasaría si...?»), prueba umbrales de 0,30 a "
                                  "0,70, arma la matriz impacto-esfuerzo, los KPIs y verifica los criterios de éxito."],
        ["`app.py`", "Sección G. La página web en Streamlit con 4 pestañas."],
        ["`notebook_proyecto_final.ipynb`", "El cuaderno con las Secciones A a G en orden: texto explicativo, código "
                                            "que llama a los scripts de `src/` y los resultados ya ejecutados. Sirve "
                                            "en Jupyter y en Google Colab."],
        ["`reports/figures/`", "Las 20 gráficas en PNG a 300 DPI (01 a 15 del análisis, 16 a 18 del modelo, 19 y 20 "
                               "del prescriptivo)."],
        ["`reports/tablas/`", "Los resultados en CSV: pruebas chi-cuadrado, métricas, validación cruzada, Odds Ratios, "
                              "VIF, escenarios, sensibilidad del umbral, KPIs y matriz impacto-esfuerzo. La app lee "
                              "varias de estas tablas."],
        ["`reports/Documento_Tecnico_APA7.md` y `.pdf`", "El documento técnico (fuente en Markdown y PDF APA 7)."],
        ["`reports/Sustentacion_SaberPro_Unipamplona.pptx`", "La presentación de 12 diapositivas."],
        ["`scripts/`", "Generadores de entregables: PDF, PowerPoint, ZIP y estos documentos Word."],
        ["`requirements.txt`", "La lista de librerías con su versión exacta, para instalar todo con un comando."],
        ["`.streamlit/config.toml`", "Configuración visual de la app (color principal azul #257de0)."],
    ], anchos=[5.5, 10.5])

    # ------------------------------------------------------------------ 2
    doc.add_heading("2. De dónde salieron los datos y qué se les hizo", level=1)
    doc.add_heading("2.1 La fuente", level=2)
    parrafo(doc, "Los datos son del **Instituto Colombiano para la Evaluación de la Educación (ICFES)**, publicados "
                 "en el Portal de Datos Abiertos de Colombia (https://www.datos.gov.co) bajo la **Licencia Abierta de "
                 "Datos Públicos de Colombia**, que permite usarlos y redistribuirlos citando al ICFES. El conjunto es "
                 "el de resultados Saber Pro (competencias genéricas).")
    parrafo(doc, "En el portal, el procedimiento es buscar el conjunto de resultados Saber Pro del ICFES, aplicar "
                 "filtros (núcleo *Ingeniería de Sistemas, Telemática y Afines*, metodología presencial y los periodos "
                 "2021-2, 2021-3 y 2022-2) y exportar el resultado como CSV. Ese archivo es "
                 "`data/raw/saber_pro_raw.csv`, con **10.018 filas y 57 columnas**. Ya viene incluido en el "
                 "repositorio, así que nadie necesita descargarlo de nuevo para reproducir el proyecto.")
    doc.add_heading("2.2 Cómo se calculó puntaje_global y por qué el corte en 150", level=2)
    parrafo(doc, "El archivo trae cinco puntajes de módulos, en una escala de 0 a 300: razonamiento cuantitativo, "
                 "lectura crítica, competencias ciudadanas, inglés y comunicación escrita (las columnas de la lista "
                 "`MODULOS_PUNTAJE`). En la función `limpiar()` se calcula:")
    codigo(doc, 'df["puntaje_global"] = df[MODULOS_PUNTAJE].mean(axis=1).round(2)\n'
                'df["riesgo_bajo_desempeno"] = (df["puntaje_global"] < 150).astype(int)   # UMBRAL_RIESGO = 150')
    parrafo(doc, "Es decir, el puntaje global es el promedio simple de los cinco módulos, y la variable objetivo vale "
                 "1 (en riesgo) si ese promedio es menor a 150, y 0 si es 150 o más. El corte de 150 venía en la "
                 "especificación del proyecto, y encaja con los datos: la media nacional es 151,1 puntos, así que 150 "
                 "separa a quienes quedan por debajo del promedio y deja las clases casi balanceadas (47,9 % en "
                 "riesgo tras la limpieza). No es un corte oficial del ICFES; el documento técnico lo reconoce como "
                 "limitación.")
    doc.add_heading("2.3 La regla anti-fuga", level=2)
    parrafo(doc, "Las 7 columnas `MOD_*` (cinco puntajes y dos niveles de desempeño) **son el examen mismo**. Si el "
                 "modelo las viera, «adivinaría» perfecto, pero sería trampa: en la vida real esos datos no existen "
                 "antes del examen. Por eso el paso C5 las elimina y la función `obtener_X_y()` quita también "
                 "`puntaje_global` antes de entrenar. Al final de `main()` hay un `assert` que detiene el programa si "
                 "alguna columna con fuga se cuela en `X`.")
    doc.add_heading("2.4 Los 33 pasos de limpieza (log_limpieza.csv)", level=2)
    parrafo(doc, "Cada transformación se registra con la clase `LogLimpieza`: cuántas filas había antes, cuántas "
                 "después, cuántos registros se afectaron y por qué. Este es el resumen real del archivo:")
    filas = []
    for _, r in log.iterrows():
        filas.append([str(r["paso"]), r["etapa"], r["accion"], f"{r['filas_antes']:,}".replace(",", "."),
                      f"{r['filas_despues']:,}".replace(",", "."), str(r["registros_afectados"])])
    tabla(doc, ["Paso", "Etapa", "Acción", "Antes", "Después", "Afectados"], filas,
          anchos=[1.1, 2.8, 7.2, 1.7, 1.7, 1.7], tam=8.5)
    doc.add_heading("2.5 Las decisiones importantes, explicadas", level=2)
    vinetas(doc, [
        "**Duplicados:** se buscaron filas repetidas y `ESTU_CONSECUTIVO` repetidos. Había 0.",
        "**Edad:** el archivo no trae la edad, trae la fecha de nacimiento. Se calculó como año del periodo menos "
        "año de nacimiento. Se fijó un dominio razonable de 17 a 70 años (`EDAD_MIN`, `EDAD_MAX`) y se eliminaron "
        "**3 edades imposibles: 0, 1 y 92 años**, que son errores de digitación en la fecha.",
        "**Los 668 atípicos IQR:** el método IQR toma el cuartil 1 (Q1 = 22 años) y el cuartil 3 (Q3 = 27 años); "
        "IQR = 27 − 22 = 5. Todo lo que esté por fuera de Q1 − 1,5·IQR = 14,5 y Q3 + 1,5·IQR = 34,5 se considera "
        "atípico. Salieron **668 estudiantes de 35 años o más** (667 en el dataset final, porque uno estaba entre las 37 filas sin datos de matrícula que se eliminaron después). **No se eliminaron**: son edades reales "
        "(personas que trabajan o retomaron sus estudios), justo el perfil que interesa para el riesgo. Solo se "
        "marcaron en la columna `edad_atipico_iqr`.",
        "**Horas de trabajo:** el ICFES publica el valor \"0\" para quien trabaja cero horas; se recodificó como "
        "\"No trabaja\" (1.344 registros).",
        "**Educación de los padres:** \"No sabe\" y \"No Aplica\" se unificaron en \"No sabe / No aplica\".",
        "**Nulos en matrícula:** 37 filas no tenían **ninguno** de los 5 datos de matrícula. Imputar cinco campos a "
        "la vez sería inventar un estudiante, así que se eliminaron (entre ellas estaban los 25 registros de "
        "2021-3, por eso ese periodo no aparece en el dataset limpio).",
        "**Resto de nulos:** si una variable tenía menos de 1 % de nulos se rellenó con la moda; si tenía 1 % o "
        "más (estrato 2,0 %, horas 2,5 %, computador 3,7 %, internet 2,0 %, lavadora 4,0 %, automóvil 4,6 %) se "
        "creó la categoría \"Sin información\", porque quien no responde puede ser distinto de quien responde. "
        "En educación de los padres, el nulo pasó a \"No sabe / No aplica\".",
        "**Resultado:** 9.978 de 10.018 filas (99,60 %) y 25 columnas; 65 estudiantes de la Universidad de "
        "Pamplona, marcados en `es_unipamplona`.",
    ])
    doc.add_heading("2.6 Las 17 variables predictoras", level=2)
    parrafo(doc, "`PREDICTORAS` = `edad` (numérica) + 16 categóricas (`PREDICTORAS_CATEGORICAS`): "
                 "`estu_genero`, `fami_estratovivienda`, `estu_horassemanatrabaja`, `fami_tienecomputador`, "
                 "`fami_tieneinternet`, `fami_tienelavadora`, `fami_tieneautomovil`, `fami_educacionpadre`, "
                 "`fami_educacionmadre`, `estu_valormatriculauniversidad`, `estu_pagomatriculabeca`, "
                 "`estu_pagomatriculacredito`, `estu_pagomatriculapadres`, `estu_pagomatriculapropio`, "
                 "`inst_origen` e `inst_caracter_academico`. Todas se conocen antes del examen.")
    salto(doc)

    # ------------------------------------------------------------------ 3
    doc.add_heading("3. Radiografía de librerías y versiones", level=1)
    parrafo(doc, "Una librería es código que otra persona ya escribió y probó, y que uno reutiliza. "
                 "`requirements.txt` fija la **versión exacta** de cada una (con `==`) para que el proyecto dé los "
                 "mismos resultados en cualquier computador. Se instalan todas con:")
    codigo(doc, "pip install -r requirements.txt")
    filas = []
    for nombre, version in reqs:
        que, por_que = LIBRERIAS.get(nombre, ("", ""))
        filas.append([f"**{nombre}**", version, que, por_que])
    tabla(doc, ["Librería", "Versión", "Qué hace", "Por qué esta y no otra"], filas,
          anchos=[2.5, 1.7, 5.6, 6.2], tam=8.5)
    parrafo(doc, "Las versiones se probaron con Python 3.13. Un detalle real del proyecto: con statsmodels 0.14.4 y la "
                 "scipy nueva aparecía un error de importación (`_lazywhere`), por eso se fijó statsmodels 0.14.5. Así "
                 "se ve por qué importa fijar versiones.")

    # ------------------------------------------------------------------ 4
    doc.add_heading("4. Cómo se construyó y cómo funciona la página web (app.py)", level=1)
    doc.add_heading("4.1 Qué es Streamlit", level=2)
    parrafo(doc, "Streamlit es una librería que convierte un script de Python en una página web. En vez de escribir "
                 "HTML, uno escribe funciones como `st.title()`, `st.slider()` o `st.metric()`, y Streamlit dibuja "
                 "el elemento en el navegador. Se ejecuta con:")
    codigo(doc, "streamlit run app.py      # abre http://localhost:8501")
    parrafo(doc, "**La regla de oro de Streamlit:** cada vez que el usuario toca algo (mueve un slider, cambia un "
                 "selectbox, pulsa un botón), **el script entero se vuelve a ejecutar de arriba a abajo**. El widget "
                 "devuelve su nuevo valor como si fuera una variable normal. Por ejemplo, en la barra lateral:")
    codigo(doc, 'umbral = st.slider("Umbral de alerta (probabilidad)", 0.30, 0.70, UMBRAL_OPERATIVO, 0.05)')
    parrafo(doc, "La primera vez, `umbral` vale 0,40 (`UMBRAL_OPERATIVO`, importado de `src/modelo.py`). Si el usuario "
                 "lo mueve a 0,50, todo el script se repite y `umbral` vale 0,50 en todas las pestañas.")
    doc.add_heading("4.2 Cómo se organiza app.py", level=2)
    vinetas(doc, [
        "**Importaciones:** añade la carpeta `src/` al camino de Python (`sys.path.insert`) para poder importar "
        "`predecir`, `RUTA_MODELO`, `UMBRAL_ALTO`, `UMBRAL_OPERATIVO` desde `modelo.py` y `OBJETIVO`, "
        "`PREDICTORAS`, `PREDICTORAS_CATEGORICAS`, `RUTA_LIMPIO`, `obtener_X_y` desde `preprocesamiento.py`. "
        "Así la app reutiliza el mismo código del análisis y no lo duplica.",
        "**Configuración visual:** `st.set_page_config(layout=\"wide\")` y un bloque de CSS con `st.markdown(..., "
        "unsafe_allow_html=True)` para las tarjetas de alerta (clases `.alto`, `.medio`, `.bajo`).",
        "**Diccionarios de apoyo:** `ETIQUETAS` traduce nombres técnicos a texto legible (por ejemplo, "
        "`fami_tienecomputador` → «¿Tiene computador en casa?») y `ORDEN` define el orden lógico de las categorías "
        "(Estrato 1 a 6, horas de trabajo de menor a mayor, etc.).",
        "**Funciones auxiliares:** `num()` escribe números con coma decimal; `opciones()` devuelve las categorías "
        "de una columna en orden; `figura()` muestra un PNG de `reports/figures/` o un aviso si no existe.",
        "**Carga de datos y modelo**, con caché (sección 4.3).",
        "**Encabezado, barra lateral y las 4 pestañas** con `st.tabs([...])`.",
    ])
    doc.add_heading("4.3 Cómo la página carga el modelo y los datos (caché)", level=2)
    parrafo(doc, "Como el script se repite en cada clic, leer el CSV y el modelo cada vez sería lento. Para eso están "
                 "los decoradores de caché, que guardan el resultado la primera vez y lo reutilizan:")
    codigo(doc, '@st.cache_data(show_spinner=False)\n'
                'def cargar_datos() -> pd.DataFrame:\n'
                '    return pd.read_csv(RUTA_LIMPIO, dtype={c: str for c in PREDICTORAS_CATEGORICAS})\n\n'
                '@st.cache_resource(show_spinner="Cargando el modelo...")\n'
                'def cargar_modelo():\n'
                '    try:\n'
                '        return joblib.load(RUTA_MODELO)\n'
                '    except Exception:   # versión de scikit-learn distinta o archivo ausente: reentrenar\n'
                '        import modelo as mod\n'
                '        mod.main()\n'
                '        return joblib.load(RUTA_MODELO)')
    vinetas(doc, [
        "`@st.cache_data` es para **datos** (tablas, resultados). Streamlit guarda una copia y, si se vuelve a llamar "
        "con los mismos argumentos, devuelve la copia sin leer el disco. Se usa en `cargar_datos()`, `leer_tabla()` "
        "(lee los CSV de `reports/tablas/`) y `probabilidades()`.",
        "`@st.cache_resource` es para **recursos** que se comparten tal cual, como el modelo. Se carga una sola vez "
        "con `joblib.load(RUTA_MODELO)` desde `models/modelo_riesgo_saberpro.joblib` y todos los usuarios usan el "
        "mismo objeto.",
        "El `try/except` es un seguro: si el archivo del modelo no abre (por ejemplo, otra versión de "
        "scikit-learn), la app llama a `modelo.main()`, reentrena y guarda un modelo nuevo.",
        "En `probabilidades(_modelo, X)`, el guion bajo en `_modelo` le dice a Streamlit que no intente «hashear» el "
        "modelo para la caché (no puede); solo usa `X` como llave.",
    ])
    parrafo(doc, "Justo después, la app prepara todo lo que usan las pestañas:")
    codigo(doc, 'df = cargar_datos()                       # 9.978 estudiantes\n'
                'modelo = cargar_modelo()                  # el Pipeline entrenado\n'
                'X_all, y_all = obtener_X_y(df)            # 17 predictoras y la variable objetivo\n'
                'prob_all = probabilidades(modelo, X_all)  # probabilidad de riesgo de cada estudiante\n'
                'es_up = (df["es_unipamplona"] == 1).to_numpy()   # máscara de los 65 de Unipamplona')

    doc.add_heading("4.4 La barra lateral", level=2)
    parrafo(doc, "Tiene el slider del umbral (0,30 a 0,70, de 0,05 en 0,05, por defecto 0,40) y explica los niveles: "
                 "**Alto** desde max(0,65; umbral), **Medio** desde el umbral y **Bajo** por debajo. También recuerda "
                 "la fuente de datos y que las alertas no deben usarse para excluir estudiantes.")

    doc.add_heading("4.5 Pestaña 1 · Panorama descriptivo", level=2)
    vinetas(doc, [
        "**Qué ve el usuario:** cinco tarjetas `st.metric`: estudiantes analizados (9.978), riesgo nacional, riesgo "
        "de Unipamplona (con la diferencia en puntos porcentuales frente al país), puntaje global promedio y edad "
        "mediana.",
        "**Controles:** un `st.selectbox` para elegir la variable (por defecto el estrato), un `st.radio` para la "
        "población (Nacional o Unipamplona) y un `st.multiselect` para los periodos.",
        "**Qué pasa por detrás:** filtra `df` por periodo y población, y agrupa: "
        "`sub.groupby(variable)[OBJETIVO].agg([\"mean\", \"size\"])`. La media de una columna de ceros y unos es "
        "exactamente la tasa de riesgo. Se multiplica por 100 para mostrarla en porcentaje.",
        "**Cómo dibuja:** con Altair (`alt.Chart(t).mark_bar(...)`), barras horizontales naranjas con tooltip (al "
        "pasar el mouse se ve categoría, % y número de estudiantes), más una línea punteada `mark_rule` con la tasa "
        "de la población filtrada.",
        "**Abajo:** un `st.selectbox` para ver las gráficas PNG del análisis estadístico y un expander con los 5 "
        "hallazgos leídos de `reports/hallazgos_principales.md`.",
    ])

    doc.add_heading("4.6 Pestaña 2 · Modelo y factores de riesgo", level=2)
    vinetas(doc, [
        "**Qué ve el usuario:** cinco tarjetas: ROC-AUC de prueba (0,743, con la mejora frente a la línea base), "
        "recall, precision y F1 al umbral elegido, y el AUC de la validación cruzada (0,730 ± 0,005).",
        "**De dónde salen los números:** no recalcula el modelo; lee con `leer_tabla()` los CSV que generó "
        "`src/modelo.py` y `src/prescriptivo.py`: `metricas_modelo.csv`, `validacion_cruzada.csv` y "
        "`sensibilidad_umbral.csv`. Para el umbral del slider busca la fila más cercana: "
        "`(sens[\"umbral\"] - umbral).abs().idxmin()`.",
        "**Criterios de éxito:** compara el AUC con 0,72 y el recall con 0,70 y muestra ✅ o ❌.",
        "**Gráficas:** matriz de confusión y curva ROC (PNG), y una gráfica Altair de precision, recall y F1 según el "
        "umbral, con una línea punteada en el umbral actual.",
        "**Tabla de Odds Ratios:** lee `odds_ratios.csv`, traduce cada término (por ejemplo "
        "`fami_tienecomputador=No`) con `ETIQUETAS`, y escribe la lectura: si OR > 1, «Odds de riesgo x2.31»; si "
        "OR < 1, «Odds de riesgo −X %». Un `st.toggle` permite ver solo los significativos (p < 0,05).",
    ])

    doc.add_heading("4.7 Pestaña 3 · Diagnóstico individual", level=2)
    vinetas(doc, [
        "**Qué ve el usuario:** un formulario (`st.form(\"formulario_estudiante\")`) en tres columnas con las 17 "
        "variables: `st.number_input` para la edad (17 a 70), `st.selectbox` para género, horas de trabajo, estrato, "
        "educación de los padres, valor de matrícula, origen y carácter de la institución, y `st.radio` para las "
        "preguntas Sí/No (computador, internet, lavadora, automóvil, beca, crédito, padres, recursos propios).",
        "**Valores iniciales:** el perfil más frecuente de los estudiantes de Unipamplona (la moda de cada variable "
        "y la mediana de edad), calculado con la función interna `por_defecto()`.",
        "**Por qué un formulario:** dentro de `st.form`, cambiar un campo no vuelve a ejecutar la app; solo se "
        "ejecuta al pulsar **«Calcular riesgo»** (`st.form_submit_button`). Así no se recalcula 17 veces.",
        "**Al hacer clic:** se arma el diccionario `datos_estudiante` con las 17 variables, se guarda en "
        "`st.session_state[\"ultimo_resultado\"]` (para que el resultado no desaparezca si luego se mueve el slider) "
        "y se llama a `predecir(perfil, modelo, umbral=umbral)` de `src/modelo.py`.",
        "**La tarjeta de resultado:** muestra el nivel con su color (🔴 Alto, 🟠 Medio, 🔵 Bajo), la probabilidad en "
        "grande y, para comparar, el umbral y el promedio nacional.",
        "**Recomendaciones:** la función `recomendaciones(perfil, prob)` aplica reglas: tutoría intensiva si el "
        "riesgo es alto o taller si es medio; préstamo de portátil y datos si no tiene computador o internet; beca de "
        "monitoría si trabaja más de 20 horas; bienestar universitario si es estrato 1, 2 o sin estrato; orientación "
        "financiera si paga con crédito o recursos propios.",
        "**«¿Qué pasaría si la universidad lo apoya?»:** vuelve a llamar a `predecir()` con el perfil cambiado, "
        "usando `{**perfil, **cambio}` (copia el perfil y reemplaza solo las variables del apoyo): con portátil e "
        "internet, sin empleo y ambos. Lo dibuja en barras Altair: naranja la situación actual y azul cada escenario.",
    ])

    doc.add_heading("4.8 Pestaña 4 · Simulador de políticas", level=2)
    vinetas(doc, [
        "**Controles:** `st.radio` para la población objetivo (Unipamplona o Nacional); para el programa 1 (becas "
        "de monitoría) un `st.multiselect` con los estudiantes elegibles según sus horas actuales, un "
        "`st.selectbox` con la carga laboral tras la beca (\"No trabaja\" o \"Menos de 10 horas\") y un `st.slider` "
        "de cobertura (0 a 100 %); para el programa 2 (préstamo de equipos) otro `st.slider` de cobertura.",
        "**Quién es elegible:** `el1` marca a quienes tienen las horas elegidas; `el2` a quienes no tienen "
        "computador o internet.",
        "**Qué calcula:** la función interna `con_cambios()` copia los datos, cambia las variables de los elegibles y "
        "pide al modelo nuevas probabilidades. Lo hace tres veces: solo beca (`p_h`), solo equipo (`p_e`) y ambos "
        "(`p_he`).",
        "**El valor esperado:** si la beca llega al a1 % y el equipo al a2 %, cada estudiante tiene cuatro "
        "posibilidades (ninguno, solo beca, solo equipo, ambos). La app pondera cada probabilidad por la "
        "posibilidad de que ocurra: `esperado = (1−a1)(1−a2)·base + a1(1−a2)·p_h + (1−a1)a2·p_e + a1·a2·p_he`.",
        "**Qué muestra:** riesgo previsto actual y con programas (por ejemplo, en la sede 48,3 % → 47,0 % con becas "
        "al 50 % para quienes trabajan más de 30 horas y equipos al 100 %), alertas antes y después, becas y equipos "
        "esperados, una gráfica «Antes vs. Después» por programa y la matriz impacto-esfuerzo.",
    ])

    doc.add_heading("4.9 Cómo funciona predecir() por dentro", level=2)
    parrafo(doc, "Este es el código real de `src/modelo.py`:")
    codigo(doc, 'def predecir(perfil: dict, modelo: Pipeline | None = None,\n'
                '             umbral: float = UMBRAL_OPERATIVO) -> dict:\n'
                '    modelo = modelo or joblib.load(RUTA_MODELO)\n'
                '    faltan = [c for c in PREDICTORAS if c not in perfil]\n'
                '    if faltan:\n'
                '        raise ValueError(f"Faltan variables en el perfil: {faltan}")\n'
                '    fila = pd.DataFrame([{c: perfil[c] for c in PREDICTORAS}])\n'
                '    p = float(modelo.predict_proba(fila)[0, 1])\n'
                '    return {"probabilidad_riesgo": p, "riesgo": int(p >= umbral),\n'
                '            "nivel": "Alto" if p >= max(UMBRAL_ALTO, umbral) else\n'
                '                     "Medio" if p >= umbral else "Bajo"}')
    parrafo(doc, "Paso a paso, cuando el director ingresa un estudiante nuevo de Unipamplona:")
    vinetas(doc, [
        "**1. Recibe el perfil:** un diccionario con las 17 variables, por ejemplo `{\"edad\": 23, "
        "\"fami_estratovivienda\": \"Estrato 1\", \"fami_tienecomputador\": \"No\", ...}`.",
        "**2. Usa el modelo que le pasan** (la app le pasa el que ya tiene en caché) o, si no recibe ninguno, lo "
        "carga del archivo `.joblib`.",
        "**3. Valida:** si falta alguna de las 17 variables, lanza un error claro que dice cuáles faltan.",
        "**4. Arma una tabla de una fila** con las columnas en el mismo orden que en el entrenamiento.",
        "**5. El Pipeline transforma la fila**, igual que hizo con los datos de entrenamiento: el `StandardScaler` "
        "convierte la edad en «cuántas desviaciones estándar está de la media» (con la media y la desviación "
        "aprendidas al entrenar), y el `OneHotEncoder` convierte cada categoría en columnas de 0 y 1, quitando la "
        "categoría de referencia (por ejemplo, Estrato 1 o \"No trabaja\"). Si llega una categoría desconocida, "
        "`handle_unknown=\"ignore\"` la deja en ceros, lo que equivale a tratarla como la referencia. En total "
        "salen 60 columnas.",
        "**6. La regresión logística calcula la probabilidad:** suma el intercepto más cada coeficiente por su "
        "columna, z = b₀ + b₁x₁ + ... + b₆₀x₆₀, y pasa el resultado por la función sigmoide, p = 1 / (1 + e^(−z)), "
        "que siempre da un número entre 0 y 1. `predict_proba(fila)[0, 1]` toma la probabilidad de la clase 1 "
        "(riesgo).",
        "**7. Decide:** `riesgo` = 1 si p ≥ umbral; `nivel` = Alto si p ≥ max(0,65; umbral), Medio si p ≥ umbral, "
        "Bajo en otro caso.",
        "**8. Devuelve** un diccionario, por ejemplo `{\"probabilidad_riesgo\": 0.59, \"riesgo\": 1, \"nivel\": "
        "\"Medio\"}`, que la app convierte en la tarjeta de color.",
    ])
    cita(doc, "La clave: el Pipeline guarda juntos el preprocesamiento y el modelo. Por eso basta con pasarle los "
              "datos «crudos» del estudiante: el mismo objeto escala, codifica y predice, exactamente igual que en el "
              "entrenamiento. Esto evita errores y fuga de información.", etiqueta="Idea para recordar")

    doc.add_heading("4.10 Cómo se entrenó ese modelo (resumen de src/modelo.py)", level=2)
    vinetas(doc, [
        "`construir_pipeline()` arma `ColumnTransformer` (StandardScaler para `edad`, OneHotEncoder con "
        "`drop=\"first\"` y las categorías de `REFERENCIAS` para las 16 categóricas) + "
        "`LogisticRegression(max_iter=1000, class_weight=\"balanced\", random_state=42)`.",
        "`particion()` separa 80 % para entrenar y 20 % para probar, estratificado (misma proporción de riesgo en "
        "ambos lados) y con semilla 42 para que siempre dé lo mismo.",
        "`class_weight=\"balanced\"` hace que el modelo no favorezca a la clase mayoritaria.",
        "Se compara con un `DummyClassifier` que siempre predice la clase más frecuente (AUC 0,500).",
        "`validacion_cruzada()` repite el entrenamiento en 5 pliegues estratificados (AUC 0,730 ± 0,005).",
        "`ajustar_logit()` ajusta el mismo modelo con statsmodels para obtener p-valores e intervalos de los Odds "
        "Ratios; antes, `fusionar_sin_informacion()` une las dummies \"Sin información\" del bloque de hogar en "
        "`sin_informacion_hogar` para evitar la multicolinealidad (VIF máximo 5,2 después de la fusión).",
        "El modelo final se guarda con `joblib.dump()` en `models/modelo_riesgo_saberpro.joblib`.",
    ])

    doc.add_heading("5. Glosario rápido", level=1)
    tabla(doc, ["Término", "Qué significa"], [
        ["DataFrame", "Una tabla de pandas: filas (estudiantes) y columnas (variables)."],
        ["Variable objetivo", "Lo que se quiere predecir: `riesgo_bajo_desempeno` (1 o 0)."],
        ["Fuga de información", "Usar para entrenar datos que no existirían al momento de predecir."],
        ["One-hot", "Convertir una categoría en columnas de 0 y 1, una por categoría (menos la referencia)."],
        ["ROC-AUC", "Probabilidad de que el modelo dé más riesgo a un estudiante en riesgo que a uno que no lo "
                    "está. 0,5 es azar y 1 es perfecto. El modelo tiene 0,743."],
        ["Recall", "De los estudiantes realmente en riesgo, qué porcentaje detecta la alerta (0,84 con umbral 0,40)."],
        ["Precision", "De los alertados, qué porcentaje estaba realmente en riesgo (0,60 con umbral 0,40)."],
        ["Umbral", "La probabilidad desde la cual se enciende la alerta (0,40)."],
        ["Odds Ratio (OR)", "Cuánto se multiplican las odds de riesgo frente a la categoría de referencia. OR > 1 "
                            "aumenta el riesgo y OR < 1 lo reduce."],
        ["VIF", "Mide si una variable es casi copia de otras (multicolinealidad). Menos de 5 es aceptable."],
        ["Caché", "Guardar un resultado para no recalcularlo en cada clic de la app."],
    ], anchos=[4, 12])
    doc.save(SALIDA)
    print(f"Documento generado: {SALIDA.name}")


if __name__ == "__main__":
    main()
