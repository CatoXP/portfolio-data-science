<p align="center"><a href="slides/rag_deck.pdf"><img src="slides/preview.png" width="100%" alt="Presentación del asistente de regulación bancaria"></a></p>

# Asistente de Regulación Bancaria

**Sistema RAG que responde preguntas en español sobre la Ley de Instituciones de Crédito y muestra el artículo que respalda cada respuesta** · Brandon Uriel García Sánchez

[![Demo](https://img.shields.io/badge/Demo-en_línea-ff2e3a?style=flat-square)](https://catoxp.github.io/portafolio-datascience-arcade/asistente/) [![Presentación](https://img.shields.io/badge/Presentación-PDF-ff2e3a?style=flat-square)](slides/rag_deck.pdf) [![Portafolio](https://img.shields.io/badge/Portafolio-CatoXP-f2ede3?style=flat-square&logo=github&logoColor=0a0a0b)](https://github.com/CatoXP/portfolio-data-science) ![Python](https://img.shields.io/badge/Python-17171a?style=flat-square&logo=python&logoColor=ff2e3a) ![Hugging Face](https://img.shields.io/badge/Hugging_Face-17171a?style=flat-square&logo=huggingface&logoColor=ff2e3a) ![ChromaDB](https://img.shields.io/badge/ChromaDB-17171a?style=flat-square) ![Ollama](https://img.shields.io/badge/Ollama-17171a?style=flat-square&logo=ollama&logoColor=ff2e3a)

## En resumen

- La demo encuentra el artículo correcto entre los cinco primeros en **62 de 82 preguntas (76%)** y en primer lugar en 48 (59%).
- Una revisión del texto procesado descubrió **diez artículos que se citaban con el número equivocado**; ya está corregido.
- Dos ideas que mejoraban las preguntas de ajuste **no mejoraron las de prueba**, así que se descartaron y quedaron documentadas.

[Probar la demo](https://catoxp.github.io/portafolio-datascience-arcade/asistente/) · [Video explicativo](assets/video_explicativo_rag.mp4) · [Evaluación completa](evaluacion/resultados.md)

## 1. El problema

La regulación bancaria son cientos de páginas en lenguaje jurídico. Encontrar qué artículo aplica a una situación toma tiempo, y un
modelo de lenguaje por sí solo no es confiable para esto: contesta de memoria, puede citar artículos que no existen y no distingue la
versión vigente de la ley.

## 2. La solución

Primero se buscan en la ley los fragmentos relevantes; después un modelo de lenguaje redacta la respuesta usando solo esos fragmentos.

```mermaid
flowchart LR
    subgraph Indexado["Indexado (una sola vez)"]
        A[PDF de la ley] --> B[Limpieza del texto]
        B --> C[Corte por artículo]
        C --> D[Fragmentos + notas del dominio]
        D --> E[(Base vectorial)]
    end
    subgraph Consulta["Consulta (cada pregunta)"]
        P[Pregunta] --> Q[Búsqueda vectorial]
        Q --> R[Re-ranking]
        R --> S[LLM local]
        S --> T[Respuesta con artículos citados]
    end
    E --> Q
```

| Etapa | Qué hace | Con qué |
|---|---|---|
| Ingesta | Extrae el texto y quita encabezados, notas de reforma, transitorios y artículos derogados | PyMuPDF, expresiones regulares |
| Corte | Divide por artículo (443 vigentes) y parte los largos entre párrafos (758 fragmentos de hasta ~1,500 caracteres) | Python |
| Notas del dominio | Explica los fragmentos que citan delitos solo por número de artículo | Reglas propias |
| Embeddings | Convierte cada fragmento en un vector que representa su significado | `multilingual-e5` |
| Base vectorial | Guarda vectores, texto original y número de artículo | ChromaDB |
| Re-ranking | Lee pregunta y fragmento juntos y reordena los candidatos | `mmarco-mMiniLMv2-L12-H384-v1` |
| Respuesta | Redacta citando artículos, con temperatura 0 | Gemma 3 4B en Ollama |
| Interfaz | Chat web local | Gradio |

Hay dos versiones. La **local** hace todo el recorrido con `e5-base` y 20 candidatos. La **demo en línea** ejecuta la búsqueda y el
re-ranking dentro del navegador, sin servidor, con `e5-small` y 12 candidatos; no incluye la redacción.

## 3. Resultados

Preguntas en lenguaje cotidiano, cada una con su artículo verificado contra la ley. Las 22 originales y las 30 de ajuste sirvieron
para tomar decisiones; las 30 de prueba se escribieron antes de los experimentos y no se usaron para ajustar nada.

| Demo en línea | Preguntas | 1.er lugar | Entre los 3 primeros | Entre los 5 primeros | MRR |
|---|---|---|---|---|---|
| Originales | 22 | 13 | 17 | 17 (77%) | 0.68 |
| Ajuste | 30 | 16 | 19 | 20 (67%) | 0.58 |
| **Prueba** | 30 | 19 | 25 | 25 (83%) | 0.72 |
| Total | 82 | 48 | 61 | 62 (76%) | 0.66 |
| *Total sin re-ranking* | 82 | 32 | 46 | 58 (71%) | 0.50 |

- **Entre los 5 primeros (Recall@5):** en cuántas preguntas el artículo correcto aparece en los primeros cinco resultados.
- **MRR:** qué tan arriba aparece. Vale 1 si siempre es el primero.

La versión local se midió en noviembre de 2026 con las 22 preguntas originales y el corte anterior: Recall@5 de 73% y MRR de 0.61. Falta
repetirla con el corte corregido y las 82 preguntas.

## 4. Lo que se encontró

**La ley regula el lavado de dinero sin nombrarlo.** El artículo 115 habla de "los delitos previstos en los artículos 139 ó 148 Bis del
Código Penal Federal" y del "artículo 400 Bis del mismo Código". Ningún modelo relaciona un número con un concepto que no está escrito.
Se agregó una nota aparte que lo explica, sin modificar el texto de la ley, y el artículo pasó a aparecer en los resultados.

**Diez artículos se citaban mal.** La ley escribe casi todos sus encabezados como "Artículo 46.-", pero diez van sin guion ("Artículo
49."). El programa no los reconocía y atribuía su contenido al artículo anterior. En una herramienta cuyo valor es la cita, ese error
importa más que un punto de precisión.

**Dos ideas que no funcionaron.** Ampliar la pregunta con términos legales y anteponer el capítulo a cada fragmento subieron el Recall@5
de 20 a 22 en las 30 preguntas de ajuste, pero lo bajaron de 25 a 23 en las de prueba. Se descartaron.

**El puntaje del re-ranking sirve como señal.** Cuando la mejor coincidencia es débil, la demo avisa que la ley quizá no trata el tema. El
corte se eligió con 62 preguntas y se comprobó con otras 40: detecta 7 de 10 preguntas ajenas a la ley, y también marca 8 de 30 que sí
tienen respuesta. Cuando no hay aviso, el artículo correcto está entre los cinco primeros en 20 de 22 casos (91%).

## 5. Límites

- **Una de cada cuatro preguntas falla**, casi siempre porque usa palabras cotidianas y la ley usa términos jurídicos.
- **El conjunto de evaluación es pequeño.** Con 30 preguntas de prueba, cada una pesa 3.3 puntos; los porcentajes son orientativos.
- **Solo se mide la búsqueda.** La redacción del modelo de lenguaje se revisó a mano, sin una métrica.
- **Cubre una sola ley**, en su versión con última reforma del 14 de noviembre de 2025.
- **Los artículos largos se reparten** en varios fragmentos, y el modelo puede recibir solo una parte.
- En la versión local, la respuesta tarda alrededor de 20 segundos en una CPU de escritorio.

## 6. Siguientes pasos

- Medir la calidad de la respuesta redactada: fidelidad a la fuente y citas correctas.
- Ajustar el modelo de embeddings con pares de pregunta y artículo.
- Agregar las disposiciones de carácter general de la CNBV.

## Cómo ejecutarlo

Requisitos: Python 3.11 y [Ollama](https://ollama.com).

```bash
git clone https://github.com/CatoXP/portfolio-data-science.git
cd portfolio-data-science/01-ia-engineering/rag-regulacion-bancaria
python -m venv .venv
.venv\Scripts\activate          # Linux o macOS: source .venv/bin/activate
pip install -r requirements.txt
ollama pull gemma3:4b
```

Descarga el texto vigente de la [Ley de Instituciones de Crédito](https://www.diputados.gob.mx/LeyesBiblio/ref/lic.htm) en PDF y guárdalo
en `datos/`. Después:

```bash
python backend/ingesta.py            # indexa la ley, una sola vez
python backend/app.py                # abre el asistente
python evaluacion/evaluacion.py      # repite la evaluación
```

La demo está en [`public/asistente`](https://github.com/CatoXP/portafolio-datascience-arcade/tree/main/public/asistente) del portafolio web, y
su evaluación se puede repetir en [esta página](https://catoxp.github.io/portafolio-datascience-arcade/asistente/eval.html).

## Estructura

```
├── backend/       ingesta, búsqueda, generación e interfaz
├── evaluacion/    preguntas con su artículo esperado, cálculo de métricas y resultados
├── slides/        presentación del proyecto (PDF y PowerPoint)
└── assets/        video explicativo
```

---
<sub>Proyecto educativo: no constituye asesoría legal. La fuente es el texto público de la Cámara de Diputados. Copyright (c) 2026 Brandon Uriel
García Sánchez. Todos los derechos reservados.</sub>
