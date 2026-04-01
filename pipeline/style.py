from __future__ import annotations

import numpy as np
from PIL import Image, ImageOps

from .config import AppSettings


def maybe_apply_bold_markdown(
    text: str,
    image: Image.Image,
    settings: AppSettings,
    *,
    is_title: bool,
) -> str:
    if not settings.preserve_bold or is_title:
        return text

    stripped = text.strip()
    if not stripped or stripped.startswith("**") and stripped.endswith("**"):
        return text

    if len(stripped.split()) > settings.bold_max_words:
        return text

    if "\n" in stripped:
        return text

    if is_probably_bold(image, settings.bold_dark_ratio_threshold):
        return f"**{stripped}**"
    return text


def is_probably_bold(image: Image.Image, threshold: float) -> bool:
    gray = ImageOps.grayscale(image)
    arr = np.array(ImageOps.autocontrast(gray))
    if arr.size == 0:
        return False

    # Recorta bordes vacíos para medir mejor el grosor real del texto.
    non_white = arr < 245
    if not np.any(non_white):
        return False

    ys, xs = np.where(non_white)
    cropped = arr[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1]

    try:
        import cv2

        _, binary = cv2.threshold(
            cropped, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU
        )
        dark_ratio = float(np.mean(binary == 0))
    except Exception:
        dark_ratio = float(np.mean(cropped < 160))

    return dark_ratio >= threshold
