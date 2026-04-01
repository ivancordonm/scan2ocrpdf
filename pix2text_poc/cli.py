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
    return parser.parse_args()
