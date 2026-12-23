<p align="center"><a href="slides/tortillas_deck.pdf"><img src="slides/preview.png" width="100%" alt="Presentación: el precio de la tortilla en México"></a></p>

# El precio de la tortilla en México

**Análisis de 294,096 precios oficiales (2007–2025) y evaluación honesta de qué tan bien se puede pronosticar el precio del kilo** · Brandon Uriel García Sánchez

[![Presentación](https://img.shields.io/badge/Presentación-PDF-ff2e3a?style=flat-square)](slides/tortillas_deck.pdf) [![Portafolio](https://img.shields.io/badge/Portafolio-CatoXP-f2ede3?style=flat-square&logo=github&logoColor=0a0a0b)](https://github.com/CatoXP/portfolio-data-science) ![Python](https://img.shields.io/badge/Python-17171a?style=flat-square&logo=python&logoColor=ff2e3a) ![pandas](https://img.shields.io/badge/pandas-17171a?style=flat-square&logo=pandas&logoColor=ff2e3a) ![scikit-learn](https://img.shields.io/badge/scikit--learn-17171a?style=flat-square&logo=scikitlearn&logoColor=ff2e3a) ![LightGBM](https://img.shields.io/badge/LightGBM-17171a?style=flat-square) ![Plotly](https://img.shields.io/badge/Plotly-17171a?style=flat-square&logo=plotly&logoColor=ff2e3a)

## En resumen

- El kilo pasó de **$7.40 (2007)** a **$19.80 (2025)**: **+168%**.
- Las cadenas comerciales venden más barato (mediana de **$10.23**) que las tortillerías de barrio (**$14.00**).
- Para pronosticar, **usar el último precio conocido le gana al machine learning**: error de **$0.24 por kilo a tres meses**, contra $0.37 de LightGBM.

## 1. Los datos

`tortilla_prices.csv`, del Sistema Nacional de Información e Integración de Mercados (SNIIM): 300,486 registros con estado, ciudad, fecha, tipo de
tienda y precio. Tras la limpieza quedan 294,096.

## 2. Exploración

![Evolución del precio](slides/img/to2_evol.png)

![Precio por tipo de tienda](slides/img/to2_tipo.png)

![Estados más caros en 2025](slides/img/tor_estados.png)

## 3. Primer modelo: rellenar huecos

Random Forest con año, mes, estado y tipo de tienda, y un 20% de los registros al azar como prueba.

| Modelo | R² | Error medio por kilo |
|---|---|---|
| Regresión lineal | 0.828 | $1.51 |
| Random Forest | 0.962 | $0.65 |

El resultado parece excelente, pero para casi cualquier día de prueba el modelo ya conocía el precio de esa misma semana. Sirve para estimar un dato
faltante, no para anticipar el futuro.

## 4. Segunda evaluación: pronosticar

Al entrenar con datos hasta 2022 y probar con 2024 y 2025, el mismo Random Forest baja a **R² de 0.657 y un error de $2.56**. Los árboles no
extrapolan: repiten el último nivel de precios que vieron.

Se armó entonces una serie semanal por ciudad y tipo de tienda y se compararon tres formas de pronosticar, sobre los mismos casos de 2024 y 2025:

| Plazo | Último precio conocido | Tendencia del último año | LightGBM |
|---|---|---|---|
| 4 semanas | **$0.11** | $0.15 | $0.16 |
| 13 semanas | **$0.24** | $0.34 | $0.37 |
| 26 semanas | **$0.38** | $0.56 | $0.68 |
| 52 semanas | **$0.58** | $0.99 | $1.16 |

![Error a tres meses](slides/img/to2_err.png)

LightGBM aprendió del alza rápida de 2021 y 2022 y siguió esperando aumentos cuando el precio ya se había estabilizado.

## 5. Lo que aprendí

- La forma de separar los datos define qué pregunta contesta la métrica.
- Todo modelo se compara contra la alternativa más simple antes de confiar en él.
- Reportar que la regla simple gana es más útil que publicar un R² alto que no se sostiene.

## 6. Límites y siguientes pasos

El último precio no anticipa alzas repentinas. Para eso harían falta los costos del maíz, el gas y la electricidad, que no están en estos datos.

## 7. Cómo reproducirlo

```bash
pip install pandas numpy scikit-learn lightgbm matplotlib seaborn plotly jupyter
jupyter notebook Analisis_Tortillas.ipynb
```

---
<sub>Parte de mi [portafolio de ciencia de datos](https://github.com/CatoXP/portfolio-data-science) · [LinkedIn](https://www.linkedin.com/in/brandon-uriel-garcia-sanchez-9ab77b320/)</sub>
