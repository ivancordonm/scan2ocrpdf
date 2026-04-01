# Pix2Text PDF OCR mínimo

Aplicación mínima en Python para:

1. Cargar un PDF.
2. Procesar un máximo de 2 páginas con `pix2text`.
3. Sacar el OCR en Markdown.
4. Convertir ese Markdown a LaTeX.
5. Compilar ese LaTeX a PDF.

## Instalación

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Nota: la primera ejecución de `pix2text` descargará sus modelos.

Para la salida final a PDF, la app usa `pandoc` + `xelatex`.

Para el OCR híbrido:

- `pix2text` se usa para layout y fórmulas.
- un OCR textual externo se puede usar para bloques de texto en español.
- el backend textual puede ser `paddleocr`, `tesseract`, `auto` o `pix2text`.
- el PDF se rasteriza y puede preprocesarse antes del OCR, útil para fotocopias.
- la negrita puede preservarse de forma heurística en bloques cortos.

Instalación opcional para OCR textual:

- `paddleocr`: instalar `paddlepaddle` y `paddleocr`.
- `tesseract`: además de `pytesseract`, necesitas el binario `tesseract` y el idioma español `spa`.

Si no hay backend textual disponible, `auto` cae de nuevo en `pix2text`.

## Configuración con `.env`

Puedes copiar `.env.example` a `.env` y ajustar los valores por defecto:

```bash
cp .env.example .env
```

La prioridad de configuración es:

1. Parámetros por CLI.
2. Variables de `.env`.
3. Valores por defecto del código.

## Uso

Si no pasas `--input`, se abrirá un selector de archivo:

```bash
python app.py
```

Ejemplo indicando PDF y páginas:

```bash
python app.py --input /ruta/al/archivo.pdf --pages 1,2
```

También acepta rango:

```bash
python app.py --input /ruta/al/archivo.pdf --pages 1-2
```

Ejemplo usando OCR textual híbrido:

```bash
python app.py --input /ruta/al/archivo.pdf --pages 1-2 --text-ocr-backend auto --text-ocr-lang es
```

Ejemplo para PDF tipo fotocopia:

```bash
python app.py --input /ruta/al/archivo.pdf --pages 1-2 --render-dpi 350 --preprocess-binarize otsu
```

Ejemplo con preservación heurística de negrita:

```bash
python app.py --input /ruta/al/archivo.pdf --pages 1-2 --bold-dark-ratio-threshold 0.24
```

## Estructura

- `app.py`: punto de entrada mínimo.
- `pix2text_poc/config.py`: carga de `.env` y valores de configuración.
- `pix2text_poc/cli.py`: argumentos CLI.
- `pix2text_poc/pdf_ops.py`: validación y manejo de PDFs.
- `pix2text_poc/preprocess.py`: renderizado y mejora de páginas antes del OCR.
- `pix2text_poc/ocr.py`: integración con Pix2Text y normalización de Markdown.
- `pix2text_poc/style.py`: heurísticas de preservación de estilos como negrita.
- `pix2text_poc/text_ocr.py`: backends OCR para texto no matemático.
- `pix2text_poc/latex.py`: conversión Markdown -> LaTeX -> PDF.
- `pix2text_poc/runtime.py`: cachés de runtime para Pix2Text y LaTeX.
- `pix2text_poc/main.py`: orquestación principal.

## Salida

Cada ejecución crea una carpeta dentro de `output/` con:

- `ocr.md`: texto OCR en Markdown.
- `ocr.tex`: LaTeX generado a partir del Markdown.
- `ocr.pdf`: PDF generado compilando `ocr.tex` con `xelatex`.
- `selected_pages.pdf`: PDF con las páginas originales seleccionadas.
- `pix2text_markdown/`: exportación cruda generada por Pix2Text.
