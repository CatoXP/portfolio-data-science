# 02 · Machine Learning

Modelos predictivos comparados contra una alternativa sencilla y evaluados con datos que no vieron.

| Proyecto | Qué hace | Resultado | Herramientas | Slides |
|---|---|---|---|---|
| [💳 Credit scoring](credit-scoring-predicting) | Estima la probabilidad de incumplimiento a dos años de 150,000 clientes y explica cada decisión con SHAP | **AUC de 0.870** en prueba y 345 rechazos de buenos clientes menos con la misma detección | LightGBM · scikit-learn · SHAP · Optuna | [PDF](credit-scoring-predicting/slides/credit_scoring_deck.pdf) |
| [🏆 Home Credit Default Risk](home-credit-default-risk-gci-utokyo) | Ensamble de cuatro modelos para la competencia de GCI World 2026 (Matsuo-Iwasawa Lab, UTokyo) | **AUC de 0.774** en el leaderboard público y 0.770 en validación cruzada | LightGBM · XGBoost · CatBoost | [PDF](home-credit-default-risk-gci-utokyo/slides/home_credit_deck.pdf) |
| [🌽 El precio de la tortilla en México](prediccion-precio-tortilla) | Dieciocho años de precios oficiales y un pronóstico evaluado contra años futuros | El último precio conocido supera al modelo: **error de $0.24 por kilo** a tres meses | pandas · LightGBM · scikit-learn | [PDF](prediccion-precio-tortilla/slides/tortillas_deck.pdf) |

---
<sub>[← Volver al portafolio](../README.md)</sub>
