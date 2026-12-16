# Guion de sustentación · Unipamplona SaberPro Analytics

**Expositor:** Juan Diego Sepúlveda Pallares · **Duración objetivo:** 13 min 30 s (límite: 15 min)
**Ritmo de referencia:** unas 110 palabras por minuto, con pausas para señalar las figuras. Cada guion está calculado para el tiempo indicado (unas 1.430 palabras en total).

| # | Diapositiva | Tiempo | Acumulado |
|---|---|---|---|
| 1 | Título | 0:40 | 0:40 |
| 2 | El problema y la pregunta de negocio | 1:10 | 1:50 |
| 3 | Metodología CRISP-DM y criterios de éxito | 1:00 | 2:50 |
| 4 | Datos: fuente y limpieza | 1:10 | 4:00 |
| 5 | Hallazgo 1: la brecha socioeconómica | 1:10 | 5:10 |
| 6 | Hallazgo 2: trabajo, tecnología y pruebas estadísticas | 1:10 | 6:20 |
| 7 | El modelo y su validación | 1:15 | 7:35 |
| 8 | ¿Qué factores pesan? Odds Ratios | 1:15 | 8:50 |
| 9 | ¿Qué pasaría si...? Escenarios para Unipamplona | 1:20 | 10:10 |
| 10 | Umbral, prioridades y KPIs | 1:10 | 11:20 |
| 11 | Demostración de la aplicación web | 1:20 | 12:40 |
| 12 | Conclusiones, ética y cierre | 0:50 | 13:30 |

> Consejo de diseño: fondo blanco, un solo color de acento (azul `#257de0`) y naranja (`#f47230`) solo
> para "riesgo". Máximo 4 viñetas por diapositiva y una figura grande. Las figuras están en
> `reports/figures/` a 300 DPI.

---

## Diapositiva 1 · Título (0:40)

**Título:** Unipamplona SaberPro Analytics
**Subtítulo:** Predicción del riesgo académico en Saber Pro y simulación de intervenciones

**En pantalla:**
- Universidad de Pamplona · Sede Villa del Rosario · Ingeniería de Sistemas
- Ciencia de Datos · Proyecto final
- Juan Diego Sepúlveda Pallares

**Figura:** ninguna (logo institucional).

**Guion:**
> Buenos días. Mi nombre es Juan Diego Sepúlveda Pallares y les presento Unipamplona SaberPro Analytics,
> un sistema que predice qué estudiantes de Ingeniería de Sistemas tienen mayor riesgo de un bajo
> desempeño en Saber Pro y que simula qué apoyos de la universidad reducirían más ese riesgo. Les voy a
> mostrar el problema, los datos, el modelo, las recomendaciones y, al final, la aplicación web
> funcionando.

---

## Diapositiva 2 · El problema y la pregunta de negocio (1:10)

**Título:** Hoy nos enteramos del riesgo cuando ya es tarde

**En pantalla:**
- Saber Pro pesa en la acreditación del programa
- Los apoyos se asignan sin un criterio de priorización
- **Tomador de decisión:** Director del Programa de Ingeniería de Sistemas
- **Pregunta:** ¿qué perfiles tienen más riesgo de sacar menos de 150 puntos y qué intervención lo reduce más?

**Figura:** ninguna, o un ícono de calendario con "antes del examen" y "después del examen".

**Guion:**
> Saber Pro es obligatorio para graduarse y sus resultados cuentan en el registro calificado y en la
> acreditación del programa. El problema es que la dirección conoce los resultados solo después del
> examen, cuando ya no puede hacer nada. Mientras tanto, las tutorías, las monitorías y los equipos se
> reparten de forma general, sin saber quién los necesita más.
> Por eso planteé esta pregunta de negocio para el Director del Programa: ¿qué perfiles socioeconómicos,
> laborales y tecnológicos tienen mayor riesgo de obtener un puntaje global menor a 150, y qué
> intervenciones institucionales reducirían más ese riesgo? En términos analíticos, es una clasificación
> binaria usando solo información que se conoce antes del examen.

---

## Diapositiva 3 · Metodología CRISP-DM y criterios de éxito (1:00)

**Título:** Un proceso de negocio a despliegue: CRISP-DM

**En pantalla:**
- Negocio → Datos → Preparación → Modelado → Evaluación → Despliegue
- Criterios de éxito: **ROC-AUC ≥ 0,72** y **Recall ≥ 0,70**
- Superar la línea base, sin fuga de información y sin sobreajuste

**Figura:** diagrama circular de CRISP-DM con las secciones A a G en cada fase (Tabla 2 del documento).

**Guion:**
> Seguí CRISP-DM porque parte de una necesidad real del negocio y termina en un despliegue, que en este
> caso es una aplicación web. Cada fase corresponde a una sección del proyecto, de la A a la G.
> Antes de modelar fijé los criterios de éxito: un ROC-AUC de al menos 0,72 y un recall de al menos 0,70,
> porque en una alerta temprana lo más grave es no detectar a un estudiante que sí está en riesgo. Además,
> el modelo debía superar a una línea base, no usar información del propio examen y no estar
> sobreajustado.

---

## Diapositiva 4 · Datos: fuente y limpieza (1:10)

**Título:** 10.018 registros oficiales, 9.978 listos para analizar

**En pantalla:**
- Fuente: ICFES, datos abiertos (datos.gov.co), Ingeniería de Sistemas presencial
- 17 predictores previos al examen + objetivo: puntaje global < 150 (47,9 % en riesgo)
- Limpieza auditada en 33 pasos: 3 edades imposibles, 37 filas sin datos de matrícula, nulos como "Sin información"
- **Anti-fuga:** se eliminan las 7 columnas de módulos

**Figura:** `01_univ_distribucion_objetivo.png`

**Guion:**
> Los datos son oficiales: resultados Saber Pro del ICFES publicados en datos abiertos, filtrados para
> Ingeniería de Sistemas presencial. Partí de 10.018 registros y 57 columnas, y tras la limpieza quedaron
> 9.978, el 99,6 %. Sesenta y cinco son de nuestra universidad.
> El puntaje global es el promedio de los cinco módulos, y un estudiante está en riesgo si saca menos de
> 150. Como ven, las clases están casi balanceadas: 47,9 % en riesgo.
> Cada decisión quedó registrada en un log de 33 pasos: eliminé 3 edades imposibles, de 0, 1 y 92 años, y
> 37 filas sin ningún dato de matrícula. Los nulos se trataron como una categoría propia. Y lo más
> importante: eliminé las columnas de los módulos, porque usarlas sería hacer trampa con el propio examen.

---

## Diapositiva 5 · Hallazgo 1: la brecha socioeconómica (1:10)

**Título:** En estrato 1, 6 de cada 10 estudiantes están en riesgo

**En pantalla:**
- Estrato 1: **61,0 %** en riesgo · Estratos 5-6: **22,4 %**
- Padre sin educación: 65,6 % · Padre con posgrado: 24,3 %
- Técnica profesional: 73,3 % · Universidad: 36,8 %

**Figura:** `05_biv_riesgo_socioeconomico.png` (opcional en miniatura: `11_multi_heatmap_estrato_horas.png`)

**Guion:**
> El primer hallazgo es una brecha socioeconómica muy marcada. En estrato 1, el 61 % de los estudiantes
> está en riesgo; en los estratos 5 y 6, solo el 22 %. La línea punteada es el promedio nacional, de
> 47,9 %.
> Lo mismo ocurre con la educación de los padres: cuando el padre no tiene estudios, el riesgo es de
> 65,6 %, y cuando tiene posgrado baja a 24,3 %. Y el tipo de institución también importa: en las
> técnicas profesionales el riesgo llega al 73 %, frente al 37 % en las universidades.
> Estos factores son estructurales; la universidad no puede cambiarlos, pero sí puede usarlos para saber
> a quién acompañar primero.

---

## Diapositiva 6 · Hallazgo 2: trabajo, tecnología y pruebas estadísticas (1:10)

**Título:** Trabajar y no tener computador también pesan

**En pantalla:**
- No trabaja: **33,1 %** · Trabaja más de 30 h: **49,1 %**
- Sin computador: **67,8 %** · Con computador: 46,3 %
- χ²: 15 de 16 variables significativas (Bonferroni) · Mayor efecto: matrícula, V = 0,31
- Edad: Mann-Whitney p < 0,001, efecto pequeño (r = 0,26)

**Figura:** `06_biv_riesgo_tecnologia_matricula.png` o `14_multi_ranking_asociacion.png`

**Guion:**
> El segundo hallazgo es más interesante para la universidad, porque habla de factores en los que sí
> puede intervenir. Quienes no trabajan tienen un riesgo de 33 %; quienes trabajan más de 30 horas, de
> 49 %. Y sin computador en casa el riesgo sube a casi 68 %.
> Para confirmar que no son casualidades apliqué pruebas chi-cuadrado: 15 de las 16 variables son
> significativas incluso con la corrección de Bonferroni. La asociación más fuerte es con el valor de la
> matrícula, con una V de Cramér de 0,31. Para la edad usé Mann-Whitney, porque no es normal: los
> estudiantes en riesgo son mayores, aunque el efecto es pequeño.

---

## Diapositiva 7 · El modelo y su validación (1:15)

**Título:** Regresión logística: AUC 0,743 y sin sobreajuste

**En pantalla:**
- Pipeline: escalado + one-hot + regresión logística balanceada, 80/20 estratificado
- ROC-AUC prueba **0,743** · Validación cruzada **0,730 ± 0,005**
- Línea base: AUC 0,500 y recall 0
- Train vs. Test: brecha de AUC −0,006

**Figura:** `17_modelo_curva_roc.png` (y `16_modelo_matriz_confusion.png` a la derecha)

**Guion:**
> Elegí la regresión logística porque es interpretable: el director necesita entender por qué un
> estudiante aparece en riesgo. Construí un pipeline que escala la edad, codifica las categóricas y
> balancea las clases, con una partición 80/20 estratificada.
> Antes revisé la multicolinealidad con el VIF. Los valores altos venían de unas 195 personas que dejaron
> en blanco todo el bloque de hogar; al unir esas categorías, el VIF máximo bajó a 5,2.
> El resultado: un ROC-AUC de 0,743 en prueba y de 0,730 en validación cruzada con cinco pliegues, muy
> estable. La línea base, que siempre predice "satisfactorio", tiene un AUC de 0,5 y no detecta a nadie.
> Y entrenamiento y prueba dan prácticamente lo mismo, así que no hay sobreajuste.

---

## Diapositiva 8 · ¿Qué factores pesan? Odds Ratios (1:15)

**Título:** Lo que multiplica y lo que reduce el riesgo

**En pantalla:**
- Técnica profesional: **OR 2,31** · Sin respuesta en el bloque de hogar: OR 2,29
- Sin computador: **OR 1,37** · Cada 5 años de edad: OR 1,22
- Matrícula > 7 millones: **OR 0,20** · Estrato 4: OR 0,43 · Beca: OR 0,84

**Figura:** `18_modelo_odds_ratios.png`

**Guion:**
> Esta gráfica muestra los Odds Ratios con sus intervalos de confianza. A la derecha de la línea, lo que
> aumenta el riesgo; a la izquierda, lo que lo reduce, siempre manteniendo constante todo lo demás.
> Estudiar en una institución técnica profesional multiplica las odds de riesgo por 2,3 frente a una
> universidad. No tener computador las aumenta un 37 %. En cambio, una matrícula de más de 7 millones las
> reduce un 80 %, y el estrato 4, un 57 % frente al estrato 1. Tener beca también protege.
> Un detalle importante: frente a no trabajar, cualquier nivel de trabajo aumenta el riesgo, pero
> trabajar más de 30 horas no se diferencia tanto como esperaríamos. Eso cambia las recomendaciones, como
> verán ahora.

---

## Diapositiva 9 · ¿Qué pasaría si...? Escenarios para Unipamplona (1:20)

**Título:** Equipo y conectividad: la intervención más efectiva

**En pantalla:**
- Estudiante típico de la sede: estrato 1, 23 años, trabaja > 30 h, sin computador ni internet → **59,1 %**
- Con portátil e internet → **46,9 %** (−12,2 pp)
- Con monitoría completa + equipo → **43,7 %** (−15,4 pp)
- Monitoría parcial (< 10 h) → 64,3 % (**sube**)

**Figura:** `19_prescriptivo_escenarios.png`

**Guion:**
> Aquí pasamos de predecir a recomendar. Simulé qué le pasaría a la probabilidad de riesgo si la
> universidad cambiara variables que puede controlar.
> Tomé al estudiante típico de nuestra sede: estrato 1, 23 años, trabaja más de 30 horas y no tiene
> computador ni internet. Su riesgo es de 59 %. Si le prestamos un portátil con plan de datos, baja a
> 47 %. Si además le damos una monitoría que le permita dejar el empleo externo, baja a 43,7 %.
> El resultado que más me sorprendió es que reducir la jornada solo parcialmente, a menos de 10 horas, no
> ayuda: el riesgo incluso sube. La lección para la universidad es que una monitoría funciona si de verdad
> reemplaza el trabajo, no si solo lo recorta.

---

## Diapositiva 10 · Umbral, prioridades y KPIs (1:10)

**Título:** Umbral 0,40: detectamos a 84 de cada 100 estudiantes en riesgo

**En pantalla:**
- Umbral 0,50 → recall 0,68 · **Umbral 0,40 → recall 0,84**, falsos negativos de 303 a 151
- Victorias rápidas: ajustar el umbral y prestar equipos
- KPI 1: riesgo en Unipamplona de 50,8 % a ≤ 45,8 % en un año
- KPI 2: tutoría para ≥ 80 % de los estudiantes alertados

**Figura:** `20_prescriptivo_sensibilidad_umbral.png`

**Guion:**
> El modelo entrega una probabilidad, y nosotros decidimos desde qué valor se activa la alerta. Probé
> umbrales entre 0,30 y 0,70. Con 0,50 detectamos al 68 % de los estudiantes en riesgo; con 0,40, al
> 84 %, y los que se nos escapan bajan de 303 a 151. A cambio, la precisión baja un poco, pero ofrecer una
> tutoría de más es mucho menos grave que dejar a alguien sin apoyo.
> En la matriz de impacto y esfuerzo, las victorias rápidas son ajustar el umbral y prestar equipos. Y
> propongo metas medibles a un año: bajar el riesgo de Unipamplona de 50,8 % a 45,8 % y dar tutoría al
> menos al 80 % de los alertados.

---

## Diapositiva 11 · Demostración de la aplicación web (1:20)

**Título:** Del modelo a una herramienta para la dirección

**En pantalla:**
- 1. Panorama descriptivo · 2. Modelo y Odds Ratios
- 3. Diagnóstico individual con `predecir()` · 4. Simulador de políticas
- `streamlit run app.py`

**Figura:** captura de la pestaña "Diagnóstico individual" con el resultado de 59,1 %, o demostración en vivo.

**Guion (si es en vivo, ejecutar mientras se habla):**
> Todo esto está desplegado en una aplicación web en Streamlit. La primera pestaña muestra los indicadores
> generales y permite filtrar el riesgo por variable y por población. La segunda presenta las métricas del
> modelo y la tabla de Odds Ratios explicada.
> En la tercera, el director ingresa el perfil de un estudiante. [Pulsar "Calcular riesgo"]. Aquí vemos
> al estudiante típico de la sede: 59 % de riesgo, alerta media, y recomendaciones concretas, como el
> préstamo de portátil y la beca de monitoría. Abajo, cómo cambiaría su riesgo con cada apoyo.
> La cuarta pestaña simula políticas completas: por ejemplo, con becas para la mitad de quienes trabajan
> más de 30 horas y equipos para todos los que no tienen, el riesgo previsto de la sede baja de 48,3 % a
> 47,0 %.

---

## Diapositiva 12 · Conclusiones, ética y cierre (0:50)

**Título:** Conclusiones

**En pantalla:**
- Se cumplen los criterios: **AUC 0,743 ≥ 0,72** y **recall 0,84 ≥ 0,70**
- Prioridad para Unipamplona: equipos y conectividad + monitoría que reemplace el empleo
- Ética: apoyo voluntario y confidencial, nunca exclusión; correlación no es causalidad
- Futuro: integrar Saber 11 y promedio académico, y validar con un piloto

**Figura:** ninguna, o un resumen visual de los cuatro puntos.

**Guion:**
> Para cerrar: el modelo cumple los criterios de éxito, con un AUC de 0,743 y un recall de 0,84, y ya es
> una herramienta utilizable. Para nuestra sede, la recomendación es priorizar el préstamo de equipos y
> conectividad, y diseñar monitorías que reemplacen el empleo externo.
> Dos advertencias éticas: las alertas deben usarse solo para ofrecer apoyo, de forma voluntaria y
> confidencial, y estas simulaciones muestran asociaciones, no causas, por lo que deben validarse con un
> piloto. Como trabajo futuro, integrar los resultados de Saber 11 y el promedio académico mejoraría la
> predicción. Muchas gracias; quedo atento a sus preguntas.

---

## Preguntas probables y respuestas cortas

- **¿Por qué no usar los puntajes de los módulos?** Porque se conocen solo después del examen; usarlos
  sería fuga de información y el modelo no serviría para anticipar.
- **¿Por qué regresión logística y no un modelo más complejo?** Por interpretabilidad: los Odds Ratios
  explican cada alerta. Un modelo no lineal es trabajo futuro, comparándolo con este.
- **¿El modelo sirve para Unipamplona con solo 65 estudiantes?** Se entrenó con datos nacionales; la
  tasa de riesgo de la sede (50,8 %) no difiere significativamente del resto del país (p = 0,733).
- **¿Por qué la monitoría parcial sube el riesgo?** Controlando edad, estrato y financiación, el modelo
  asigna a "menos de 10 horas" un OR de 1,43 y a "más de 30 horas" uno de 1,13 frente a no trabajar. Es
  una asociación; por eso recomiendo un piloto.
- **¿Qué pasa con los falsos positivos?** Con el umbral de 0,40 hay más alertas, pero el costo es ofrecer
  una tutoría voluntaria, mucho menor que no detectar a un estudiante en riesgo.
