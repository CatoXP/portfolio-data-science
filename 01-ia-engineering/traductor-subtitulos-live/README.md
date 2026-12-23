<p align="center"><a href="slides/traductor_deck.pdf"><img src="slides/preview.png" width="100%" alt="Presentación del traductor de subtítulos en vivo"></a></p>

# Traductor de subtítulos en vivo

**Aplicación de escritorio que lee subtítulos en inglés de la pantalla, los traduce sin conexión y los muestra en español sobre el video** · Brandon Uriel García Sánchez

[![Presentación](https://img.shields.io/badge/Presentación-PDF-ff2e3a?style=flat-square)](slides/traductor_deck.pdf) [![Portafolio](https://img.shields.io/badge/Portafolio-CatoXP-f2ede3?style=flat-square&logo=github&logoColor=0a0a0b)](https://github.com/CatoXP/portfolio-data-science) ![Python](https://img.shields.io/badge/Python-17171a?style=flat-square&logo=python&logoColor=ff2e3a) ![ONNX](https://img.shields.io/badge/ONNX-17171a?style=flat-square) ![RapidOCR](https://img.shields.io/badge/RapidOCR-17171a?style=flat-square) ![CTranslate2](https://img.shields.io/badge/CTranslate2-17171a?style=flat-square)

## En resumen

- **Lee sin un solo error 108 de 117 subtítulos** de prueba; la versión anterior lograba 84.
- **Traduce bien lo que antes rompía:** mayúsculas sostenidas, diálogos entre dos personas y descripciones de sonido.
- **Usa el OCR en la mitad de las capturas** y ocupa 247 MB de memoria al cargar, contra 628 MB.
- **Todo es local:** no usa internet, cuentas ni servicios de paga, y no guarda lo que aparece en pantalla.

| Subtítulo en pantalla | Antes | Ahora |
|---|---|---|
| `PUT THE GUN DOWN, NOW!` | ¡Pon la pelota abajo, ahora! | ¡Baja el arma, ahora! |
| `WHERE DID YOU PUT THE KEYS?` | ¿Dónde pusiste los pantalones? | ¿Dónde pusiste las llaves? |
| `- Who's there?`<br>`- It's me, open up.` | - ¿Quién está ahí? | – ¿Quién está ahí?<br>– Soy yo, abre. |
| `[thunder rumbling]` | [Trueno retuyendo] | *(no muestra nada: no es diálogo)* |

## Instalación (una sola vez)

```bash
pip install -r requirements.txt
python instalar_modelo.py      # descarga el modelo en→es (~90 MB) si no lo tienes
```

## Uso

Doble clic en **Traductor de Subtítulos**, el acceso directo del Escritorio.
También sirve `Traductor.bat` dentro de la carpeta, o desde la terminal:

```bash
python main.py
```

Si el acceso directo se pierde o mueves la carpeta, se regenera con:

```powershell
powershell -ExecutionPolicy Bypass -File crear_acceso_directo.ps1
```

Se abren dos ventanas: el **panel de control** y el **overlay** (la barra negra donde
aparecerá el español).

1. Pon la transmisión **en pantalla completa** — mientras más grande el subtítulo, mejor lee el OCR.
2. Pulsa **Marcar zona de subtítulos** y arrastra un rectángulo sobre la franja donde salen
   los subtítulos en inglés. Ajusta un poco más ancho y alto de lo necesario.
3. Pulsa **Iniciar**.
4. Arrastra el overlay con el mouse a donde te acomode y ajusta el tamaño de letra con `+` / `−`.

El estado de la app se muestra en el panel. Cuando el subtítulo desaparece, la traducción se queda tres segundos más y se quita
(`segundos_visible` en `config.json`).

### Botones

| Botón | Qué hace |
|---|---|
| **Iniciar / Pausar** | Arranca o detiene la traducción |
| **Ocultar / Mostrar subtítulos** | Esconde el overlay sin detener nada |
| **Ver también en inglés** | Muestra el subtítulo original debajo de la traducción, útil para practicar |
| **Marcar zona de subtítulos** | Vuelve a definir qué parte de la pantalla se lee |
| **+ / −** | Tamaño de letra del overlay |
| **Salir** | Cierra y guarda la configuración |

Tu configuración (zona, posición del overlay, tamaño de letra) se guarda sola en
`config.json`.

---

## Si algo no funciona

**No aparece nada / el estado dice "Zona en negro"**
La captura salió negra. Pasa cuando el video se dibuja con aceleración por hardware.
Comprueba con:

```bash
python main.py --diagnostico     # guarda diagnostico.png con lo que ve la app
```

Abre ese PNG. Si está negro: en Discord entra a **Ajustes → Avanzado** y desactiva
**Aceleración por hardware**, reinicia Discord y vuelve a probar.

**Lee mal el texto**
Casi siempre es que el subtítulo tiene pocos píxeles. Pon la transmisión en pantalla
completa y vuelve a **Marcar zona** ajustando bien al área del texto. También puedes probar
el OCR sobre una captura fija:

```bash
python main.py --test-imagen evaluacion/ejemplo.png
```

**Va lento**
Sube `fps` en `config.json` solo si tienes CPU de sobra; bajarlo a `2.0` alivia la carga.
En `hilos_ocr` puedes fijar el número de hilos (por defecto 6; más no ayuda).

**El overlay tapa el video**
Arrástralo. Si queda encima de la zona que se lee, el panel avisa: la app no lee su propio texto, pero el subtítulo le llega recortado.

---

## Cómo está hecho

```
[hilo trabajador]  captura (mss) → ¿cambió el texto? → OCR (PP-OCRv6) → seguimiento
                   → preparación del texto → traducción (CTranslate2) → cola
[hilo de Tk]       lee la cola cada 100 ms y repinta el overlay
```

| Archivo | Rol |
|---|---|
| `main.py` | Panel de control, hilos y modos de línea de comandos |
| `captura.py` | Captura de la región de pantalla |
| `ocr.py` | Lectura del texto y descarte de lo que no es subtítulo |
| `seguimiento.py` | Decide si la lectura es una línea nueva, una corrección o el fin |
| `texto.py` | Turnos, oraciones, mayúsculas y sonidos |
| `traductor.py` | Traducción en→es sin conexión |
| `overlay.py`, `ui.py`, `selector_region.py` | Ventanas y controles |
| `config.py` | Configuración persistente |
| `pruebas/` | 13 pruebas que corren sin modelos |
| `evaluacion/` | Frases de referencia y medición completa |

### Diseño

Monocromo cálido con acentos en pastel apagado, usados solo cuando significan algo (el
estado de la app). Tipografía con contraste: serif editorial para el nombre, monoespaciada
para los metadatos, sans del sistema para los controles. Bordes hairline de 1px, sin
sombras ni degradados.

Tkinter no trae botones planos ni esquinas redondeadas, así que los controles se dibujan
sobre un `Canvas` (`ui.py`) y la ventana se redondea con DWM en Windows 11. Al quitar la
barra de título nativa Windows deja de listar la app en la barra de tareas; se corrige
cambiando los estilos extendidos (`WS_EX_APPWINDOW`), pero **después** de posicionar la
ventana, porque reaparecer la reubica.

El overlay es oscuro por necesidad —va sobre video y es lo único que garantiza contraste
sobre cualquier escena—. Su jerarquía es tipográfica, no de cajas: la línea anterior queda
atenuada y más chica, la actual en blanco y con peso.

## Qué cambió en la segunda versión

**1. El problema no era el modelo de traducción, era el texto que recibía.** Es el mismo modelo de antes. Fallaba con frases en
mayúsculas y, cuando dos personas hablaban en el mismo subtítulo, a veces se comía al segundo. Ahora `texto.py` separa turnos y oraciones,
pasa las mayúsculas a escritura normal y quita sonidos y música antes de traducir.

**2. OCR más reciente.** PP-OCRv4 pegaba las palabras en inglés (`WEHAVEFIVEMINUTES`). PP-OCRv6 las separa, y viene incluido en el paquete,
sin descargas.

**3. No leer lo que no cambió.** Un subtítulo dura unas nueve capturas. El video de fondo se mueve, así que comparar la imagen completa no
sirve; se comparan solo los pixeles de las letras. Si siguen iguales, se salta el OCR.

**4. Corregir en lugar de repetir.** Si una lectura sale incompleta, por ejemplo cuando el texto entra con un desvanecido, la siguiente
reemplaza la línea en vez de agregar otra.

**5. Menos dependencias.** Argos Translate cargaba Stanza y PyTorch para separar oraciones, y Stanza buscaba actualizaciones en internet al
abrir la app. Ahora el modelo se usa directamente con CTranslate2.

La mejora de la primera versión se conserva: RapidOCR ampliaba la imagen hasta que su lado corto midiera 736 px; trabajar con el lado largo
bajó la lectura de 2,768 a 252 ms en un Ryzen 5 5600G.

## Resultados

Se escribieron 80 subtítulos con su traducción de referencia: 40 para ajustar y 40 reservados para la prueba final. Se dibujaron sobre fotos
reales en movimiento, con zona de 664x117, varios estilos de letra y compresión de video. Las dos versiones corrieron en la misma
computadora (2 núcleos, sin GPU).

| Prueba final | Antes | Ahora |
|---|---|---|
| Subtítulos leídos sin ningún error | 84 de 117 (72%) | **108 de 117 (92%)** |
| Error por carácter | 2.21% | **0.29%** |
| Calidad de traducción, texto perfecto (chrF++) | 76.5 | **85.7** |
| Calidad de inicio a fin (chrF++, promedio de 3 videos) | 70.8 | **83.0** |
| Líneas repetidas en 3 videos (117 subtítulos) | 8 | **2** |
| Capturas en las que corre el OCR | 100% | **52%** |
| Tiempo medio por captura | 112 ms | **74 ms** |
| Memoria al cargar | 628 MB | **247 MB** |
| Tiempo de carga | 3.8 s | **0.9 s** |

chrF++ va de 0 a 100 y mide el parecido con la traducción de referencia. Por tipo de frase, mejoran las mayúsculas (65 a 73), los diálogos
(80 a 91) y los sonidos y hablantes (40 a 85); las frases normales quedan igual y las coloquiales bajan un poco (82 a 80). Para repetir la medición:

```bash
pip install sacrebleu pillow
python -m unittest discover pruebas
python evaluacion/evaluar.py --fondos carpeta_con_fotos
```

## Límites

- **Las frases hechas siguen fallando.** "Long story short" sale como "larga historia corta": es un límite del modelo.
- **El español tiende al de España** ("coche"), porque así son los datos con los que se entrenó el modelo.
- **Los videos de prueba son simulados** y las referencias son una sola forma válida de traducir; los puntajes sirven para comparar versiones.
- **Un letrero dentro de la zona** puede confundirse con el subtítulo. Conviene marcar la zona ajustada al texto.
- Solo traduce de inglés a español.

## Siguientes pasos

- Medir con grabaciones reales y en la computadora donde se usa a diario.
- Adaptar el modelo al español de México y a frases coloquiales.

---
<sub>Ayuda personal de accesibilidad: traduce en el momento lo que ya estás viendo. No guarda ninguna transcripción en disco.</sub>
