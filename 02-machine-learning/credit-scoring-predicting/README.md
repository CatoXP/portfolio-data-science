<p align="center"><a href="slides/credit_scoring_deck.pdf"><img src="slides/preview.png" width="100%" alt="Presentación del proyecto de credit scoring"></a></p>

# Credit Scoring

**Modelo de riesgo crediticio que estima la probabilidad de incumplimiento a dos años, con validación cruzada, probabilidades calibradas y explicación por cliente** · Brandon Uriel García Sánchez

[![Presentación](https://img.shields.io/badge/Presentación-PDF-ff2e3a?style=flat-square)](slides/credit_scoring_deck.pdf) [![Portafolio](https://img.shields.io/badge/Portafolio-CatoXP-f2ede3?style=flat-square&logo=github&logoColor=0a0a0b)](https://github.com/CatoXP/portfolio-data-science) ![Python](https://img.shields.io/badge/Python-17171a?style=flat-square&logo=python&logoColor=ff2e3a) ![LightGBM](https://img.shields.io/badge/LightGBM-17171a?style=flat-square) ![scikit-learn](https://img.shields.io/badge/scikit--learn-17171a?style=flat-square&logo=scikitlearn&logoColor=ff2e3a) ![SHAP](https://img.shields.io/badge/SHAP-17171a?style=flat-square)

## En resumen

- **AUC de 0.870** en 30,000 clientes de prueba, contra 0.861 de la primera versión (IC 95% de la mejora: 0.006 a 0.012).
- Con la misma capacidad de detección (75%), el modelo **evita 345 rechazos de buenos clientes**.
- Las probabilidades quedaron **calibradas**: el error de Brier bajó de 0.144 a 0.049, así que un riesgo estimado de 20% corresponde a cerca de 20 incumplimientos por cada 100 clientes.

## 1. El problema

Un banco pierde dinero cuando aprueba a quien no paga y pierde clientes cuando rechaza a quien sí pagaría. El modelo ordena a los
solicitantes por su probabilidad de atrasarse 90 días o más en los próximos dos años; el banco decide dónde poner el corte.

## 2. Los datos

[Give Me Some Credit](https://www.kaggle.com/competitions/GiveMeSomeCredit) (Kaggle): 150,000 clientes, de los cuales incumple el 6.68%.
Con ese desbalance la exactitud no sirve como métrica principal: un modelo que aprueba a todos acertaría 93%.

| Problema encontrado | Evidencia | Tratamiento |
|---|---|---|
| Razón de deuda imposible | 28,877 filas con `DebtRatio` > 10; el 92.7% no tiene ingreso | Cuando falta el ingreso, la columna guarda el **monto** de la deuda. Se unificó en una variable en dinero |
| Códigos 96 y 98 en atrasos | 269 filas; no son conteos reales | Se tratan como faltantes y se conserva una bandera |
| Ingreso faltante | ~20% de los clientes | Bandera propia; el modelo maneja el faltante sin inventar un valor |
| Edad igual a 0 | 1 fila | Se elimina |

## 3. Metodología

1. **Separación** 80/20 estratificada antes de calcular cualquier estadística.
2. **Línea base:** regresión logística y Random Forest, con los datos imputados y escalados.
3. **Variables nuevas:** diez fórmulas por cliente (deuda mensual, ingreso libre, atrasos ponderados por gravedad, uso por número de
   líneas, entre otras). Ninguna usa información de otros clientes ni la etiqueta.
4. **Modelo:** LightGBM con **restricciones monótonas**: más atrasos o más uso de la línea nunca bajan el riesgo estimado.
5. **Validación cruzada** de 5 particiones dentro de entrenamiento para elegir variables, hiperparámetros (Optuna) y umbral. El
   conjunto de prueba se usa una sola vez, al final.

## 4. Resultados

| Modelo | AUC validación cruzada | AUC prueba | Brier | Precisión | Recall | F1 | Falsas alarmas |
|---|---|---|---|---|---|---|---|
| Regresión logística (primera versión) | 0.855 | 0.861 | 0.144 | 0.22 | 0.75 | 0.34 | 5,335 |
| **LightGBM, corte con recall de 75%** | **0.866** | **0.870** | **0.049** | 0.23 | 0.76 | 0.36 | **4,990** |
| **LightGBM, corte con mejor F1** | **0.866** | **0.870** | **0.049** | **0.42** | 0.48 | **0.45** | 1,353 |

LightGBM gana en las cinco particiones. Los dos cortes son el mismo modelo usado con criterios distintos: el primero prioriza no dejar
pasar incumplimientos; el segundo, no rechazar buenos clientes. El Random Forest de la primera versión obtuvo un AUC de 0.838.

![Precisión contra detección](slides/img/cs_pr.png)

![Calibración](slides/img/cs_cal.png)

### Explicabilidad

Con SHAP, el uso de la línea de crédito y el historial de atrasos son las variables con más peso. El notebook incluye la explicación de un
cliente individual, que es lo que se necesita para justificar una decisión ante el solicitante o el regulador.

![Importancia de variables](slides/img/cs_imp.png)

## 5. Límites

- Los datos son públicos y de una sola época; falta validar con clientes de un periodo posterior.
- El costo real de cada error no se conoce, así que los cortes son propuestas.
- El modelo usa la edad. Antes de aplicarlo habría que medir si trata de forma distinta a los clientes por ese motivo.
- Como referencia, el primer lugar de la competencia obtuvo 0.8696, pero sobre otro conjunto de prueba, así que los números no son comparables de forma directa.

## 6. Cómo reproducirlo

```bash
pip install pandas numpy matplotlib seaborn scikit-learn lightgbm shap jupyter
jupyter notebook Credit_Scoring_predicting.ipynb
```

```
├── Credit_Scoring_predicting.ipynb   análisis, limpieza, modelos, umbral y explicabilidad
├── cs-training.csv                   datos de entrenamiento
├── cs-test.csv · sampleEntry.csv     archivos de Kaggle, sin etiqueta (no se usan)
├── Data Dictionary.xls               diccionario de variables
└── slides/                           presentación en PDF y PowerPoint
```

---
<sub>Parte de mi [portafolio de ciencia de datos](https://github.com/CatoXP/portfolio-data-science) · [LinkedIn](https://www.linkedin.com/in/brandon-uriel-garcia-sanchez-9ab77b320/)</sub>
