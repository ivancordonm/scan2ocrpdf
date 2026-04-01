from __future__ import annotations

import argparse
from pathlib import Path

from .config import AppSettings


def parse_args(settings: AppSettings) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "OCR mínimo para PDFs matemáticos con Pix2Text. "
            "Genera Markdown, LaTeX y PDF a partir de hasta 2 páginas."
        )
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=settings.input_pdf,
        help="Ruta al PDF de entrada. Si no se indica, se abre un selector de archivo.",
    )
    parser.add_argument(
        "--pages",
        default=settings.pages,
        help="Páginas a procesar (1-based). Formatos válidos: 1,2 o 1-2.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=settings.output_dir,
        help="Directorio raíz donde se guardan los resultados.",
    )
    parser.add_argument(
        "--device",
        default=settings.device,
        choices=("cpu", "cuda", "gpu"),
        help="Dispositivo para Pix2Text.",
    )
    parser.add_argument(
        "--render-dpi",
        type=int,
        default=settings.render_dpi,
        help="DPI para rasterizar las páginas del PDF antes del OCR.",
    )
    parser.add_argument(
        "--no-preprocess",
        action="store_true",
        default=None,
        help="Desactiva el preprocesado de imagen antes del OCR.",
    )
    parser.add_argument(
        "--preprocess-contrast",
        type=float,
        default=settings.preprocess_contrast,
        help="Factor de contraste para el preprocesado.",
    )
    parser.add_argument(
        "--preprocess-sharpness",
        type=float,
        default=settings.preprocess_sharpness,
        help="Factor de nitidez para el preprocesado.",
    )
    parser.add_argument(
        "--preprocess-median-filter",
        type=int,
        default=settings.preprocess_median_filter,
        help="Tamaño del filtro de mediana. 0 desactiva.",
    )
    parser.add_argument(
        "--preprocess-binarize",
        default=settings.preprocess_binarize,
        choices=("off", "otsu", "adaptive"),
        help="Binarización opcional para PDFs tipo fotocopia.",
    )
    parser.add_argument(
        "--preprocess-save-images",
        action="store_true",
        default=None,
        help="Guarda las páginas preprocesadas para inspección.",
    )
    parser.add_argument(
        "--no-preserve-bold",
        action="store_true",
        default=None,
        help="Desactiva la preservación heurística de negritas en bloques cortos.",
    )
    parser.add_argument(
        "--bold-dark-ratio-threshold",
        type=float,
        default=settings.bold_dark_ratio_threshold,
        help="Umbral heurístico para marcar un bloque corto como negrita.",
    )
    parser.add_argument(
        "--text-ocr-backend",
        default=settings.text_ocr_backend,
        choices=("auto", "paddleocr", "tesseract", "pix2text"),
        help="Backend OCR para bloques de texto no matemático.",
    )
    parser.add_argument(
        "--text-ocr-lang",
        default=settings.text_ocr_lang,
        help="Idioma para el OCR textual externo. Ejemplo: es, en, spa.",
    )
    return parser.parse_args()
