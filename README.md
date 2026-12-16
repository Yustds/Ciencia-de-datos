# Unipamplona SaberPro Analytics

Sistema de predicción del riesgo de bajo desempeño en Saber Pro y simulación de intervenciones para el
Programa de Ingeniería de Sistemas de la Universidad de Pamplona, Sede Villa del Rosario.

- **Datos:** ICFES Saber Pro (competencias genéricas), datos.gov.co. Ingeniería de Sistemas presencial,
  10.018 registros crudos y 9.978 tras la limpieza (65 de la Universidad de Pamplona).
- **Licencia de los datos:** Licencia Abierta de Datos Públicos de Colombia (https://www.datos.gov.co).
  Fuente: Instituto Colombiano para la Evaluación de la Educación (ICFES).
- **Objetivo:** `riesgo_bajo_desempeno = 1` si el puntaje global (promedio de los 5 módulos) es menor a 150.
- **Modelo:** regresión logística con 17 predictores previos al examen, sin fuga de información.
  ROC-AUC 0,743 en prueba, recall 0,842 con umbral 0,40, validación cruzada AUC 0,730 ± 0,005.
- **Metodología:** CRISP-DM.

## Estructura

```
ciencia-de-datos/
├── app.py                          # App web en Streamlit (Sección G)
├── notebook_proyecto_final.ipynb   # Cuaderno ejecutado, Secciones A a G (listo para Colab)
├── requirements.txt                # Dependencias con versiones exactas
├── data/raw/saber_pro_raw.csv      # Dataset oficial ICFES
├── data/processed/                 # saber_pro_limpio.csv, log_limpieza.csv, perfiles y estadísticas
├── models/modelo_riesgo_saberpro.joblib
├── src/
│   ├── preprocesamiento.py         # Sección C
│   ├── analisis_estadistico.py     # Sección D
│   ├── modelo.py                   # Sección E (+ predecir())
│   └── prescriptivo.py             # Sección F
├── reports/figures/                # 20 figuras a 300 DPI
├── reports/tablas/                 # Pruebas, métricas, Odds Ratios, escenarios, KPIs
├── reports/Documento_Tecnico_APA7.md / .pdf      # Documento técnico APA 7 (fuente y PDF)
├── reports/Guion_Sustentacion_PPT.md
├── reports/Sustentacion_SaberPro_Unipamplona.pptx
└── scripts/
    ├── generar_documento_pdf.py    # Markdown -> PDF APA 7 (WeasyPrint)
    ├── generar_presentacion.py     # Guion -> PowerPoint de 12 diapositivas (python-pptx)
    ├── empaquetar_entrega.py       # Crea ProyectoFinal_Sepulveda.zip
    ├── generar_guia_sustentacion.py  # Guía oral de la sustentación (Word)
    ├── generar_manual_proyecto.py    # Manual del proyecto y de la app (Word)
    └── word_utils.py               # Utilidades comunes de python-docx
```

## Instalación paso a paso

Requiere Python 3.11 a 3.14 (probado con 3.13).

1. Clonar o descomprimir el proyecto y entrar en la carpeta:
   ```bash
   cd ciencia-de-datos
   ```
2. Crear y activar un entorno virtual:
   ```bash
   python -m venv .venv
   # Windows (PowerShell)
   .venv\Scripts\Activate.ps1
   # Linux / macOS
   source .venv/bin/activate
   ```
3. Instalar las dependencias exactas:
   ```bash
   pip install -r requirements.txt
   ```

## Ejecución

### Pipeline completo (regenera datos, figuras, tablas y modelo)
```bash
python src/preprocesamiento.py        # Sección C
python src/analisis_estadistico.py    # Sección D
python src/modelo.py                  # Sección E
python src/prescriptivo.py            # Sección F
```
Todos los resultados ya están incluidos en el repositorio, así que este paso es opcional.

### Aplicación web
```bash
streamlit run app.py
```
Se abre en http://localhost:8501 con cuatro pestañas: panorama descriptivo, modelo y factores de riesgo,
diagnóstico individual con `predecir()` y simulador de políticas. Si el modelo guardado no es compatible
con la versión de scikit-learn instalada, la app lo reentrena automáticamente.

### Cuaderno
- **Local:** `jupyter notebook notebook_proyecto_final.ipynb` y luego *Kernel → Restart & Run All*.
- **Google Colab:** suba el cuaderno, ejecute la primera celda y, cuando lo pida, suba el `.zip` del
  proyecto. La celda instala `requirements.txt` y deja todo listo para *Entorno de ejecución → Ejecutar todo*.

### Entregables (PDF, PowerPoint y ZIP) sin Word
```bash
pip install markdown==3.11.4 weasyprint==70.0 python-pptx==1.0.2 python-docx==1.2.0
python scripts/generar_documento_pdf.py   # reports/Documento_Tecnico_APA7.pdf (verifica 15-25 páginas)
python scripts/generar_presentacion.py    # reports/Sustentacion_SaberPro_Unipamplona.pptx
python scripts/empaquetar_entrega.py      # ProyectoFinal_Sepulveda.zip en la raíz
python scripts/generar_guia_sustentacion.py  # Guia_Sustentacion_Oral_Diapositivas.docx
python scripts/generar_manual_proyecto.py    # Manual_Completo_Proyecto_y_Pagina_Web.docx
```
En Windows, WeasyPrint necesita las bibliotecas de GTK/Pango
([instrucciones](https://doc.courtbouillon.org/weasyprint/stable/first_steps.html#windows)); el PDF y el
PowerPoint ya generados vienen incluidos, así que este paso solo hace falta si se edita el Markdown o el guion.

### Uso de `predecir()` desde Python
```python
import sys; sys.path.insert(0, "src")
from modelo import predecir
predecir({"edad": 23, "estu_genero": "M", "fami_estratovivienda": "Estrato 1", ...})  # 17 variables
# {'probabilidad_riesgo': 0.59, 'riesgo': 1, 'nivel': 'Medio'}
```

## Resumen de cada sección

- **C · Preprocesamiento:** `perfil_calidad()` antes y después; `edad` con dominio 17-70 años y atípicos
  IQR marcados; nulos: filas sin datos de matrícula eliminadas, < 1 % imputados con la moda y ≥ 1 % como
  `Sin información`; anti-fuga: sin columnas `MOD_*`. Log en `data/processed/log_limpieza.csv`.
- **D · Análisis estadístico:** 15 figuras, χ² con V de Cramér y Bonferroni, t de Welch y U de
  Mann-Whitney para la edad, 5 hallazgos en `reports/hallazgos_principales.md`.
- **E · Modelo:** VIF, `Pipeline` con `ColumnTransformer` y `LogisticRegression(class_weight='balanced')`,
  línea base, validación cruzada k=5, Odds Ratios con `statsmodels`, sobreajuste y limitaciones.
- **F · Prescriptivo:** escenarios contrafactuales, sensibilidad del umbral 0,30-0,70, matriz
  impacto-esfuerzo, KPIs, ética y criterios de éxito (ROC-AUC ≥ 0,72 y recall ≥ 0,70: ambos se cumplen).
- **G · Proyecto funcional:** `predecir()` y `app.py`.
