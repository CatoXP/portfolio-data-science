<p align="center"><a href="https://github.com/CatoXP"><img src="https://raw.githubusercontent.com/CatoXP/CatoXP/main/assets/banner_es.svg" width="100%" alt="Brandon Uriel García Sánchez — Data Scientist · ML & AI Engineer"></a></p>

# Portafolio de Machine Learning e IA

**Proyectos de IA Engineering, machine learning y análisis de datos aplicados a negocio y finanzas** · Brandon Uriel García Sánchez

[![Perfil](https://img.shields.io/badge/GitHub-CatoXP-17171a?style=flat-square&logo=github&logoColor=ff2e3a)](https://github.com/CatoXP)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Brandon_Uriel_García_Sánchez-ff2e3a?style=flat-square&logo=linkedin&logoColor=0a0a0b)](https://www.linkedin.com/in/brandon-uriel-garcia-sanchez-9ab77b320/)
[![Arcade](https://img.shields.io/badge/Portafolio_web-arcade-f2ede3?style=flat-square&logo=githubpages&logoColor=0a0a0b)](https://catoxp.github.io/portafolio-datascience-arcade/)

Científico de datos enfocado en **ingeniería de IA y machine learning**, becario de Desarrollo y Automatización en HSBC GSC y estudiante de
Ciencias de Datos para Negocios en la UNRC. Desarrollo sistemas RAG con LLMs y modelos predictivos para finanzas, riesgo crediticio y regulación bancaria.

Cada proyecto incluye el código, un README con resultados y límites, y una **presentación** con el mismo formato.

## 01 · IA Engineering

Modelos de lenguaje, búsqueda con IA y visión convertidos en herramientas que se pueden usar.

| Proyecto | Qué hace | Resultado | Herramientas | Slides |
|---|---|---|---|---|
| [⚖️ Asistente de regulación bancaria](01-ia-engineering/rag-regulacion-bancaria) | Sistema RAG que responde preguntas en español sobre la Ley de Instituciones de Crédito y muestra el artículo que respalda cada respuesta. Incluye una **[demo en el navegador](https://catoxp.github.io/portafolio-datascience-arcade/asistente/)** | Artículo correcto entre los cinco primeros en **62 de 82 preguntas (76%)** | Hugging Face · ChromaDB · Gemma 3 · Gradio | [PDF](01-ia-engineering/rag-regulacion-bancaria/slides/rag_deck.pdf) |
| [🎬 Traductor de subtítulos en vivo](01-ia-engineering/traductor-subtitulos-live) | Aplicación de escritorio que lee subtítulos en inglés de la pantalla, los traduce sin conexión y los muestra en español sobre el video | **92%** de los subtítulos de prueba leídos sin error, contra 72% de la versión anterior | RapidOCR (PP-OCRv6) · CTranslate2 · Tkinter | [PDF](01-ia-engineering/traductor-subtitulos-live/slides/traductor_deck.pdf) |

## 02 · Machine Learning

Modelos predictivos comparados contra una alternativa sencilla y evaluados con datos que no vieron.

| Proyecto | Qué hace | Resultado | Herramientas | Slides |
|---|---|---|---|---|
| [💳 Credit scoring](02-machine-learning/credit-scoring-predicting) | Estima la probabilidad de incumplimiento a dos años de 150,000 clientes y explica cada decisión con SHAP | **AUC de 0.870** en prueba y 345 rechazos de buenos clientes menos con la misma detección | LightGBM · scikit-learn · SHAP · Optuna | [PDF](02-machine-learning/credit-scoring-predicting/slides/credit_scoring_deck.pdf) |
| [🏆 Home Credit Default Risk](02-machine-learning/home-credit-default-risk-gci-utokyo) | Ensamble de cuatro modelos para la competencia de GCI World 2026 (Matsuo-Iwasawa Lab, UTokyo) | **AUC de 0.774** en el leaderboard público y 0.770 en validación cruzada | LightGBM · XGBoost · CatBoost | [PDF](02-machine-learning/home-credit-default-risk-gci-utokyo/slides/home_credit_deck.pdf) |
| [🌽 El precio de la tortilla en México](02-machine-learning/prediccion-precio-tortilla) | Dieciocho años de precios oficiales y un pronóstico evaluado contra años futuros | El último precio conocido supera al modelo: **error de $0.24 por kilo** a tres meses | pandas · LightGBM · scikit-learn | [PDF](02-machine-learning/prediccion-precio-tortilla/slides/tortillas_deck.pdf) |

## 03 · Análisis de datos

SQL, estadística y tableros para responder preguntas de negocio.

| Proyecto | Qué hace | Resultado | Herramientas | Slides |
|---|---|---|---|---|
| [🛒 Hábitos de consumo en retail digital](03-analisis-de-datos/consumo-retail) | Análisis de ventas de una tienda en línea con SQL, reglas de asociación y un tablero en Power BI | €39.9 millones analizados; detecta una **caída de 82%** entre enero y diciembre | SQL · Python · Power BI | [PDF](03-analisis-de-datos/consumo-retail/slides/retail_deck.pdf) |
| [🧺 Market basket](03-analisis-de-datos/market-basket) | Reglas de asociación programadas desde cero para saber qué productos se compran juntos | **399 reglas**, con lift de hasta 3.6 | Python · pandas · SQLite | [PDF](03-analisis-de-datos/market-basket/slides/market_basket_deck.pdf) |
| [🚇 Robos en el Metro de la CDMX](03-analisis-de-datos/robos-metro-cdmx) | Datos abiertos de la Fiscalía para saber cuándo y dónde ocurren, con pronóstico para 2025 | El **56%** de los robos en las líneas 1 y 6 ocurre en la mañana | Python · scikit-learn · Power BI | [PDF](03-analisis-de-datos/robos-metro-cdmx/slides/metro_cdmx_deck.pdf) |

## Otros proyectos (repositorios independientes)

| Proyecto | Qué hace | Enlaces |
|---|---|---|
| 🐄 Detección de bovinos | Localiza ganado en fotos y video con YOLOv8 y un dataset propio de 391 imágenes con etiquetas auditadas: **mAP50 de 0.91** en prueba | [Slides](https://catoxp.github.io/portafolio-datascience-arcade/presentaciones/bovinos/) · [Repo](https://github.com/CatoXP/deteccion-bovinos-cnn) |
| 🌴 Torre del Caribe | Campaña turística guiada por datos para el sur de Quintana Roo, en equipo y como responsable técnico: **86% de acierto** en 156 casos de prueba | [Slides](https://catoxp.github.io/portafolio-datascience-arcade/presentaciones/torre-del-caribe/) · [Sitio](https://catoxp.github.io/torre-del-caribe-unrc-2026/) · [Repo](https://github.com/CatoXP/torre-del-caribe-unrc-2026) |

## Cómo está organizado

```
portfolio-data-science/
├── 01-ia-engineering/       RAG, modelos de lenguaje y visión
├── 02-machine-learning/     modelos predictivos
└── 03-analisis-de-datos/    SQL, estadística y tableros
```

En los proyectos con modelos separo los datos de prueba antes de empezar, comparo contra una alternativa sencilla y documento también lo que no funcionó.

---
<sub>Identidad visual compartida con mi [perfil de GitHub](https://github.com/CatoXP) y mi [portafolio web](https://catoxp.github.io/portafolio-datascience-arcade/).</sub>
