from __future__ import annotations

import io
from pathlib import Path

import fitz
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter, ImageOps

from .config import AppSettings


def render_selected_pages(
    pdf_path: Path, selected_pages: list[int], render_dpi: int
) -> list[tuple[int, Image.Image]]:
    rendered_pages: list[tuple[int, Image.Image]] = []
    with fitz.open(pdf_path) as document:
        for page_number in selected_pages:
            page = document.load_page(page_number)
            pix = page.get_pixmap(dpi=render_dpi)
            img_data = pix.tobytes(output="png")
            image = Image.open(io.BytesIO(img_data)).convert("RGB")
            rendered_pages.append((page_number, image))
    return rendered_pages


def preprocess_page_image(
    image: Image.Image, settings: AppSettings, output_dir: Path | None = None, page_number: int | None = None
) -> Image.Image:
    if not settings.preprocess_enabled:
        return image

    processed = image.convert("RGB")

    if settings.preprocess_grayscale:
        processed = ImageOps.grayscale(processed)

    if settings.preprocess_autocontrast:
        processed = ImageOps.autocontrast(processed)

    if settings.preprocess_contrast != 1.0:
        processed = ImageEnhance.Contrast(processed).enhance(settings.preprocess_contrast)

    if settings.preprocess_sharpness != 1.0:
        processed = ImageEnhance.Sharpness(processed).enhance(settings.preprocess_sharpness)

    if settings.preprocess_median_filter > 0:
        size = settings.preprocess_median_filter
        if size % 2 == 0:
            size += 1
        processed = processed.filter(ImageFilter.MedianFilter(size=size))

    if settings.preprocess_binarize != "off":
        processed = _binarize_image(processed, settings.preprocess_binarize)

    if settings.preprocess_save_images and output_dir is not None and page_number is not None:
        debug_dir = output_dir / "preprocessed_pages"
        debug_dir.mkdir(parents=True, exist_ok=True)
        processed.save(debug_dir / f"page-{page_number + 1}.png")

    return processed.convert("RGB")


def _binarize_image(image: Image.Image, mode: str) -> Image.Image:
    try:
        import cv2
    except ImportError as exc:
        raise RuntimeError(
            "La binarización requiere `opencv-python`, que normalmente ya viene con Pix2Text."
        ) from exc

    gray = np.array(image.convert("L"))
    if mode == "otsu":
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    elif mode == "adaptive":
        binary = cv2.adaptiveThreshold(
            gray,
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            31,
            15,
        )
    else:
        return image
    return Image.fromarray(binary)
