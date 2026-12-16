# -*- coding: utf-8 -*-
"""
Genera Guia_Sustentacion_Oral_Diapositivas.docx en la raíz del proyecto:
guion diapositiva por diapositiva (13:30 min) y banco de 10 preguntas difíciles.

    pip install python-docx
    python scripts/generar_guia_sustentacion.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from word_utils import (cita, nuevo_documento, parrafo, portada, salto,  # noqa: E402
                        tabla, vinetas)

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "Guia_Sustentacion_Oral_Diapositivas.docx"

DIAPOSITIVAS = [
    {
        "n": 1, "titulo": "Título: Unipamplona SaberPro Analytics", "tiempo": "0:40", "acum": "0:40",
        "objetivo": "Presentarme, decir en una frase qué hace el proyecto y anunciar el recorrido.",
        "senalar": ["No hay gráfica. Mire al jurado, no a la pantalla.",
                    "Puede señalar el subtítulo cuando diga «predice» y «simula»."],
        "decir": ("Buenos días, profesor y compañeros. Mi nombre es Juan Diego Sepúlveda Pallares, estudiante de "
                  "Ingeniería de Sistemas de la sede Villa del Rosario. Les presento Unipamplona SaberPro Analytics, "
                  "un sistema que hace dos cosas: primero, predice qué estudiantes de Ingeniería de Sistemas tienen "
                  "más riesgo de sacar un bajo puntaje en Saber Pro; segundo, simula qué apoyos de la universidad "
                  "reducirían más ese riesgo. En los próximos trece minutos les voy a mostrar el problema, los datos, "
                  "el modelo, las recomendaciones y, al final, la aplicación web funcionando."),
        "transicion": "Empecemos por entender por qué esto es un problema real para nuestro programa.",
    },
    {
        "n": 2, "titulo": "Hoy nos enteramos del riesgo cuando ya es tarde", "tiempo": "1:10", "acum": "1:50",
        "objetivo": "Convencer al jurado de que el problema importa y dejar clara la pregunta de negocio.",
        "senalar": ["La tarjeta gris «Hoy»: los resultados llegan después del examen.",
                    "La tarjeta roja «Propuesta»: alerta temprana con datos previos al examen.",
                    "La viñeta «Pregunta»: léala despacio, es la columna vertebral del proyecto."],
        "decir": ("Saber Pro es obligatorio para graduarse y sus resultados pesan en el registro calificado y en la "
                  "acreditación del programa. El problema es de tiempo: la dirección conoce los resultados cuando el "
                  "examen ya pasó y no puede hacer nada. Mientras tanto, las tutorías, las monitorías y los equipos "
                  "se reparten de forma general, sin un criterio que diga quién los necesita más. "
                  "Por eso planteé esta pregunta de negocio para el Director del Programa: ¿qué perfiles "
                  "socioeconómicos, laborales y tecnológicos tienen mayor riesgo de sacar un puntaje global menor a "
                  "150, y qué intervención institucional lo reduce más? En términos de ciencia de datos, esto es un "
                  "problema de clasificación binaria que solo puede usar información conocida antes del examen."),
        "transicion": "Para responder esa pregunta seguí una metodología ordenada, que les muestro ahora.",
    },
    {
        "n": 3, "titulo": "Un proceso de negocio a despliegue: CRISP-DM", "tiempo": "1:00", "acum": "2:50",
        "objetivo": "Mostrar que el trabajo siguió un método y que los criterios de éxito se fijaron antes de modelar.",
        "senalar": ["Recorra las flechas de izquierda a derecha, de Negocio (A) a Despliegue (G).",
                    "La flecha roja de Despliegue: el proyecto termina en una aplicación web.",
                    "Las tres tarjetas de criterios: ROC-AUC ≥ 0,72 y Recall ≥ 0,70."],
        "decir": ("Seguí CRISP-DM porque arranca de una necesidad del negocio y termina en un despliegue, que en mi "
                  "caso es una aplicación web. Cada flecha corresponde a una sección del proyecto, de la A a la G. "
                  "Algo que quiero resaltar es que fijé los criterios de éxito antes de entrenar cualquier modelo: un "
                  "ROC-AUC de al menos 0,72 y un recall de al menos 0,70. Elegí el recall porque en una alerta "
                  "temprana el peor error es no detectar a un estudiante que sí está en riesgo. Además, el modelo "
                  "tenía que superar a una línea base, no usar información del propio examen y no estar sobreajustado."),
        "transicion": "Con las reglas claras, pasemos a los datos con los que trabajé.",
    },
    {
        "n": 4, "titulo": "10.018 registros oficiales, 9.978 listos para analizar", "tiempo": "1:10", "acum": "4:00",
        "objetivo": "Dar confianza en la calidad de los datos y explicar la regla anti-fuga.",
        "senalar": ["Las dos barras: azul 5.199 satisfactorios (52,1 %) y naranja 4.779 en riesgo (47,9 %).",
                    "Diga «casi balanceadas» mientras señala que las barras tienen casi la misma altura.",
                    "La viñeta «Anti-fuga» en rojo al final."],
        "decir": ("Los datos son oficiales: resultados Saber Pro del ICFES publicados en datos.gov.co bajo la Licencia "
                  "Abierta de Datos Públicos de Colombia. Filtré Ingeniería de Sistemas presencial y partí de 10.018 "
                  "registros con 57 columnas. Después de la limpieza quedaron 9.978, es decir, el 99,6 %. Sesenta y "
                  "cinco de ellos son de nuestra universidad. "
                  "El puntaje global lo calculé como el promedio de los cinco módulos, y un estudiante queda en riesgo "
                  "si saca menos de 150. Como ven en la gráfica, las clases están casi balanceadas: 47,9 % en riesgo. "
                  "Todas las decisiones quedaron en un log de 33 pasos: quité 3 edades imposibles, de 0, 1 y 92 años, "
                  "y 37 filas que no tenían ningún dato de matrícula. Los nulos los traté como una categoría propia. "
                  "Y lo más importante: eliminé las columnas de los módulos, porque usarlas sería hacer trampa con el "
                  "mismo examen que queremos anticipar."),
        "transicion": "Con los datos limpios, lo primero fue explorar dónde se concentra el riesgo.",
    },
    {
        "n": 5, "titulo": "En estrato 1, 6 de cada 10 estudiantes están en riesgo", "tiempo": "1:10", "acum": "5:10",
        "objetivo": "Presentar el primer hallazgo: la brecha socioeconómica.",
        "senalar": ["En el panel de estrato: la barra de Estrato 1 (61 %) frente a Estratos 5-6 (22 %).",
                    "La línea punteada vertical: el promedio nacional de 47,9 %.",
                    "En el panel de educación del padre: «Ninguno» (65,6 %) frente a «Postgrado» (24,3 %)."],
        "decir": ("El primer hallazgo es una brecha socioeconómica muy marcada. En estrato 1, el 61 % de los estudiantes "
                  "está en riesgo; en los estratos 5 y 6, apenas el 22 %. La línea punteada es el promedio nacional. "
                  "Pasa lo mismo con la educación de los padres: si el padre no tiene estudios, el riesgo es de 65,6 %, "
                  "y si tiene posgrado baja a 24,3 %. El tipo de institución también importa: en las técnicas "
                  "profesionales el riesgo llega al 73 %, frente al 37 % en las universidades. "
                  "Estos factores son estructurales. La universidad no puede cambiar el estrato de un estudiante, "
                  "pero sí puede usar esta información para saber a quién acompañar primero."),
        "transicion": "Ahora veamos los factores donde la universidad sí puede intervenir.",
    },
    {
        "n": 6, "titulo": "Trabajar y no tener computador también pesan", "tiempo": "1:10", "acum": "6:20",
        "objetivo": "Presentar el segundo hallazgo y respaldarlo con pruebas estadísticas.",
        "senalar": ["El panel de computador: «No» (67,8 %) frente a «Sí» (46,3 %).",
                    "El panel de horas de trabajo: «No trabaja» (33,1 %) frente a «Más de 30 horas» (49,1 %).",
                    "La viñeta de χ² y V de Cramér al hablar de pruebas."],
        "decir": ("El segundo hallazgo me parece el más útil para la universidad, porque habla de factores en los que "
                  "sí se puede intervenir. Quienes no trabajan tienen un riesgo de 33 %; quienes trabajan más de 30 "
                  "horas, de 49 %. Y sin computador en casa el riesgo sube a casi 68 %. "
                  "Para comprobar que esto no era casualidad apliqué pruebas chi-cuadrado: 15 de las 16 variables "
                  "categóricas son significativas incluso con la corrección de Bonferroni. La asociación más fuerte es "
                  "con el valor de la matrícula, con una V de Cramér de 0,31. Para la edad usé Mann-Whitney porque "
                  "no sigue una distribución normal: los estudiantes en riesgo son un poco mayores, aunque el efecto "
                  "es pequeño."),
        "transicion": "Con estos hallazgos construí un modelo que combina todas las variables a la vez.",
    },
    {
        "n": 7, "titulo": "Regresión logística: AUC 0,743 y sin sobreajuste", "tiempo": "1:15", "acum": "7:35",
        "objetivo": "Demostrar que el modelo cumple el criterio de AUC, supera la línea base y no está sobreajustado.",
        "senalar": ["Curva ROC (derecha): la curva azul por encima de la diagonal punteada (línea base, AUC 0,500).",
                    "Matriz de confusión (izquierda): la diagonal de aciertos; mencione que es con umbral 0,50.",
                    "La viñeta «Train vs. Test: brecha −0,006»."],
        "decir": ("Elegí la regresión logística porque es interpretable: el director necesita entender por qué un "
                  "estudiante aparece en riesgo, no solo que aparece. Armé un pipeline que estandariza la edad, "
                  "codifica las variables categóricas con one-hot y balancea las clases, con una partición 80/20 "
                  "estratificada. Antes revisé la multicolinealidad con el VIF: los valores altos venían de unas 195 "
                  "personas que dejaron en blanco todo el bloque de hogar; al unir esas categorías, el VIF máximo "
                  "bajó a 5,2. "
                  "El resultado es un ROC-AUC de 0,743 en prueba y de 0,730 en validación cruzada con cinco pliegues, "
                  "muy estable. La línea base, que siempre predice «satisfactorio», tiene un AUC de 0,5 y no detecta "
                  "a nadie. Y como entrenamiento y prueba dan prácticamente lo mismo, no hay sobreajuste."),
        "transicion": "Pero un buen modelo no basta: hay que saber qué factores pesan y cuánto.",
    },
    {
        "n": 8, "titulo": "Lo que multiplica y lo que reduce el riesgo", "tiempo": "1:15", "acum": "8:50",
        "objetivo": "Explicar los Odds Ratios en lenguaje sencillo.",
        "senalar": ["La línea vertical en 1: a la derecha aumenta el riesgo, a la izquierda lo reduce.",
                    "El punto más a la derecha (técnica profesional, OR 2,31).",
                    "El punto más a la izquierda (matrícula de más de 7 millones, OR 0,20).",
                    "Las barras horizontales de cada punto son los intervalos de confianza del 95 %."],
        "decir": ("Esta gráfica muestra los Odds Ratios con sus intervalos de confianza. Lo que está a la derecha de la "
                  "línea aumenta el riesgo y lo que está a la izquierda lo reduce, siempre dejando fijo todo lo demás. "
                  "Estudiar en una institución técnica profesional multiplica las odds de riesgo por 2,3 frente a una "
                  "universidad. No tener computador las aumenta un 37 %. En cambio, una matrícula de más de 7 millones "
                  "las reduce un 80 % y el estrato 4, un 57 % frente al estrato 1. Tener beca también protege. "
                  "Hay un detalle importante: frente a no trabajar, cualquier nivel de trabajo aumenta el riesgo, pero "
                  "trabajar más de 30 horas no se diferencia tanto como uno esperaría. Eso cambia las recomendaciones, "
                  "como van a ver ahora."),
        "transicion": "Y aquí es donde pasamos de predecir a recomendar.",
    },
    {
        "n": 9, "titulo": "Equipo y conectividad: la intervención más efectiva", "tiempo": "1:20", "acum": "10:10",
        "objetivo": "Mostrar el análisis prescriptivo con el estudiante típico de la sede.",
        "senalar": ["Primera viñeta: el perfil del estudiante típico (59,1 %).",
                    "En la gráfica, la flecha de cada escenario: de dónde parte y a dónde llega.",
                    "El escenario de monitoría parcial (< 10 h), que se mueve hacia la derecha: el riesgo sube."],
        "decir": ("Simulé qué le pasaría a la probabilidad de riesgo si la universidad cambiara variables que sí puede "
                  "controlar. Tomé al estudiante típico de nuestra sede: estrato 1, 23 años, trabaja más de 30 horas y "
                  "no tiene computador ni internet. Su riesgo es de 59 %. Si le prestamos un portátil con plan de "
                  "datos, baja a 47 %. Si además le damos una monitoría que le permita dejar el empleo externo, baja "
                  "a 43,7 %. "
                  "El resultado que más me sorprendió es que reducir la jornada solo a medias, a menos de 10 horas, "
                  "no ayuda: el riesgo incluso sube. La lección para la universidad es que una monitoría funciona si de "
                  "verdad reemplaza el trabajo, no si solo lo recorta."),
        "transicion": "Para que estas recomendaciones se usen, hay que decidir desde qué probabilidad se activa la alerta.",
    },
    {
        "n": 10, "titulo": "Umbral 0,40: detectamos a 84 de cada 100 estudiantes en riesgo", "tiempo": "1:10",
        "acum": "11:20",
        "objetivo": "Justificar el umbral de 0,40 y presentar los KPIs.",
        "senalar": ["La curva naranja (recall) bajando de izquierda a derecha.",
                    "La línea vertical punteada en 0,40 (umbral operativo).",
                    "El cruce de recall y precision cerca de 0,50, para mostrar el sacrificio."],
        "decir": ("El modelo entrega una probabilidad, y nosotros decidimos desde qué valor se activa la alerta. Probé "
                  "umbrales entre 0,30 y 0,70. Con 0,50 detectamos al 68 % de los estudiantes en riesgo; con 0,40, al "
                  "84 %, y los que se nos escapan bajan de 303 a 151. A cambio, la precisión baja un poco, pero "
                  "ofrecer una tutoría de más es mucho menos grave que dejar a alguien sin apoyo. "
                  "En la matriz de impacto y esfuerzo, las victorias rápidas son ajustar el umbral y prestar equipos. "
                  "Y propongo metas medibles a un año: bajar el riesgo de Unipamplona de 50,8 % a 45,8 % y dar "
                  "tutoría al menos al 80 % de los estudiantes alertados."),
        "transicion": "Todo esto no se queda en un cuaderno: lo convertí en una herramienta. Les muestro.",
    },
    {
        "n": 11, "titulo": "Del modelo a una herramienta para la dirección", "tiempo": "1:20", "acum": "12:40",
        "objetivo": "Demostrar que el proyecto funciona (en vivo si es posible).",
        "senalar": ["Si es en vivo: tenga la app abierta antes de empezar (`streamlit run app.py`).",
                    "Pestaña 3: el botón «Calcular riesgo» y la tarjeta con 59,1 %.",
                    "La gráfica «¿Qué pasaría si la universidad lo apoya?» debajo de la tarjeta.",
                    "Pestaña 4: los sliders de cobertura y la métrica «Riesgo con programas»."],
        "decir": ("Todo esto está desplegado en una aplicación web hecha con Streamlit. La primera pestaña muestra los "
                  "indicadores generales y deja filtrar el riesgo por variable y por población. La segunda presenta "
                  "las métricas del modelo y la tabla de Odds Ratios ya explicada. "
                  "En la tercera, el director ingresa el perfil de un estudiante. Voy a pulsar «Calcular riesgo». Aquí "
                  "está el estudiante típico de la sede: 59 % de riesgo, alerta media, y recomendaciones concretas, "
                  "como el préstamo de portátil y la beca de monitoría. Abajo se ve cómo cambiaría su riesgo con cada "
                  "apoyo. La cuarta pestaña simula políticas completas: con becas para la mitad de quienes trabajan "
                  "más de 30 horas y equipos para todos los que no tienen, el riesgo previsto de la sede baja de "
                  "48,3 % a 47,0 %."),
        "transicion": "Para cerrar, les resumo lo que logré y lo que falta.",
    },
    {
        "n": 12, "titulo": "Conclusiones", "tiempo": "0:50", "acum": "13:30",
        "objetivo": "Cerrar con los criterios cumplidos, la recomendación y las advertencias éticas.",
        "senalar": ["La tarjeta «Criterios cumplidos» (AUC 0,743 y recall 0,84 en rojo).",
                    "La tarjeta «Uso ético» al hablar de confidencialidad."],
        "decir": ("Para cerrar: el modelo cumple los criterios de éxito, con un AUC de 0,743 y un recall de 0,84, y ya es "
                  "una herramienta que se puede usar. Para nuestra sede, mi recomendación es priorizar el préstamo de "
                  "equipos y conectividad, y diseñar monitorías que reemplacen el empleo externo. "
                  "Dejo dos advertencias éticas: las alertas deben usarse solo para ofrecer apoyo, de forma voluntaria "
                  "y confidencial; y estas simulaciones muestran asociaciones, no causas, así que hay que validarlas "
                  "con un piloto. Como trabajo futuro, integrar Saber 11 y el promedio académico mejoraría la "
                  "predicción. Muchas gracias; quedo atento a sus preguntas."),
        "transicion": "(Fin de la exposición. Respire, sonría y espere la primera pregunta.)",
    },
]

PREGUNTAS = [
    ("¿Por qué no usaste los puntajes de los módulos (MOD_*) si daban mayor precisión?",
     "Porque eso sería fuga de información, lo que en inglés se llama data leakage. Los cinco módulos son el examen "
     "mismo: el puntaje global que quiero predecir es justamente su promedio. Si los meto al modelo, la precisión "
     "sería casi perfecta, pero sería una trampa, porque esos puntajes solo existen después de presentar Saber Pro, "
     "y mi objetivo es avisar antes. Un modelo con fuga funciona en el cuaderno y no sirve en la vida real. Por eso "
     "en `preprocesamiento.py` eliminé las 7 columnas MOD_* y la función `obtener_X_y()` quita también "
     "`puntaje_global` antes de entrenar."),
    ("¿Por qué elegiste regresión logística y no un Random Forest o una red neuronal?",
     "Por interpretabilidad, que era un requisito del negocio. El usuario es el Director del Programa, y él necesita "
     "saber por qué un estudiante sale en riesgo para decidir qué apoyo darle. La regresión logística me da Odds "
     "Ratios: puedo decir, por ejemplo, que no tener computador multiplica las odds de riesgo por 1,37. Un Random "
     "Forest o una red neuronal pueden ganar algunos puntos de AUC, pero son cajas negras y habría que explicarlas "
     "con herramientas extra. Además, mi modelo ya cumple los dos criterios de éxito, AUC de 0,743 y recall de 0,84. "
     "Comparar contra un modelo no lineal lo dejé como trabajo futuro."),
    ("¿Por qué entrenaste con datos de todo Colombia (9.978) si tu problema es Unipamplona Villa del Rosario (65)?",
     "Porque 65 estudiantes no alcanzan para entrenar un modelo confiable. Unos 33 están en riesgo, y el modelo "
     "estima 60 coeficientes; la regla práctica pide al menos unos 10 eventos por coeficiente, así que con datos "
     "solo de la sede el modelo se sobreajustaría por completo. Entrenando con los 9.978 estudiantes del país gano "
     "potencia estadística y luego aplico el modelo al perfil de Unipamplona. El supuesto es que las relaciones "
     "entre variables son parecidas en la sede y en el país, y lo revisé: la tasa de riesgo de la sede, 50,8 %, no "
     "es significativamente distinta del resto del país (p = 0,733). Igual lo dejo como limitación."),
    ("¿Por qué en tu simulación reducir el trabajo de más de 30 horas a menos de 10 horas sube el riesgo (+5,2 pp), "
     "mientras que dejar de trabajar por completo sí lo baja?",
     "Porque así lo dicen los coeficientes del modelo. Todas las categorías de trabajo se comparan contra «No "
     "trabaja». Controlando edad, estrato, financiación y lo demás, «Menos de 10 horas» tiene un Odds Ratio de 1,43, "
     "mientras que «Más de 30 horas» tiene 1,13. Entonces, si muevo a alguien de más de 30 horas a menos de 10, el "
     "modelo lo pasa a una categoría con OR más alto y su probabilidad sube; en el grupo intervenido de la sede "
     "sube 5,2 puntos. En cambio, pasar a «No trabaja» lo lleva a la categoría de referencia, que es la de menor "
     "riesgo. Mi interpretación es que quien trabaja poco puede tener empleos inestables o de última hora, mientras "
     "que quien trabaja más de 30 horas suele tener un horario fijo y organizado. Pero es una asociación, no una "
     "causa, y por eso recomiendo validarlo con un piloto. La conclusión práctica es que la monitoría debe "
     "reemplazar el empleo, no recortarlo."),
    ("¿Por qué bajaste el umbral de decisión de 0,50 a 0,40 si el accuracy baja un poco?",
     "Porque en este problema los dos errores no cuestan lo mismo. Un falso negativo es un estudiante en riesgo al "
     "que no le damos apoyo, y eso puede costarle el examen al estudiante y puntos de acreditación al programa. Un "
     "falso positivo es ofrecerle una tutoría voluntaria a alguien que quizás no la necesitaba, que cuesta muy "
     "poco. Al bajar el umbral a 0,40, el recall sube de 0,68 a 0,84 y los falsos negativos bajan de 303 a 151 en el "
     "conjunto de prueba. La precisión baja de 0,65 a 0,60, y lo acepto. El accuracy trata igual los dos errores, "
     "por eso no es la métrica correcta para una alerta temprana."),
    ("¿Qué significa un Odds Ratio de 2,31 o de 0,20 en palabras sencillas?",
     "Las odds son la probabilidad de estar en riesgo dividida entre la probabilidad de no estarlo. Un OR de 2,31 "
     "para técnica profesional significa que, comparado con un estudiante de universidad con el mismo perfil, sus "
     "odds de riesgo son 2,31 veces más altas, es decir, 131 % más. Un OR de 0,20 para una matrícula de más de 7 "
     "millones significa que sus odds son el 20 % de las de la referencia, o sea, 80 % menores. Si el OR es 1, la "
     "variable no cambia nada. Ojo: el OR multiplica odds, no probabilidades; por eso no digo «el doble de "
     "probabilidad»."),
    ("¿Cómo sabes que tu modelo no está sobreajustado?",
     "Por tres evidencias. Primero, el AUC de entrenamiento (0,737) y el de prueba (0,743) son prácticamente "
     "iguales: la brecha es −0,006. Segundo, en la validación cruzada estratificada de cinco pliegues el AUC es "
     "0,730 con una desviación de apenas 0,005, así que no depende de una partición afortunada. Tercero, la "
     "regresión logística es un modelo sencillo, y además trabajé con casi 10.000 registros para 60 coeficientes."),
    ("¿Por qué el corte es 150 puntos y no otro valor?",
     "El corte de 150 venía en la especificación del proyecto, y además tiene sentido con los datos: la media "
     "nacional del puntaje global en Ingeniería de Sistemas es 151,1, así que 150 separa a quienes quedan por debajo "
     "del promedio y deja las clases casi balanceadas (47,9 % en riesgo). No es un corte oficial del ICFES, y lo "
     "reconozco como limitación: un estudiante con 149 y otro con 151 quedan en clases distintas. Por eso propongo "
     "como trabajo futuro modelar el puntaje como variable continua."),
    ("¿Qué hiciste con los datos faltantes? ¿No sesga el modelo?",
     "Usé una regla según el porcentaje. Eliminé 37 filas que no tenían ningún dato de matrícula, porque imputar "
     "cinco campos a la vez sería inventar un perfil. En las variables con menos de 1 % de nulos imputé la moda. En "
     "las que tenían 1 % o más, como estrato o automóvil, creé la categoría «Sin información», porque quien no "
     "responde puede ser distinto de quien responde (no es aleatorio). Así el modelo estima su efecto en vez de "
     "esconderlo: de hecho, no responder el bloque de hogar tiene un OR de 2,29. Todo quedó documentado en "
     "`data/processed/log_limpieza.csv`."),
    ("¿Tu modelo puede discriminar o etiquetar a los estudiantes? ¿Qué riesgos éticos tiene?",
     "Sí, si se usa mal, y por eso lo planteé con reglas claras. La alerta solo sirve para ofrecer apoyo voluntario "
     "y confidencial, nunca para excluir, filtrar admisiones ni publicar listas. Variables como el estrato o el "
     "género no se usan para castigar, sino para focalizar recursos. Además, los resultados son asociaciones, no "
     "causas, así que cualquier programa debe probarse primero con un piloto. Y el modelo se debe recalibrar cada "
     "año con los nuevos resultados del ICFES para revisar que siga funcionando igual de bien."),
]


def main() -> None:
    doc = nuevo_documento()
    portada(doc, "Guía de sustentación oral",
            "Unipamplona SaberPro Analytics · Diapositivas, guion y preguntas del jurado",
            ["Juan Diego Sepúlveda Pallares", "Ciencia de Datos · Proyecto final",
             "Villa del Rosario, Norte de Santander · Diciembre de 2026"])

    doc.add_heading("Cómo usar esta guía", level=1)
    parrafo(doc, "La exposición está pensada para durar **13 minutos y 30 segundos**, con un límite de 15. Eso me "
                 "deja 90 segundos de margen por si me demoro en la demostración o el profesor interrumpe. El ritmo "
                 "de referencia es de unas 110 palabras por minuto, con pausas cortas para señalar las gráficas.")
    vinetas(doc, [
        "**Antes de entrar:** abrir la presentación en modo presentador (las notas del orador tienen este mismo "
        "guion) y dejar la app corriendo en otra ventana con `streamlit run app.py`.",
        "**Qué decir:** el texto de cada diapositiva está escrito para leerlo en voz alta, pero lo ideal es "
        "aprenderse las ideas y las cifras en negrilla, no memorizar palabra por palabra.",
        "**Si me quedo sin tiempo:** acortar la diapositiva 6 (pruebas estadísticas) y mostrar la app solo en la "
        "pestaña 3.",
        "**Si la app falla en vivo:** decir «les muestro el resultado que obtuve» y seguir con la diapositiva; los "
        "datos de 59,1 % y 48,3 % → 47,0 % ya están en las diapositivas 9 y 11.",
    ])
    doc.add_heading("Distribución del tiempo", level=2)
    tabla(doc, ["#", "Diapositiva", "Tiempo", "Acumulado"],
          [[str(d["n"]), d["titulo"], d["tiempo"], d["acum"]] for d in DIAPOSITIVAS] +
          [["", "**Total**", "**13:30**", "Límite 15:00"]], anchos=[1, 10.5, 2, 2.5])
    salto(doc)

    doc.add_heading("Parte 1. Guion diapositiva por diapositiva", level=1)
    for d in DIAPOSITIVAS:
        doc.add_heading(f"Diapositiva {d['n']} · {d['titulo']}", level=2)
        tabla(doc, ["Tiempo recomendado", "Minuto acumulado", "Objetivo de la diapositiva"],
              [[d["tiempo"], d["acum"], d["objetivo"]]], anchos=[3.2, 3.2, 9.6])
        doc.add_heading("Qué señalar con el puntero", level=3)
        vinetas(doc, d["senalar"])
        doc.add_heading("Qué decir", level=3)
        cita(doc, d["decir"])
        doc.add_heading("Transición", level=3)
        parrafo(doc, f"«{d['transicion']}»", cursiva=True)
    salto(doc)

    doc.add_heading("Parte 2. Banco de 10 preguntas difíciles del jurado", level=1)
    parrafo(doc, "Consejo general: responder en tres pasos. Primero la respuesta corta en una frase, luego la "
                 "razón técnica con una cifra del proyecto y, si aplica, la limitación que reconozco. Si no sé algo, "
                 "es mejor decir «no lo evalué, pero lo haría así» que inventar.")
    for i, (pregunta, respuesta) in enumerate(PREGUNTAS, start=1):
        doc.add_heading(f"Pregunta {i}. {pregunta}", level=2)
        cita(doc, respuesta, etiqueta="Respuesta")

    doc.add_heading("Cifras que debo tener en la cabeza", level=1)
    tabla(doc, ["Dato", "Valor"], [
        ["Registros crudos / limpios / Unipamplona", "10.018 / 9.978 / 65"],
        ["Tasa de riesgo nacional / Unipamplona", "47,9 % / 50,8 % (p = 0,733)"],
        ["ROC-AUC prueba / validación cruzada", "0,743 / 0,730 ± 0,005"],
        ["Recall con umbral 0,50 / 0,40", "0,68 / 0,84 (falsos negativos 303 → 151)"],
        ["Brecha AUC entrenamiento − prueba", "−0,006"],
        ["OR técnica profesional / sin computador / matrícula > 7 M", "2,31 / 1,37 / 0,20"],
        ["OR trabajo < 10 h / > 30 h (vs. no trabaja)", "1,43 / 1,13"],
        ["Estudiante típico: actual / con equipo / con ambos apoyos", "59,1 % / 46,9 % / 43,7 %"],
        ["Monitoría parcial (> 30 h → < 10 h)", "64,3 % (+5,2 pp)"],
        ["Simulador de la sede (app, pestaña 4)", "48,3 % → 47,0 %"],
    ], anchos=[9, 7])
    doc.save(SALIDA)
    print(f"Documento generado: {SALIDA.name}")


if __name__ == "__main__":
    main()
