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

## Salida

Cada ejecución crea una carpeta dentro de `output/` con:

- `ocr.md`: texto OCR en Markdown.
- `ocr.tex`: LaTeX generado a partir del Markdown.
- `ocr.pdf`: PDF generado compilando `ocr.tex` con `xelatex`.
- `selected_pages.pdf`: PDF con las páginas originales seleccionadas.
- `pix2text_markdown/`: exportación cruda generada por Pix2Text.
