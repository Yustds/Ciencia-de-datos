# Unipamplona SaberPro Analytics

Predicción del riesgo de bajo desempeño en Saber Pro (Ingeniería de Sistemas, ICFES 2021-2, 2021-3 y 2022-2).

## Ejecución

```bash
pip install -r requirements.txt
python src/preprocesamiento.py        # Sección C
python src/analisis_estadistico.py    # Sección D
python src/modelo.py                  # Sección E
python src/prescriptivo.py            # Sección F
```

## Sección C - Preprocesamiento (`src/preprocesamiento.py`)

- `perfil_calidad(df)` antes y después de limpiar.
- Variable objetivo: `puntaje_global` = promedio de los 5 módulos genéricos; `riesgo_bajo_desempeno = 1` si `puntaje_global < 150`.
- `edad` = año de `PERIODO` - año de nacimiento; dominio 17-70 años; atípicos IQR marcados en `edad_atipico_iqr`.
- Nulos: filas sin ningún dato de matrícula se eliminan; nulos < 1% se imputan con la moda; nulos >= 1% pasan a la categoría `Sin información`; educación de los padres a `No sabe / No aplica`.
- Anti-fuga: las columnas `MOD_*` no se exportan. `puntaje_global` se conserva sólo para el EDA y se excluye del modelo con `obtener_X_y()`.

Salidas en `data/processed/`: `saber_pro_limpio.csv`, `log_limpieza.csv`, perfiles de calidad, estadística descriptiva y frecuencias.

## Sección D - Análisis estadístico (`src/analisis_estadistico.py`)

- 15 figuras (univariadas, bivariadas y multivariadas) en `reports/figures/` a 300 DPI.
- Chi-cuadrado + V de Cramér (con corrección de Bonferroni) para las 16 categóricas: `reports/tablas/prueba_chi2.csv`.
- Edad vs riesgo: normalidad, Levene, t de Welch y U de Mann-Whitney: `reports/tablas/prueba_edad_riesgo.csv`.
- 5 hallazgos principales: consola y `reports/hallazgos_principales.md`.

## Sección E - Modelo (`src/modelo.py`)

- `obtener_X_y()` (17 predictoras, sin fuga) y VIF antes de modelar; las dummies `Sin información` del bloque de hogar se fusionan en `sin_informacion_hogar` para el Logit.
- Partición estratificada 80/20, `Pipeline` (`StandardScaler` + `OneHotEncoder(drop='first')` + `LogisticRegression(class_weight='balanced')`).
- Métricas de prueba, matriz de confusión, ROC/AUC, línea base `DummyClassifier`, validación cruzada estratificada k=5, Train vs Test.
- Odds Ratios con IC 95% y p-valores (`statsmodels.Logit`): `reports/tablas/odds_ratios.csv`.
- Modelo guardado en `models/modelo_riesgo_saberpro.joblib`; `predecir(perfil)` para la app.

## Sección F - Prescriptivo (`src/prescriptivo.py`)

- Escenarios contrafactuales (monitoría, préstamo de equipo y conectividad, combinados) para Unipamplona y el total nacional.
- Sensibilidad del umbral 0,30-0,70 y umbral operativo con recall >= 0,80.
- Matriz impacto-esfuerzo, KPIs a 1 año, consideraciones éticas y verificación de criterios de éxito.
