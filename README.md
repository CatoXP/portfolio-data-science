<p align="center"><a href="https://github.com/CatoXP"><img src="https://raw.githubusercontent.com/CatoXP/CatoXP/main/assets/banner_es.svg" width="100%" alt="Brandon Uriel García Sánchez — Data Scientist · ML & AI Engineer"></a></p>

# Portafolio de Machine Learning e IA

**Proyectos de IA Engineering, machine learning y análisis de datos aplicados a negocio y finanzas** · Brandon Uriel García Sánchez

[![Perfil](https://img.shields.io/badge/GitHub-CatoXP-17171a?style=flat-square&logo=github&logoColor=ff2e3a)](https://github.com/CatoXP)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Brandon_Uriel_García_Sánchez-ff2e3a?style=flat-square&logo=linkedin&logoColor=0a0a0b)](https://www.linkedin.com/in/brandon-uriel-garcia-sanchez-9ab77b320/)
[![Arcade](https://img.shields.io/badge/Portafolio_web-arcade-f2ede3?style=flat-square&logo=githubpages&logoColor=0a0a0b)](https://catoxp.github.io/portafolio-datascience-arcade/)

Científico de datos con enfoque en **machine learning e ingeniería de IA**, becario de Desarrollo y Automatización en HSBC GSC y estudiante de la Licenciatura en Ciencias de Datos para Negocios (UNRC).
Cada proyecto tiene su carpeta con código o notebook, README propio y, en la mayoría, una **presentación** con la misma identidad visual.

## 01 · IA Engineering

LLMs, RAG y modelos pre-entrenados convertidos en herramientas que funcionan.

| Proyecto | Qué resuelve | Resultado | Stack |
|---|---|---|---|
| [⚖️ Asistente de Regulación Bancaria (RAG + LLM local)](01-ia-engineering/rag-regulacion-bancaria) | Responde en español preguntas sobre la Ley de Instituciones de Crédito citando el artículo; todo corre en local · **[probar demo](https://catoxp.github.io/portafolio-datascience-arcade/asistente/)** · [slides](01-ia-engineering/rag-regulacion-bancaria/slides/rag_deck.pdf) | **76%** con el artículo correcto entre los 5 primeros (62 de 82 preguntas) | sentence-transformers · ChromaDB · Ollama (Gemma 3) · Gradio |
| [🎬 Traductor de subtítulos en vivo](01-ia-engineering/traductor-subtitulos-live) | OCR + traducción offline inglés → español sobre cualquier video · [slides](01-ia-engineering/traductor-subtitulos-live/slides/traductor_deck.pdf) | **92%** de los subtítulos de prueba leídos sin error (antes 72%) · OCR en la mitad de las capturas | RapidOCR (PP-OCRv6) · CTranslate2 · Tkinter |

## 02 · Machine Learning

Modelos predictivos validados sin fuga de datos, con foco en riesgo de crédito.

| Proyecto | Qué resuelve | Resultado | Stack | Slides |
|---|---|---|---|---|
| [💳 Credit Scoring Prediction](02-machine-learning/credit-scoring-predicting) | Riesgo de impago a 2 años (Kaggle · Give Me Some Credit), con explicabilidad SHAP | **AUC 0.870** en prueba · 345 rechazos de buenos clientes menos con la misma detección | LightGBM · scikit-learn · SHAP | [PDF](02-machine-learning/credit-scoring-predicting/slides/credit_scoring_deck.pdf) |
| [🏆 Home Credit Default Risk — GCI World 2026](02-machine-learning/home-credit-default-risk-gci-utokyo) | Competencia de ML del Matsuo-Iwasawa Lab, UTokyo | AUC **0.774** en el leaderboard público | LightGBM · XGBoost · CatBoost | [PDF](02-machine-learning/home-credit-default-risk-gci-utokyo/slides/home_credit_deck.pdf) |
| [🌽 Precio de la tortilla en México](02-machine-learning/prediccion-precio-tortilla) | Dieciocho años de precios (294k registros del SNIIM) y pronóstico | Evaluado contra el futuro, el **último precio conocido le gana al modelo**: error de $0.24/kg a tres meses | pandas · scikit-learn · LightGBM | [PDF](02-machine-learning/prediccion-precio-tortilla/slides/tortillas_deck.pdf) |

## 03 · Análisis de datos

SQL, estadística y dashboards para responder preguntas de negocio.

| Proyecto | Qué resuelve | Resultado | Stack | Slides |
|---|---|---|---|---|
| [🛒 Hábitos de consumo en retail digital](03-analisis-de-datos/consumo-retail) | SQL, reglas de asociación y dashboard para una tienda en línea | €39.9M analizados · −82% detectado ene→dic | SQL · Python · Power BI | [PDF](03-analisis-de-datos/consumo-retail/slides/retail_deck.pdf) |
| [🧺 Market Basket Analysis](03-analisis-de-datos/market-basket) | Reglas de asociación implementadas desde cero | 399 reglas · lift máx. 3.6x | Python · pandas · SQLite | [PDF](03-analisis-de-datos/market-basket/slides/market_basket_deck.pdf) |
| [🚇 Robos en el Metro de la CDMX](03-analisis-de-datos/robos-metro-cdmx) | Datos abiertos de la Fiscalía: cuándo, dónde y pronóstico 2025 | 56% de los robos en la mañana | Python · scikit-learn · Power BI | [PDF](03-analisis-de-datos/robos-metro-cdmx/slides/metro_cdmx_deck.pdf) |

## Otros proyectos (repositorios independientes)

| Proyecto | Qué es | Enlaces |
|---|---|---|
| 🐄 Detección de bovinos | Detector con YOLOv8 y dataset propio de 391 imágenes con etiquetas auditadas: **mAP50 0.91** en prueba | [Slides](https://catoxp.github.io/portafolio-datascience-arcade/presentaciones/bovinos/) · [Repo](https://github.com/CatoXP/deteccion-bovinos-cnn) |
| 🌴 Torre del Caribe | Proyecto en equipo (responsable técnico): campaña de turismo con datos para el sur de Quintana Roo; **86% de acierto** en 156 casos de prueba | [Slides](https://catoxp.github.io/portafolio-datascience-arcade/presentaciones/torre-del-caribe/) · [Sitio](https://catoxp.github.io/torre-del-caribe-unrc-2026/) · [Repo](https://github.com/CatoXP/torre-del-caribe-unrc-2026) |

## Cómo está organizado

```
portfolio-data-science/
├── 01-ia-engineering/       LLMs, RAG y modelos pre-entrenados: código, evaluación y README
├── 02-machine-learning/     modelos predictivos: notebook, README y slides/
└── 03-analisis-de-datos/    SQL, estadística y dashboards: notebook, README y slides/
```

Cómo trabajo cada proyecto: valido antes de confiar en un número (validación cruzada, sin fuga de datos), documento
también lo que no funcionó y cierro con una conclusión de negocio en una frase.

---
<sub>Identidad visual compartida con mi [perfil de GitHub](https://github.com/CatoXP) y mi [portafolio web](https://catoxp.github.io/portafolio-datascience-arcade/).</sub>
