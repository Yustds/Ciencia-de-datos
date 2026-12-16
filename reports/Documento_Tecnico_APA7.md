<div align="center">

**UNIVERSIDAD DE PAMPLONA**
**Sede Villa del Rosario**
**Facultad de Ingenierías y Arquitectura**
**Programa de Ingeniería de Sistemas**

<br>

**Unipamplona SaberPro Analytics: Sistema de Predicción de Riesgo Académico y Simulación de Intervención Estudiantil en las Pruebas Saber Pro**

<br>

Juan Diego Sepúlveda Pallares

<br>

Ciencia de Datos

Proyecto Final

<br>

Villa del Rosario, Norte de Santander, Colombia

Diciembre de 2026

</div>

<div style="page-break-after: always;"></div>

## Resumen

Los resultados de las pruebas Saber Pro inciden en la acreditación de los programas de ingeniería y en
la empleabilidad de sus egresados. Este trabajo construye un sistema de alerta temprana para el
Programa de Ingeniería de Sistemas de la Universidad de Pamplona, Sede Villa del Rosario, siguiendo la
metodología CRISP-DM. Se usaron 10.018 registros oficiales del ICFES (datos.gov.co) de estudiantes de
Ingeniería de Sistemas presencial; tras la limpieza quedaron 9.978 (99,60 %), 65 de ellos de la
Universidad de Pamplona. La variable objetivo identifica a quienes obtienen un puntaje global menor a 150
puntos (47,9 % de la muestra). Las pruebas χ² mostraron que 15 de 16 variables categóricas se asocian con
el riesgo tras la corrección de Bonferroni; las más fuertes fueron el valor de la matrícula
(V = 0,308), el carácter académico de la institución (V = 0,272) y el estrato (V = 0,206). Una regresión
logística con 17 predictores previos al examen, sin fuga de información, alcanzó un ROC-AUC de 0,743 en
prueba (0,730 ± 0,005 en validación cruzada) y un recall de 0,842 con un umbral de 0,40, cumpliendo los
criterios de éxito (AUC ≥ 0,72; recall ≥ 0,70) y sin sobreajuste. Las simulaciones indican que el préstamo
de equipo y conectividad, combinado con una monitoría que sustituya el empleo externo, reduciría la
probabilidad de riesgo del estudiante típico de la sede de 59,1 % a 43,7 %. El sistema se desplegó en una
aplicación web en Streamlit para apoyar la focalización de tutorías y apoyos.

**Palabras clave:** Saber Pro, riesgo académico, regresión logística, CRISP-DM, analítica prescriptiva,
Universidad de Pamplona.

<div style="page-break-after: always;"></div>

## Índice de contenido

- Resumen
- 1. Introducción
  - 1.1 Planteamiento del problema
  - 1.2 Pregunta de negocio y objetivos
- 2. Metodología CRISP-DM
- 3. Recopilación de datos
  - 3.1 Fuente, licencia y carga reproducible
  - 3.2 Población y muestra
  - 3.3 Diccionario de datos
- 4. Análisis exploratorio y limpieza
  - 4.1 Perfil de calidad antes de limpiar
  - 4.2 Decisiones de limpieza
  - 4.3 Log de limpieza y perfil después de limpiar
  - 4.4 Estadística descriptiva
- 5. Visualización y análisis estadístico
  - 5.1 Análisis univariado
  - 5.2 Análisis bivariado
  - 5.3 Análisis multivariado
  - 5.4 Pruebas inferenciales
  - 5.5 Hallazgos principales
- 6. Modelo predictivo
  - 6.1 Selección de variables y prevención de fuga
  - 6.2 Multicolinealidad
  - 6.3 Entrenamiento, validación y comparación con la línea base
  - 6.4 Odds Ratios
  - 6.5 Sobreajuste y limitaciones
- 7. Análisis prescriptivo
  - 7.1 Escenarios contrafactuales
  - 7.2 Sensibilidad del umbral
  - 7.3 Matriz impacto-esfuerzo y KPIs
  - 7.4 Riesgos éticos y sesgos
  - 7.5 Verificación de criterios de éxito
- 8. Conclusiones, limitaciones y trabajo futuro
- Referencias
- Anexo A. Declaración de uso de herramientas de inteligencia artificial generativa

## Índice de tablas

- Tabla 1. Criterios de éxito del proyecto
- Tabla 2. Correspondencia entre las fases de CRISP-DM y el proyecto
- Tabla 3. Ficha técnica de la fuente de datos
- Tabla 4. Diccionario de datos
- Tabla 5. Columnas con valores nulos en los datos crudos
- Tabla 6. Reglas de imputación aplicadas
- Tabla 7. Resumen del log de limpieza
- Tabla 8. Estadística descriptiva de las variables numéricas
- Tabla 9. Prueba χ² de independencia y V de Cramér
- Tabla 10. Pruebas de la edad según la clase de riesgo
- Tabla 11. VIF máximo por variable
- Tabla 12. Métricas del modelo y de la línea base
- Tabla 13. Validación cruzada estratificada (k = 5)
- Tabla 14. Odds Ratios significativos
- Tabla 15. Escenarios contrafactuales
- Tabla 16. Perfil representativo de Unipamplona bajo cada escenario
- Tabla 17. Sensibilidad del umbral de decisión
- Tabla 18. Matriz impacto-esfuerzo
- Tabla 19. KPIs y metas a un año
- Tabla 20. Verificación de los criterios de éxito

## Índice de figuras

- Figura 1. Distribución de la variable objetivo
- Figura 2. Distribución del puntaje global
- Figura 3. Distribución de la edad
- Figura 4. Frecuencias de variables socioeconómicas
- Figura 5. Tasa de riesgo por condiciones socioeconómicas y laborales
- Figura 6. Tasa de riesgo por acceso tecnológico, bienes y financiación
- Figura 7. Tasa de riesgo por género y tipo de institución
- Figura 8. Edad según la clase de riesgo
- Figura 9. Puntaje global por estrato
- Figura 10. Universidad de Pamplona frente al resto del país
- Figura 11. Tasa de riesgo por estrato y horas de trabajo
- Figura 12. Matriz de V de Cramér
- Figura 13. Correlación de Spearman
- Figura 14. Fuerza de asociación de cada predictor con el riesgo
- Figura 15. Edad por horas de trabajo y clase de riesgo
- Figura 16. Matriz de confusión
- Figura 17. Curva ROC
- Figura 18. Odds Ratios significativos
- Figura 19. Escenarios contrafactuales para Unipamplona
- Figura 20. Sensibilidad del umbral de decisión

<div style="page-break-after: always;"></div>

## 1. Introducción

El examen Saber Pro, aplicado por el Instituto Colombiano para la Evaluación de la Educación (ICFES), es
obligatorio para obtener el título profesional en Colombia y evalúa competencias genéricas: razonamiento
cuantitativo, lectura crítica, competencias ciudadanas, comunicación escrita e inglés. Sus resultados se
usan en los procesos de registro calificado y acreditación de alta calidad, y son un insumo para que las
universidades evalúen la calidad de su formación.

La Universidad de Pamplona, Sede Villa del Rosario, atiende una población estudiantil de frontera con
alta participación de estratos 1 y 2, muchos estudiantes que trabajan durante la carrera y acceso
desigual a la tecnología. En este contexto, identificar con anticipación qué estudiantes tienen mayor
probabilidad de un bajo desempeño permite usar mejor recursos escasos como tutorías, monitorías y
préstamo de equipos.

### 1.1 Planteamiento del problema

Hoy los apoyos académicos del programa se asignan de forma general o a demanda, sin un criterio
cuantitativo de priorización. La dirección del programa conoce los resultados de Saber Pro solo después
del examen, cuando ya no es posible intervenir. Además, los datos abiertos del ICFES contienen información
socioeconómica, laboral y tecnológica de los estudiantes que podría anticipar el riesgo, pero no se ha
aprovechado de forma sistemática.

El problema es, entonces, la ausencia de un mecanismo basado en datos que permita (a) estimar el riesgo
de bajo desempeño de cada estudiante antes del examen y (b) comparar el efecto esperado de distintas
intervenciones institucionales.

### 1.2 Pregunta de negocio y objetivos

**Tomador de decisión:** Director del Programa de Ingeniería de Sistemas, con la Oficina de
Autoevaluación y Acreditación.

**Pregunta de negocio:** ¿Qué perfiles socioeconómicos, laborales y tecnológicos de estudiantes de
Ingeniería de Sistemas tienen mayor riesgo de obtener un puntaje global menor a 150 en Saber Pro, y qué
intervenciones institucionales reducirían más ese riesgo?

**Objetivo general:** Desarrollar un sistema de predicción del riesgo de bajo desempeño en Saber Pro y de
simulación de intervenciones para el Programa de Ingeniería de Sistemas de la Universidad de Pamplona.

**Objetivos específicos:**

1. Preparar un conjunto de datos limpio y auditable a partir de los datos abiertos del ICFES.
2. Identificar, mediante análisis exploratorio y pruebas inferenciales, los factores asociados al riesgo.
3. Entrenar y validar un modelo de regresión logística interpretable y sin fuga de información.
4. Simular escenarios de intervención y priorizarlos según su impacto y esfuerzo.
5. Desplegar los resultados en una aplicación web para el tomador de decisión.

**Tabla 1**

*Criterios de éxito del proyecto*

| Tipo | Criterio | Meta |
|---|---|---|
| Analítico | ROC-AUC en el conjunto de prueba | ≥ 0,72 |
| Analítico | Recall de la clase riesgo con el umbral operativo | ≥ 0,70 |
| Analítico | Superar la línea base `DummyClassifier(most_frequent)` | F1 y AUC mayores |
| Analítico | Sin fuga de información ni sobreajuste | Sin columnas `MOD_*`; brecha de AUC < 0,05 |
| Negocio | Simular y priorizar intervenciones | ≥ 3 escenarios y matriz impacto-esfuerzo |
| Negocio | Herramienta utilizable por la dirección | Aplicación web desplegable |

## 2. Metodología CRISP-DM

Se adoptó CRISP-DM (*Cross-Industry Standard Process for Data Mining*; Chapman et al., 2000), un proceso
iterativo de seis fases que parte de la comprensión del negocio y termina en el despliegue. Se eligió
frente a alternativas como KDD o SEMMA por tres razones: (a) hace explícita la fase de comprensión del
negocio, necesaria para traducir la necesidad de la dirección en una variable objetivo; (b) da peso a la
comprensión y preparación de los datos, críticas aquí por los nulos autorreportados y el riesgo de fuga de
información; y (c) incluye el despliegue como fase propia, que en este proyecto es la aplicación web.

**Tabla 2**

*Correspondencia entre las fases de CRISP-DM y el proyecto*

| Fase CRISP-DM | Sección | Actividades y entregables |
|---|---|---|
| 1. Comprensión del negocio | A | Contexto, tomador de decisión, pregunta de negocio, criterios de éxito |
| 2. Comprensión de los datos | B, C, D | Fuente oficial, diccionario de datos, perfil de calidad, análisis exploratorio |
| 3. Preparación de los datos | C | Limpieza, variable objetivo, `edad`, imputación, `log_limpieza.csv` |
| 4. Modelado | E | VIF, pipeline de regresión logística, Odds Ratios |
| 5. Evaluación | E, F | Métricas, validación cruzada, línea base, umbral, criterios de éxito |
| 6. Despliegue | G | `modelo_riesgo_saberpro.joblib`, función `predecir()`, aplicación Streamlit |

La implementación se organizó en módulos reutilizables (`src/preprocesamiento.py`,
`src/analisis_estadistico.py`, `src/modelo.py` y `src/prescriptivo.py`), un cuaderno ejecutable
(`notebook_proyecto_final.ipynb`) y la aplicación `app.py`. Todos usan una semilla fija
(`random_state = 42`), lo que hace reproducibles los resultados aquí reportados.

## 3. Recopilación de datos

### 3.1 Fuente, licencia y carga reproducible

**Tabla 3**

*Ficha técnica de la fuente de datos*

| Atributo | Detalle |
|---|---|
| Entidad | Instituto Colombiano para la Evaluación de la Educación (ICFES) |
| Conjunto | Resultados Saber Pro, competencias genéricas |
| Repositorio | Portal de Datos Abiertos de Colombia (datos.gov.co) |
| Licencia | Licencia Abierta de Datos Públicos de Colombia (uso libre con atribución al ICFES como fuente) |
| Fecha de descarga | Diciembre de 2026 |
| Filtros | Núcleo *Ingeniería de Sistemas, Telemática y Afines*; metodología presencial; periodos 2021-2, 2021-3 y 2022-2 |
| Archivo | `data/raw/saber_pro_raw.csv` (10.018 filas × 57 columnas) |

Los datos se publican bajo la Licencia Abierta de Datos Públicos de Colombia, que permite su uso,
reutilización y redistribución citando al ICFES como fuente. El archivo crudo se versiona en el repositorio y todas las rutas del código son relativas a su raíz, de
modo que cualquier persona puede reproducir el análisis con `pip install -r requirements.txt` y la
ejecución de los cuatro scripts o del cuaderno.

### 3.2 Población y muestra

La **población** son los estudiantes de Ingeniería de Sistemas presencial que presentaron Saber Pro en
Colombia en los periodos 2021-2, 2021-3 y 2022-2. La **muestra cruda** tiene 10.018 registros: 6.780 de
2021-2, 25 de 2021-3 y 3.213 de 2022-2. Tras la limpieza, la **muestra analítica** queda en 9.978 registros
(99,60 %): 6.772 de 2021-2 y 3.206 de 2022-2. Los 25 registros de 2021-3 carecían de toda la información
de financiación de la matrícula y se eliminaron (sección 4.2). La muestra incluye 65 estudiantes de la
Universidad de Pamplona (47 de 2021-2 y 18 de 2022-2).

Como la muestra de la universidad es pequeña, el modelo se entrena con todos los estudiantes del país y
luego se aplica al perfil de Unipamplona. Esta decisión gana potencia estadística a cambio de suponer que
las relaciones entre variables son similares en la sede y en el resto del país.

### 3.3 Diccionario de datos

Se seleccionaron 17 predictores conocidos antes del examen (una variable numérica y 16 categóricas) y la
variable objetivo. Se excluyeron como predictores las variables de alta cardinalidad (nombre de la
institución, departamento de residencia) y las administrativas, que se conservan solo con fines
informativos.

**Tabla 4**

*Diccionario de datos*

| Variable | Columna de origen | Tipo | Descripción | Valores | Nulos crudos |
|---|---|---|---|---|---|
| `edad` | PERIODO, ESTU_FECHANACIMIENTO | Numérica continua | Año del periodo menos año de nacimiento | 18 a 58 años (media 25,3) | 0 |
| `estu_genero` | ESTU_GENERO | Nominal | Género | M, F | 0 |
| `fami_estratovivienda` | FAMI_ESTRATOVIVIENDA | Ordinal | Estrato de la vivienda | Estrato 1 a 6, Sin Estrato, Sin información | 201 |
| `estu_horassemanatrabaja` | ESTU_HORASSEMANATRABAJA | Ordinal | Horas semanales de trabajo | No trabaja, < 10, 11-20, 21-30, > 30, Sin información | 248 |
| `fami_tienecomputador` | FAMI_TIENECOMPUTADOR | Binaria | El hogar tiene computador | Si, No, Sin información | 370 |
| `fami_tieneinternet` | FAMI_TIENEINTERNET | Binaria | El hogar tiene internet | Si, No, Sin información | 204 |
| `fami_tienelavadora` | FAMI_TIENELAVADORA | Binaria | El hogar tiene lavadora | Si, No, Sin información | 403 |
| `fami_tieneautomovil` | FAMI_TIENEAUTOMOVIL | Binaria | La familia tiene automóvil | Si, No, Sin información | 459 |
| `fami_educacionpadre` | FAMI_EDUCACIONPADRE | Ordinal | Nivel educativo del padre | 11 niveles, de Ninguno a Postgrado | 151 |
| `fami_educacionmadre` | FAMI_EDUCACIONMADRE | Ordinal | Nivel educativo de la madre | 11 niveles, de Ninguno a Postgrado | 159 |
| `estu_valormatriculauniversidad` | ESTU_VALORMATRICULAUNIVERSIDAD | Ordinal | Valor de la matrícula semestral | 8 rangos, de No pagó a Más de 7 millones | 37 |
| `estu_pagomatriculabeca` | ESTU_PAGOMATRICULABECA | Binaria | Paga con beca | Si, No | 37 |
| `estu_pagomatriculacredito` | ESTU_PAGOMATRICULACREDITO | Binaria | Paga con crédito | Si, No | 37 |
| `estu_pagomatriculapadres` | ESTU_PAGOMATRICULAPADRES | Binaria | Los padres pagan | Si, No | 37 |
| `estu_pagomatriculapropio` | ESTU_PAGOMATRICULAPROPIO | Binaria | Paga con recursos propios | Si, No | 37 |
| `inst_origen` | INST_ORIGEN | Nominal | Naturaleza de la institución | 5 categorías (oficial o no oficial) | 0 |
| `inst_caracter_academico` | INST_CARACTER_ACADEMICO | Nominal | Carácter académico | Universidad, Inst. universitaria, Inst. tecnológica, Técnica profesional | 0 |
| `riesgo_bajo_desempeno` | 5 columnas MOD_*_PUNT | Binaria (objetivo) | 1 si puntaje global < 150 | 0 = 52,1 %; 1 = 47,9 % | 0 |

*Nota.* El puntaje global es el promedio aritmético de los cinco módulos genéricos. Ni el puntaje global
ni las columnas `MOD_*` se usan como predictores.

## 4. Análisis exploratorio y limpieza

### 4.1 Perfil de calidad antes de limpiar

La función `perfil_calidad()` resume, por columna, el tipo de dato, los nulos, el porcentaje de nulos, los
valores únicos y la moda. Sobre los datos crudos reportó 10.018 filas, 57 columnas, ninguna fila duplicada
y 18 columnas con nulos (10.983 celdas vacías en total). Los cinco puntajes de los módulos genéricos
estaban completos, lo que permitió construir la variable objetivo sin imputar.

**Tabla 5**

*Columnas predictoras con valores nulos en los datos crudos*

| Variable | Nulos | % |
|---|---|---|
| FAMI_TIENEAUTOMOVIL | 459 | 4,58 |
| FAMI_TIENELAVADORA | 403 | 4,02 |
| FAMI_TIENECOMPUTADOR | 370 | 3,69 |
| ESTU_HORASSEMANATRABAJA | 248 | 2,48 |
| FAMI_TIENEINTERNET | 204 | 2,04 |
| FAMI_ESTRATOVIVIENDA | 201 | 2,01 |
| FAMI_EDUCACIONMADRE | 159 | 1,59 |
| FAMI_EDUCACIONPADRE | 151 | 1,51 |
| Cinco variables de matrícula | 37 cada una | 0,37 |

### 4.2 Decisiones de limpieza

1. **Duplicados.** No hubo filas duplicadas exactas ni identificadores `ESTU_CONSECUTIVO` repetidos.
2. **Variable objetivo.** Se calculó `puntaje_global` como el promedio de los cinco módulos (media 151,07)
   y `riesgo_bajo_desempeno = 1` cuando es menor a 150: 4.791 estudiantes (47,8 %) en los datos crudos y
   4.779 (47,9 %) en los limpios.
3. **Edad.** Se calculó como el año del periodo menos el año de nacimiento. La validación de dominio
   (17 a 70 años) eliminó 3 registros imposibles con edades de 0, 1 y 92 años, atribuibles a errores de
   digitación. La regla de Tukey (IQR) detectó 668 valores atípicos por encima de 34,5 años. Se marcaron en
   `edad_atipico_iqr` pero **no se eliminaron**, porque son edades válidas de estudiantes que trabajan o
   retoman sus estudios, un perfil central para la pregunta de negocio.
4. **Anti-fuga de información.** Se descartaron las siete columnas `MOD_*`, que son el propio examen. El
   puntaje global se conserva en el archivo limpio solo para el análisis exploratorio, y la función
   `obtener_X_y()` lo excluye antes de modelar.
5. **Nombres y categorías.** Los nombres se normalizaron a `snake_case`. En las horas de
   trabajo, el valor original "0" (cero horas semanales, tal como lo publica el ICFES) se recodificó como "No trabaja" (1.344 registros) y las categorías "No sabe" y "No Aplica" de
   educación de los padres se unificaron.
6. **Nulos.** Se aplicó una regla explícita según el porcentaje de nulos (Tabla 6).

**Tabla 6**

*Reglas de imputación aplicadas*

| Caso | Regla | Justificación |
|---|---|---|
| 37 filas sin ningún dato de matrícula (las 5 variables a la vez) | Eliminar | Imputar cinco campos simultáneos inventaría un perfil; la pérdida es del 0,37 % |
| Nulos < 1 % | Moda | El efecto sobre la distribución es despreciable |
| Nulos ≥ 1 % (estrato, horas de trabajo, bienes del hogar) | Categoría "Sin información" | Imputar la moda sesgaría la variable (por ejemplo, "No" en automóvil) y la no respuesta puede no ser aleatoria; el modelo estima su efecto |
| Educación de los padres | "No sabe / No aplica" | La no respuesta equivale semánticamente a desconocer el nivel |

### 4.3 Log de limpieza y perfil después de limpiar

Cada transformación se registró en `data/processed/log_limpieza.csv` con la etapa, la acción, la columna,
las filas antes y después, los registros afectados y la justificación. La Tabla 7 resume los 33 pasos.

**Tabla 7**

*Resumen del log de limpieza*

| Paso | Etapa | Acción | Filas antes | Filas después | Afectados |
|---|---|---|---|---|---|
| 1 | Carga | Lectura del CSV original | 10.018 | 10.018 | 0 |
| 2-3 | Duplicados | Filas exactas e identificador | 10.018 | 10.018 | 0 |
| 4-5 | Objetivo | Validar módulos y crear el objetivo | 10.018 | 10.018 | 4.791 en riesgo |
| 6-7 | Edad | Calcular y validar dominio 17-70 | 10.018 | 10.015 | 3 |
| 8 | Edad | Marcar atípicos IQR | 10.015 | 10.015 | 668 |
| 9 | Selección | Descartar `MOD_*` y columnas no usadas | 10.015 | 10.015 | 36 columnas |
| 10-22 | Categorías | `snake_case`, espacios, Si/No, "No trabaja", educación | 10.015 | 10.015 | 1.344 + 499 + 83 + 93 |
| 23 | Nulos | Eliminar filas sin datos de matrícula | 10.015 | 9.978 | 37 |
| 24-31 | Nulos | Imputar "Sin información" o "No sabe / No aplica" | 9.978 | 9.978 | 150 a 458 por variable |
| 32 | Tipos | Ajustar tipos y crear `es_unipamplona` | 9.978 | 9.978 | 65 |
| 33 | Exportación | Dataset final | 10.018 | 9.978 | 40 |

El perfil de calidad posterior confirmó 9.978 filas, 25 columnas, cero nulos y cero duplicados. El
archivo final es `data/processed/saber_pro_limpio.csv`.

### 4.4 Estadística descriptiva

**Tabla 8**

*Estadística descriptiva de las variables numéricas (n = 9.978)*

| Estadístico | Edad (años) | Puntaje global (puntos) |
|---|---|---|
| Media | 25,34 | 151,07 |
| Mediana (Q2) | 24 | 151,20 |
| Moda | 22 | 162,40 |
| Desviación estándar | 5,12 | 27,04 |
| Coeficiente de variación | 20,2 % | 17,9 % |
| Mínimo / Máximo | 18 / 58 | 19,8 / 266,6 |
| Q1 / Q3 | 22 / 27 | 133,05 / 169,20 |
| IQR | 5 | 36,15 |
| Límites IQR | [14,5; 34,5] | [78,8; 223,4] |
| Asimetría | 2,09 | −0,03 |
| Curtosis (exceso) | 5,29 | 0,48 |

La edad tiene una fuerte asimetría positiva y colas pesadas: la mayoría presenta la prueba entre los 22 y
27 años, pero hay un grupo amplio de estudiantes mayores. El puntaje global es casi simétrico y cercano a
la normalidad, con media y mediana prácticamente iguales al umbral de 150, lo que explica el balance
entre las dos clases.

## 5. Visualización y análisis estadístico

Todas las figuras se generaron con `src/analisis_estadistico.py` y se guardaron en `reports/figures/` a
300 DPI.

### 5.1 Análisis univariado

**Figura 1**

*Distribución de la variable objetivo*

![Figura 1. Distribución de la variable objetivo](figures/01_univ_distribucion_objetivo.png)

El 52,1 %
(5.199) de los estudiantes obtiene un desempeño satisfactorio y el 47,9 % (4.779) está en riesgo. Las
clases están casi balanceadas (razón 1,09 : 1), por lo que no se necesita sobremuestreo; basta con
`class_weight = 'balanced'`.

**Figura 2**

*Distribución del puntaje global*

![Figura 2. Distribución del puntaje global](figures/02_univ_hist_puntaje_global.png)

La distribución es
unimodal y simétrica, con media de 151,1 puntos, muy próxima al umbral de 150. Esto implica que una
fracción considerable de estudiantes se ubica cerca del límite entre clases.

**Figura 3**

*Distribución de la edad*

![Figura 3. Distribución de la edad](figures/03_univ_edad_hist_boxplot.png)

La edad se concentra entre 22
y 27 años, con media de 25,3 y mediana de 24. El boxplot muestra los 668 valores atípicos por encima de
34,5 años, conservados por ser válidos.

**Figura 4**

*Frecuencias de variables socioeconómicas*

![Figura 4. Frecuencias de variables socioeconómicas](figures/04_univ_frecuencias_categoricas.png)

El
85,5 % pertenece a los estratos 1 a 3; el 47,2 % trabaja más de 30 horas semanales; el 82,8 % son
hombres; y el 92,3 % tiene computador en el hogar.

### 5.2 Análisis bivariado

**Figura 5**

*Tasa de riesgo por condiciones socioeconómicas y laborales*

![Figura 5. Tasa de riesgo por condiciones socioeconómicas y laborales](figures/05_biv_riesgo_socioeconomico.png)

El riesgo baja de forma casi monótona con el estrato: 61,0 % en
estrato 1, 52,8 % en estrato 2, 43,6 % en estrato 3, 26,8 % en estrato 4 y 19,8 % en estrato 6. Quienes
no trabajan tienen un riesgo de 33,1 %, frente a valores entre 48,9 % y 53,8 % para cualquier nivel de
trabajo. El riesgo también disminuye con la educación de los padres: del 65,6 % cuando el padre no tiene
educación al 24,3 % cuando tiene posgrado.

**Figura 6**

*Tasa de riesgo por acceso tecnológico, bienes y financiación*

![Figura 6. Tasa de riesgo por acceso tecnológico, bienes y financiación](figures/06_biv_riesgo_tecnologia_matricula.png)

Sin computador, el riesgo es de 67,8 % frente a 46,3 % con
computador; sin internet, 67,0 % frente a 46,6 %. Por valor de matrícula, el riesgo máximo aparece entre
1 y 2,5 millones (63,2 %) y el mínimo en matrículas de más de 7 millones (10,1 %).

**Figura 7**

*Tasa de riesgo por género y tipo de institución*

![Figura 7. Tasa de riesgo por género y tipo de institución](figures/07_biv_riesgo_institucional.png)

Las
instituciones técnicas profesionales tienen un riesgo de 73,3 %, frente a 36,8 % en las universidades. Las
diferencias por género son pequeñas (52,0 % en mujeres y 47,0 % en hombres).

**Figura 8**

*Edad según la clase de riesgo*

![Figura 8. Edad según la clase de riesgo](figures/08_biv_edad_vs_riesgo.png)

Los estudiantes en riesgo
son algo mayores (mediana de 24 frente a 23 años) y tienen una distribución más dispersa.

**Figura 9**

*Puntaje global por estrato*

![Figura 9. Puntaje global por estrato](figures/09_biv_puntaje_por_estrato.png)

La mediana del puntaje
pasa de 141,9 puntos en estrato 1 y 148,0 en estrato 2 a 154,2 en estrato 3, y llega a 181,6 en estrato 6;
es decir, supera el umbral de 150 a partir del estrato 3.

**Figura 10**

*Universidad de Pamplona frente al resto del país*

![Figura 10. Universidad de Pamplona frente al resto del país](figures/10_biv_unipamplona_vs_pais.png)

Los
65 estudiantes de Unipamplona tienen una tasa de riesgo de 50,8 % y un puntaje promedio de 147,0, frente a
47,9 % y 151,1 en el resto del país.

### 5.3 Análisis multivariado

**Figura 11**

*Tasa de riesgo por estrato y horas de trabajo*

![Figura 11. Tasa de riesgo por estrato y horas de trabajo](figures/11_multi_heatmap_estrato_horas.png)

La interacción muestra que el estrato domina: en estrato 1 el riesgo supera el 54 % en cualquier nivel de
trabajo y llega al 66,2 % entre quienes trabajan de 11 a 20 horas; en estrato 4 baja al 12,7 % entre
quienes no trabajan.

**Figura 12**

*Matriz de V de Cramér*

![Figura 12. Matriz de V de Cramér](figures/12_multi_matriz_cramer_v.png)

Las asociaciones más altas entre
predictores se dan entre estrato, internet, computador, lavadora y automóvil (V entre 0,46 y 0,71). Esto
anticipa la multicolinealidad tratada en la sección 6.2.

**Figura 13**

*Correlación de Spearman*

![Figura 13. Correlación de Spearman](figures/13_multi_correlacion_spearman.png)

Con las variables
ordinales codificadas, el estrato, la educación de los padres y el valor de la matrícula se correlacionan
positivamente entre sí y negativamente con el riesgo.

**Figura 14**

*Fuerza de asociación de cada predictor con el riesgo*

![Figura 14. Fuerza de asociación de cada predictor con el riesgo](figures/14_multi_ranking_asociacion.png)

Ordena las 16 variables por su V de Cramér y distingue las significativas tras Bonferroni.

**Figura 15**

*Edad por horas de trabajo y clase de riesgo*

![Figura 15. Edad por horas de trabajo y clase de riesgo](figures/15_multi_edad_horas_riesgo.png)

La edad
aumenta con las horas de trabajo, y en cada nivel de trabajo los estudiantes en riesgo tienden a ser
mayores. Esto sugiere que edad y trabajo comparten información, lo que el modelo multivariado separa.

### 5.4 Pruebas inferenciales

**Prueba χ² de independencia.** Para cada variable categórica se contrastó H₀: la variable es
independiente de `riesgo_bajo_desempeno`, con α = 0,05 y corrección de Bonferroni para 16 comparaciones.
El tamaño del efecto se midió con la V de Cramér (Cohen, 1988). En ningún caso hubo celdas con
frecuencias esperadas menores a 5.

**Tabla 9**

*Prueba χ² de independencia y V de Cramér*

| Variable | χ² | gl | p | V de Cramér | Mayor riesgo | Menor riesgo |
|---|---|---|---|---|---|---|
| Valor de la matrícula | 944,50 | 7 | 1,18 × 10⁻¹⁹⁹ | 0,308 | 1 a 2,5 millones (63,2 %) | > 7 millones (10,1 %) |
| Carácter académico | 736,35 | 3 | 2,75 × 10⁻¹⁵⁹ | 0,272 | Técnica profesional (73,3 %) | Universidad (36,8 %) |
| Estrato | 423,91 | 7 | 1,77 × 10⁻⁸⁷ | 0,206 | Sin estrato (64,7 %) | Estrato 6 (19,8 %) |
| Educación de la madre | 403,46 | 10 | 1,73 × 10⁻⁸⁰ | 0,201 | Ninguno (64,4 %) | Posgrado (28,2 %) |
| Educación del padre | 398,34 | 10 | 2,12 × 10⁻⁷⁹ | 0,200 | Ninguno (65,6 %) | Posgrado (24,3 %) |
| Tiene automóvil | 210,02 | 2 | 2,48 × 10⁻⁴⁶ | 0,145 | Sin información (67,3 %) | Sí (38,7 %) |
| Paga con recursos propios | 184,38 | 1 | 5,36 × 10⁻⁴² | 0,136 | Sí (55,4 %) | No (41,7 %) |
| Horas de trabajo | 152,31 | 5 | 4,30 × 10⁻³¹ | 0,124 | Sin información (58,7 %) | No trabaja (33,1 %) |
| Tiene lavadora | 149,69 | 2 | 3,12 × 10⁻³³ | 0,122 | Sin información (66,9 %) | Sí (45,3 %) |
| Tiene computador | 117,26 | 2 | 3,44 × 10⁻²⁶ | 0,108 | No (67,8 %) | Sí (46,3 %) |
| Tiene internet | 90,04 | 2 | 2,80 × 10⁻²⁰ | 0,095 | No (67,0 %) | Sí (46,6 %) |
| Paga con beca | 79,79 | 1 | 4,16 × 10⁻¹⁹ | 0,090 | No (50,7 %) | Sí (40,8 %) |
| Origen de la institución | 46,85 | 4 | 1,64 × 10⁻⁹ | 0,069 | No oficial - corporación (52,2 %) | Oficial municipal (41,8 %) |
| Padres pagan | 31,86 | 1 | 1,66 × 10⁻⁸ | 0,057 | No (50,5 %) | Sí (44,8 %) |
| Género | 13,87 | 1 | 1,96 × 10⁻⁴ | 0,038 | F (52,0 %) | M (47,0 %) |
| Paga con crédito | 7,40 | 1 | 6,54 × 10⁻³ | 0,027 | Sí (50,1 %) | No (47,0 %) |

*Nota.* Todas las variables son significativas a α = 0,05; 15 de 16 lo son tras Bonferroni (el pago con
crédito no lo es, p ajustado = 0,105). Con n ≈ 10.000 casi cualquier diferencia resulta significativa, por
lo que la V de Cramér es la medida relevante: una asociación moderada (valor de la matrícula) y el resto
débiles o despreciables.

**Edad frente al riesgo.** Antes de comparar medias se verificaron los supuestos. Las pruebas de
Kolmogorov-Smirnov y D'Agostino-Pearson rechazaron la normalidad en ambos grupos (p < 10⁻¹⁴⁰), y la
prueba de Levene (Brown-Forsythe) rechazó la igualdad de varianzas (F = 124,29; p = 1,07 × 10⁻²⁸). Por ello
se reporta la t de Welch y, como prueba de referencia, la U de Mann-Whitney (Mann y Whitney, 1947).

**Tabla 10**

*Pruebas de la edad según la clase de riesgo*

| Prueba | Estadístico | p | Resultado | Tamaño del efecto |
|---|---|---|---|---|
| Kolmogorov-Smirnov (cada grupo) | 0,225 y 0,183 | < 10⁻¹⁴⁰ | No normal | - |
| D'Agostino-Pearson (cada grupo) | 2.844,8 y 1.616,5 | < 0,001 | No normal | - |
| Levene (Brown-Forsythe) | 124,29 | 1,07 × 10⁻²⁸ | Varianzas distintas | - |
| t de Welch | 18,14 | 2,50 × 10⁻⁷² | Rechaza H₀ (26,30 vs. 24,45 años) | d de Cohen = 0,366 |
| U de Mann-Whitney | 15.711.183 | 1,86 × 10⁻¹¹⁷ | Rechaza H₀ (medianas 24 vs. 23) | r biserial = 0,265 |

La edad es significativamente mayor en el grupo en riesgo, con un efecto pequeño.

### 5.5 Hallazgos principales

1. **Los factores estructurales dominan.** Los más asociados con el riesgo son el valor de la matrícula
   (V = 0,308), el carácter académico de la institución (V = 0,272) y el estrato (V = 0,206); 15 de 16
   predictores son significativos tras Bonferroni.
2. **Brecha socioeconómica.** El 61,0 % de los estudiantes de estrato 1 (n = 1.568) está en riesgo,
   frente al 22,4 % en los estratos 5 y 6 (n = 335).
3. **Carga laboral y brecha digital.** Quienes trabajan más de 30 horas (47 % de la muestra) tienen un
   riesgo de 49,1 %, frente a 33,1 % de quienes no trabajan; sin computador el riesgo es de 67,8 %, frente a
   46,3 % con computador. Ambos factores son susceptibles de intervención institucional.
4. **Edad.** Los estudiantes en riesgo son mayores (26,3 frente a 24,5 años; Mann-Whitney p = 1,86 × 10⁻¹¹⁷),
   aunque el efecto es pequeño (d = 0,37; r = 0,26).
5. **Unipamplona.** Sus 65 estudiantes tienen un riesgo de 50,8 %, frente a 47,9 % en el resto del país,
   pero la diferencia no es significativa (χ² p = 0,733). Esto respalda aplicar a la sede el modelo
   entrenado con datos nacionales.

## 6. Modelo predictivo

### 6.1 Selección de variables y prevención de fuga

El modelo usa exclusivamente los 17 predictores de la Tabla 4, todos conocidos antes del examen. La
función `obtener_X_y()` elimina `puntaje_global` y cualquier columna `MOD_*`, y el script verifica con una
aserción que ninguna columna con fuga llegue a la matriz de diseño. Incluir los puntajes de los módulos
produciría un AUC cercano a 1, pero el modelo sería inútil, porque esa información solo existe después del
examen.

### 6.2 Multicolinealidad

Se calculó el factor de inflación de la varianza (VIF) sobre la matriz de variables indicadoras
(`drop_first`). Como categorías de referencia se usaron niveles interpretables: Estrato 1, No trabaja,
tener computador e internet, educación "Secundaria completa" (la moda), Universidad y Oficial Nacional.
Usar como referencia una categoría pequeña, como "Ninguno" (n = 90), inflaba artificialmente el VIF de
las demás dummies educativas por encima de 26.

**Tabla 11**

*VIF máximo por variable original*

| Variable | VIF máximo inicial | Observación |
|---|---|---|
| Estrato | 16,95 | Categoría "Sin información" |
| Tiene internet | 16,10 | Categoría "Sin información" |
| Tiene lavadora | 12,04 | Categoría "Sin información" |
| Tiene computador | 9,03 | Categoría "Sin información" |
| Tiene automóvil | 5,66 | - |
| Valor de la matrícula | 5,16 | - |
| Resto de variables | ≤ 3,89 | Aceptable |

Los VIF altos se debían a unas 195 personas que dejaron en blanco todo el bloque de hogar, de modo que sus
dummies "Sin información" eran casi idénticas. No había colinealidad perfecta. Para la estimación
inferencial con `statsmodels` esas cinco dummies se fusionaron en un único indicador,
`sin_informacion_hogar`, y el VIF máximo bajó a 5,16, sin dummies por encima de 10. El pipeline predictivo
conserva las variables originales, porque la regularización L2 de `LogisticRegression` estabiliza los
coeficientes.

### 6.3 Entrenamiento, validación y comparación con la línea base

Los datos se dividieron en 80 % para entrenamiento (7.982 filas) y 20 % para prueba (1.996 filas), de forma
estratificada (47,9 % de riesgo en ambos). Se construyó un `Pipeline` de scikit-learn (Pedregosa et al.,
2011) con un `ColumnTransformer` que aplica `StandardScaler` a la edad y
`OneHotEncoder(drop = 'first', handle_unknown = 'ignore')` a las categóricas, seguido de
`LogisticRegression(max_iter = 1000, class_weight = 'balanced', random_state = 42)`. La regresión logística
se eligió por su interpretabilidad a través de los Odds Ratios (Hosmer et al., 2013), requisito para que la
dirección del programa entienda y confíe en las alertas.

**Tabla 12**

*Métricas del modelo y de la línea base (umbral 0,50)*

| Conjunto | Accuracy | Precision | Recall | F1 | ROC-AUC |
|---|---|---|---|---|---|
| Modelo, entrenamiento | 0,675 | 0,652 | 0,688 | 0,670 | 0,737 |
| Modelo, prueba | 0,672 | 0,650 | 0,683 | 0,666 | **0,743** |
| Línea base (most_frequent), prueba | 0,521 | 0,000 | 0,000 | 0,000 | 0,500 |

La línea base siempre predice la clase mayoritaria ("Satisfactorio"): logra un accuracy de 0,521 pero no
detecta a ningún estudiante en riesgo. El modelo la supera en 0,153 de accuracy, 0,666 de F1 y 0,243 de
AUC. La matriz de confusión en prueba (Figura 16) tiene 688 verdaderos
negativos, 352 falsos positivos, 303 falsos negativos y 653 verdaderos positivos, con una especificidad de
0,662 y una sensibilidad de 0,683. La curva ROC (Figura 17) queda claramente
por encima de la diagonal de la línea base en todo el rango.

**Figura 16**

*Matriz de confusión en el conjunto de prueba (umbral 0,50)*

![Figura 16. Matriz de confusión en el conjunto de prueba (umbral 0,50)](figures/16_modelo_matriz_confusion.png)

**Figura 17**

*Curva ROC del modelo y de la línea base*

![Figura 17. Curva ROC del modelo y de la línea base](figures/17_modelo_curva_roc.png)


**Tabla 13**

*Validación cruzada estratificada (k = 5) sobre los 9.978 registros*

| Pliegue | Accuracy | Precision | Recall | F1 | ROC-AUC |
|---|---|---|---|---|---|
| 1 | 0,665 | 0,644 | 0,675 | 0,659 | 0,728 |
| 2 | 0,660 | 0,635 | 0,682 | 0,658 | 0,727 |
| 3 | 0,674 | 0,654 | 0,678 | 0,666 | 0,740 |
| 4 | 0,666 | 0,640 | 0,689 | 0,664 | 0,730 |
| 5 | 0,672 | 0,651 | 0,681 | 0,665 | 0,727 |
| **Media ± DE** | 0,668 ± 0,005 | 0,646 ± 0,007 | 0,681 ± 0,006 | 0,663 ± 0,003 | **0,730 ± 0,005** |

La baja dispersión entre pliegues indica que el desempeño es estable y no depende de una partición
particular. La línea base obtuvo un AUC de 0,500 en todos los pliegues.

### 6.4 Odds Ratios

El modelo inferencial se ajustó con `statsmodels.Logit` (Seabold y Perktold, 2010) sobre el conjunto de
entrenamiento, con la edad estandarizada. El modelo es globalmente significativo (prueba de razón de
verosimilitud p = 7,99 × 10⁻²⁷²), con un pseudo R² de McFadden de 0,134 y un AIC de 9.689,2.

**Tabla 14**

*Odds Ratios significativos (p < 0,05)*

| Término (frente a la referencia) | OR | IC 95 % | p |
|---|---|---|---|
| Carácter: Técnica profesional (vs. Universidad) | 2,31 | [1,78; 2,99] | < 0,001 |
| Sin información en el bloque de hogar | 2,29 | [1,70; 3,10] | < 0,001 |
| Carácter: Institución tecnológica | 2,10 | [1,67; 2,64] | < 0,001 |
| Trabaja entre 11 y 20 horas (vs. No trabaja) | 1,75 | [1,44; 2,13] | < 0,001 |
| Carácter: Institución universitaria | 1,74 | [1,53; 1,97] | < 0,001 |
| Trabaja menos de 10 horas | 1,43 | [1,17; 1,75] | 0,001 |
| Origen: No oficial - corporación (vs. Oficial nacional) | 1,40 | [1,14; 1,70] | 0,001 |
| Matrícula de 1 a 2,5 millones (vs. No pagó) | 1,39 | [1,10; 1,76] | 0,005 |
| Sin computador (vs. Sí) | 1,37 | [1,04; 1,80] | 0,025 |
| Trabaja entre 21 y 30 horas | 1,37 | [1,12; 1,67] | 0,003 |
| Origen: No oficial - fundación | 1,31 | [1,07; 1,61] | 0,009 |
| Sin lavadora (vs. Sí) | 1,31 | [1,12; 1,53] | 0,001 |
| Edad (por cada desviación estándar, ~5 años) | 1,22 | [1,15; 1,30] | < 0,001 |
| Género femenino (vs. Masculino) | 1,17 | [1,03; 1,34] | 0,015 |
| Los padres pagan la matrícula | 1,17 | [1,04; 1,31] | 0,007 |
| Paga con beca | 0,84 | [0,75; 0,94] | 0,003 |
| Estrato 2 (vs. Estrato 1) | 0,81 | [0,70; 0,94] | 0,005 |
| Educación de la madre: Posgrado (vs. Secundaria completa) | 0,77 | [0,60; 0,98] | 0,036 |
| Educación del padre: Profesional incompleta | 0,74 | [0,57; 0,97] | 0,028 |
| Origen: Oficial municipal | 0,74 | [0,58; 0,95] | 0,016 |
| Educación del padre: Posgrado | 0,68 | [0,52; 0,89] | 0,004 |
| Estrato 5 | 0,64 | [0,43; 0,94] | 0,023 |
| Estrato 3 | 0,63 | [0,54; 0,74] | < 0,001 |
| Horas de trabajo: Sin información | 0,53 | [0,33; 0,84] | 0,007 |
| Estrato 4 | 0,43 | [0,34; 0,55] | < 0,001 |
| Matrícula de más de 7 millones | 0,20 | [0,14; 0,29] | < 0,001 |

*Nota.* Un OR mayor que 1 multiplica las odds de riesgo frente a la categoría de referencia, manteniendo
constantes las demás variables. La Figura 18 muestra los 20 de mayor
efecto con sus intervalos.

**Figura 18**

*Odds Ratios significativos con intervalos de confianza del 95 %*

![Figura 18. Odds Ratios significativos con intervalos de confianza del 95 %](figures/18_modelo_odds_ratios.png)


**Interpretación.** Estudiar en una institución técnica profesional multiplica por 2,31 las odds de riesgo
frente a una universidad; pagar una matrícula de más de 7 millones las reduce en un 80 %; y el estrato 4 las
reduce en un 57 % frente al estrato 1. No tener computador las aumenta un 37 %. En cuanto al trabajo,
**cualquier nivel de empleo aumenta el riesgo frente a no trabajar**, pero trabajar más de 30 horas no
resulta significativamente distinto de no trabajar una vez controladas la edad, el estrato y la
financiación (OR = 1,13; IC [0,96; 1,35]). Esto se explica porque los estudiantes que trabajan jornada
completa son mayores y suelen autofinanciarse, variables que ya capturan parte de su riesgo. Este matiz es
clave para el análisis prescriptivo.

### 6.5 Sobreajuste y limitaciones

**Sobreajuste.** Las brechas entre entrenamiento y prueba son mínimas: 0,001 en accuracy, 0,004 en F1 y
−0,006 en AUC (el AUC de prueba es incluso algo mayor). Junto con la baja dispersión de la validación
cruzada, esto indica que el modelo no está sobreajustado, lo esperable en un modelo lineal regularizado con
casi 8.000 observaciones de entrenamiento.

**Balance de clases.** Con 47,9 % frente a 52,1 %, el desbalance es leve. El uso de
`class_weight = 'balanced'` evita que el modelo favorezca a la clase mayoritaria sin necesidad de técnicas
de remuestreo como SMOTE.

**Limitaciones.**

1. La capacidad discriminativa es moderada (AUC = 0,743): las variables socioeconómicas explican solo una
   parte del desempeño. Faltan predictores académicos previos (resultados Saber 11, promedio de carrera)
   que no están en el conjunto de datos.
2. Las relaciones son asociativas, no causales; puede haber sesgo de variables omitidas.
3. El umbral de 150 puntos dicotomiza un puntaje continuo, de modo que estudiantes con 149 y 151 puntos
   quedan en clases distintas.
4. Se supone linealidad en el logit para la edad y efectos aditivos, sin interacciones como estrato ×
   trabajo.
5. Los datos son autorreportados, con no respuesta, y la muestra de Unipamplona es pequeña (65
   estudiantes).
6. El modelo se entrenó con datos de 2021 y 2022 y debe recalibrarse con cada nuevo periodo.

## 7. Análisis prescriptivo

### 7.1 Escenarios contrafactuales

Se simuló qué pasaría con la probabilidad de riesgo si la universidad modificara variables que puede
controlar, manteniendo constantes las demás características de cada estudiante y recalculando la
predicción con el pipeline entrenado.

**Tabla 15**

*Escenarios contrafactuales: cambio en la probabilidad media de los estudiantes intervenidos*

| Escenario | Unipamplona: n | Antes | Después | Cambio | Nacional: n | Cambio |
|---|---|---|---|---|---|---|
| E1a. Monitoría parcial: de > 30 h a < 10 h | 13 | 42,0 % | 47,2 % | **+5,2 pp** | 4.710 | +4,6 pp |
| E1b. Monitoría completa: de > 30 h a No trabaja | 13 | 42,0 % | 39,0 % | −3,0 pp | 4.710 | −2,8 pp |
| E2. Préstamo de equipo y conectividad | 12 | 55,7 % | 50,0 % | **−5,6 pp** | 1.066 | −6,0 pp |
| E3. Combinado (E1a + E2) | 24 | 48,1 % | 48,1 % | 0,0 pp | 5.419 | +2,8 pp |
| E3b. Combinado (E1b + E2) | 24 | 48,1 % | 43,7 % | −4,5 pp | 5.419 | −3,6 pp |

*Nota.* pp = puntos porcentuales. El escenario E2 aplica a quienes no tienen computador o internet, o no
respondieron esas preguntas.

**Tabla 16**

*Estudiante representativo de Unipamplona bajo cada escenario*

| Escenario | Probabilidad de riesgo | Cambio |
|---|---|---|
| Perfil base: 23 años, estrato 1, trabaja más de 30 h, sin computador ni internet | 59,1 % | - |
| E1a. Monitoría parcial (< 10 h) | 64,3 % | +5,1 pp |
| E1b. Monitoría completa (no trabaja) | 55,9 % | −3,2 pp |
| E2. Equipo y conectividad | 46,9 % | −12,2 pp |
| E3. Combinado (E1a + E2) | 52,4 % | −6,8 pp |
| **E3b. Combinado (E1b + E2)** | **43,7 %** | **−15,4 pp** |

*Nota.* El perfil base usa la moda de cada variable entre los estudiantes de Unipamplona y la mediana de
edad, fijando las condiciones de trabajo y tecnología del escenario.

La Figura 19 resume la Tabla 15. Tres conclusiones se desprenden:

**Figura 19**

*Escenarios contrafactuales para los estudiantes de Unipamplona*

![Figura 19. Escenarios contrafactuales para los estudiantes de Unipamplona](figures/19_prescriptivo_escenarios.png)


1. **El préstamo de equipo y conectividad es la intervención individual más efectiva.** Para el
   estudiante típico de la sede reduce el riesgo de 59,1 % a 46,9 %.
2. **Reducir parcialmente la jornada no ayuda según el modelo.** Pasar de más de 30 horas a menos de
   10 horas aumenta la probabilidad estimada, porque el modelo asigna a "menos de 10 horas" un OR mayor
   (1,43) que a "más de 30 horas" (1,13). El beneficio aparece solo si el apoyo libera por completo al
   estudiante del empleo externo.
3. **La combinación de monitoría completa y equipo** lleva al estudiante típico de 59,1 % a 43,7 %, una
   reducción relativa del 26 %.

### 7.2 Sensibilidad del umbral

El umbral por defecto de 0,50 no es necesariamente el mejor para una alerta temprana, donde dejar sin
apoyo a un estudiante en riesgo (falso negativo) cuesta más que ofrecer una tutoría a quien no la
necesitaba (falso positivo).

**Tabla 17**

*Sensibilidad del umbral de decisión en el conjunto de prueba (n = 1.996)*

| Umbral | Precision | Recall | F1 | % alertados | Falsos negativos | Falsos positivos |
|---|---|---|---|---|---|---|
| 0,30 | 0,554 | 0,942 | 0,698 | 81,4 | 55 | 724 |
| 0,35 | 0,578 | 0,899 | 0,704 | 74,4 | 97 | 627 |
| **0,40** | **0,601** | **0,842** | **0,702** | **67,1** | **151** | **534** |
| 0,45 | 0,626 | 0,769 | 0,690 | 58,8 | 221 | 439 |
| 0,50 | 0,650 | 0,683 | 0,666 | 50,4 | 303 | 352 |
| 0,55 | 0,680 | 0,598 | 0,637 | 42,1 | 384 | 269 |
| 0,60 | 0,716 | 0,503 | 0,591 | 33,7 | 475 | 191 |
| 0,65 | 0,727 | 0,371 | 0,492 | 24,4 | 601 | 133 |
| 0,70 | 0,751 | 0,274 | 0,402 | 17,5 | 694 | 87 |

Se eligió como umbral operativo **0,40**, el más alto que mantiene un recall de al menos 0,80 (meta
operativa más exigente que el criterio de éxito de 0,70). Frente a 0,50, el recall sube de 0,683 a 0,842 y
los falsos negativos bajan de 303 a 151, a cambio de que la precision pase de 0,650 a 0,601. El F1 se
mantiene prácticamente en su máximo (0,702 frente a 0,704 con 0,35). La Figura 20 muestra el cruce entre precision y recall.

**Figura 20**

*Sensibilidad del umbral de decisión en el conjunto de prueba*

![Figura 20. Sensibilidad del umbral de decisión en el conjunto de prueba](figures/20_prescriptivo_sensibilidad_umbral.png)


### 7.3 Matriz impacto-esfuerzo y KPIs

**Tabla 18**

*Matriz impacto-esfuerzo*

| Prioridad | Intervención | Impacto estimado | Impacto | Esfuerzo | Cuadrante |
|---|---|---|---|---|---|
| 1 | Ajustar el umbral de alerta a 0,40 | Recall de 0,68 a 0,84 | Alto | Bajo | Victoria rápida |
| 2 | Préstamo de portátiles y plan de datos | −5,6 pp en intervenidos | Medio | Medio | Victoria rápida |
| 3 | Tutorías focalizadas a estudiantes con alerta | Atiende a la población en riesgo | Alto | Medio | Proyecto estratégico |
| 4 | Monitoría de dedicación completa | −3,0 pp en intervenidos | Medio | Alto | Proyecto estratégico |
| 5 | Paquete combinado (monitoría completa + equipo) | −4,5 pp en intervenidos | Alto | Alto | Proyecto estratégico |
| 6 | Monitoría parcial (de > 30 h a < 10 h) | +5,2 pp | Bajo | Alto | Evitar o replantear |

**Tabla 19**

*KPIs y metas a un año*

| KPI | Línea base | Meta a 1 año | Fuente |
|---|---|---|---|
| Estudiantes de Unipamplona con puntaje global < 150 | 50,8 % | ≤ 45,8 % (−5 pp) | Resultados ICFES del siguiente periodo |
| Recall de la alerta temprana | 0,68 (umbral 0,50) | ≥ 0,80 | Predicción frente a resultado real |
| Cobertura de tutoría en estudiantes con alerta | Sin programa focalizado | ≥ 80 % de los alertados | Registro de asistencia |
| Estudiantes sin computador o internet con equipo asignado | 12 estudiantes sin acceso | 100 % atendidos | Inventario de préstamo |
| Puntaje global promedio de la cohorte | 147,0 puntos | +5 puntos | Resultados ICFES |
| AUC del modelo recalibrado | 0,743 | ≥ 0,72 | Reentrenamiento anual |

### 7.4 Riesgos éticos y sesgos

1. **Correlación no es causalidad.** Los escenarios son simulaciones del modelo, no efectos causales
   demostrados. Antes de escalar cualquier programa debe validarse con un piloto que compare un grupo
   intervenido con uno de comparación.
2. **Estigmatización socioeconómica.** El estrato, la educación de los padres o el tipo de institución
   no dependen del estudiante. La alerta solo debe usarse para ofrecer apoyo voluntario, nunca para
   restringir admisiones, becas o cupos.
3. **Confidencialidad.** La probabilidad individual solo debe conocerla la dirección del programa y
   bienestar universitario; no se publica ni se comunica como una etiqueta de "bajo rendimiento".
4. **Equidad.** En cada periodo debe revisarse que el recall sea similar por género y estrato para que
   ningún grupo quede sistemáticamente sin apoyo. La categoría "Sin información" (OR = 2,29) indica que la
   no respuesta es en sí un factor de riesgo y no debe penalizarse.
5. **Transparencia y supervisión humana.** El estudiante puede conocer qué factores pesan en su alerta,
   y la decisión de intervenir la toma una persona.
6. **Protección de datos.** Se usan datos anonimizados del ICFES con fines académicos e
   institucionales, conforme a la Ley 1581 de 2012.

### 7.5 Verificación de criterios de éxito

**Tabla 20**

*Verificación de los criterios de éxito*

| Criterio | Meta | Resultado | Estado |
|---|---|---|---|
| Sin fuga de información | Sin `MOD_*` ni puntaje global | 17 predictores previos al examen | Cumple |
| ROC-AUC en prueba | ≥ 0,72 | 0,743 | Cumple |
| ROC-AUC en validación cruzada | ≥ 0,72 | 0,730 ± 0,005 | Cumple |
| Recall con el umbral operativo | ≥ 0,70 | 0,842 (umbral 0,40) | Cumple |
| Superar la línea base | F1 y AUC mayores | F1 0,666 vs. 0; AUC 0,743 vs. 0,500 | Cumple |
| Sin sobreajuste | Brecha de AUC < 0,05 | −0,006 | Cumple |
| Interpretabilidad | Odds Ratios con IC 95 % y p | `odds_ratios.csv` | Cumple |
| Escenarios simulados | ≥ 3 | 5 escenarios | Cumple |
| Despliegue | Modelo serializado y aplicación web | `.joblib` y `app.py` | Cumple |

Se cumplen los nueve criterios. El proyecto se desplegó en una aplicación web en Streamlit con cuatro
pestañas: panorama descriptivo, modelo y factores de riesgo, diagnóstico individual mediante `predecir()`
con el umbral de 0,40, y simulador de políticas de monitoría y préstamo de equipos para Unipamplona.

## 8. Conclusiones, limitaciones y trabajo futuro

**Conclusiones.**

1. Es posible anticipar el riesgo de bajo desempeño en Saber Pro con información disponible antes del
   examen: el modelo alcanza un ROC-AUC de 0,743 y, con un umbral de 0,40, identifica al 84 % de los
   estudiantes que efectivamente obtienen menos de 150 puntos.
2. El riesgo está dominado por factores estructurales (tipo de institución, valor de la matrícula,
   estrato y educación de los padres), pero hay factores controlables por la universidad con efecto
   significativo: el acceso a computador y la condición laboral.
3. Para Unipamplona, la intervención más eficiente es el préstamo de equipo y conectividad. Su
   combinación con una monitoría que sustituya el empleo externo reduciría la probabilidad de riesgo del
   estudiante típico de 59,1 % a 43,7 %. En cambio, reducir parcialmente la jornada laboral no muestra
   beneficio en el modelo.
4. El sistema cumple todos los criterios de éxito y queda disponible como herramienta web para la
   dirección del programa.

**Limitaciones.** La capacidad predictiva es moderada por la ausencia de antecedentes académicos; las
relaciones son asociativas; la muestra de la sede es pequeña; y los datos son autorreportados y de dos
periodos.

**Trabajo futuro.**

1. Integrar los resultados de Saber 11 y el promedio académico del sistema de información de la
   universidad.
2. Probar modelos no lineales (por ejemplo, *gradient boosting*) con explicaciones locales (SHAP) y
   compararlos con la regresión logística en interpretabilidad y desempeño.
3. Modelar el puntaje global como variable continua y explorar interacciones como estrato × trabajo.
4. Ejecutar un piloto controlado de préstamo de equipos y monitorías para estimar efectos causales.
5. Recalibrar el modelo cada periodo y monitorear la equidad del recall por subgrupos.

## Referencias

Chapman, P., Clinton, J., Kerber, R., Khabaza, T., Reinartz, T., Shearer, C., & Wirth, R. (2000).
*CRISP-DM 1.0: Step-by-step data mining guide*. SPSS.

Cohen, J. (1988). *Statistical power analysis for the behavioral sciences* (2.ª ed.). Lawrence Erlbaum
Associates.

Congreso de la República de Colombia. (2012). *Ley Estatutaria 1581 de 2012, por la cual se dictan
disposiciones generales para la protección de datos personales*. Diario Oficial No. 48.587.

Cramér, H. (1946). *Mathematical methods of statistics*. Princeton University Press.

Harris, C. R., Millman, K. J., van der Walt, S. J., Gommers, R., Virtanen, P., Cournapeau, D., Wieser, E.,
Taylor, J., Berg, S., Smith, N. J., Kern, R., Picus, M., Hoyer, S., van Kerkwijk, M. H., Brett, M., Haldane,
A., del Río, J. F., Wiebe, M., Peterson, P., ... Oliphant, T. E. (2020). Array programming with NumPy.
*Nature, 585*(7825), 357-362. https://doi.org/10.1038/s41586-020-2649-2

Hosmer, D. W., Lemeshow, S., & Sturdivant, R. X. (2013). *Applied logistic regression* (3.ª ed.). Wiley.
https://doi.org/10.1002/9781118548387

Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. *Computing in Science & Engineering, 9*(3),
90-95. https://doi.org/10.1109/MCSE.2007.55

Instituto Colombiano para la Evaluación de la Educación. (2023). *Resultados Saber Pro* [Conjunto de
datos; Licencia Abierta de Datos Públicos de Colombia]. Portal de Datos Abiertos de Colombia.
https://www.datos.gov.co

James, G., Witten, D., Hastie, T., & Tibshirani, R. (2021). *An introduction to statistical learning with
applications in R* (2.ª ed.). Springer. https://doi.org/10.1007/978-1-0716-1418-1

Mann, H. B., & Whitney, D. R. (1947). On a test of whether one of two random variables is stochastically
larger than the other. *The Annals of Mathematical Statistics, 18*(1), 50-60.
https://doi.org/10.1214/aoms/1177730491

McKinney, W. (2010). Data structures for statistical computing in Python. En S. van der Walt & J. Millman
(Eds.), *Proceedings of the 9th Python in Science Conference* (pp. 56-61).
https://doi.org/10.25080/Majora-92bf1922-00a

Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer,
P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., &
Duchesnay, É. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research, 12*,
2825-2830.

Seabold, S., & Perktold, J. (2010). Statsmodels: Econometric and statistical modeling with Python. En
S. van der Walt & J. Millman (Eds.), *Proceedings of the 9th Python in Science Conference* (pp. 92-96).
https://doi.org/10.25080/Majora-92bf1922-011

Streamlit Inc. (2026). *Streamlit* (Versión 1.68) [Software]. https://streamlit.io

Virtanen, P., Gommers, R., Oliphant, T. E., Haberland, M., Reddy, T., Cournapeau, D., Burovski, E.,
Peterson, P., Weckesser, W., Bright, J., van der Walt, S. J., Brett, M., Wilson, J., Millman, K. J.,
Mayorov, N., Nelson, A. R. J., Jones, E., Kern, R., Larson, E., ... SciPy 1.0 Contributors. (2020). SciPy
1.0: Fundamental algorithms for scientific computing in Python. *Nature Methods, 17*(3), 261-272.
https://doi.org/10.1038/s41592-019-0686-2

Waskom, M. L. (2021). seaborn: Statistical data visualization. *Journal of Open Source Software, 6*(60),
3021. https://doi.org/10.21105/joss.03021

<div style="page-break-after: always;"></div>

## Anexo A. Declaración de uso de herramientas de inteligencia artificial generativa

En cumplimiento del reglamento de integridad académica de la Universidad de Pamplona, declaro de forma
transparente el uso de herramientas de inteligencia artificial generativa en este proyecto.

**Herramientas utilizadas:** Claude (Anthropic) y Gemini (Google).

**Usos:**

| Ámbito | Uso de la herramienta | Responsabilidad del autor |
|---|---|---|
| Estructuración metodológica | Apoyo para organizar el proyecto según CRISP-DM y las secciones A a G de la guía | Definir el contexto, el tomador de decisión, la pregunta de negocio y los criterios de éxito |
| Sintaxis de programación | Apoyo en la escritura y depuración del código en Python (pandas, scikit-learn, statsmodels, matplotlib) | Revisar, ejecutar y validar el código sobre los datos reales del ICFES |
| Diseño de interfaz | Apoyo en el diseño de la aplicación web en Streamlit | Definir las funcionalidades útiles para la dirección del programa y probar la aplicación |
| Redacción | Apoyo en la estructuración y redacción de este documento | Verificar que cada cifra coincide con las salidas de los scripts e interpretar los resultados |

**Lo que no se delegó:** la selección de la fuente de datos, la definición del problema, la verificación
de los resultados, la interpretación de los hallazgos y las conclusiones son responsabilidad del autor.
Todas las cifras reportadas provienen de la ejecución reproducible del código sobre
`data/raw/saber_pro_raw.csv` y pueden verificarse en `reports/tablas/`, `data/processed/` y en el cuaderno
`notebook_proyecto_final.ipynb`.

Juan Diego Sepúlveda Pallares
