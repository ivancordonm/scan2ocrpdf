from __future__ import annotations

import shutil
from dataclasses import dataclass
from typing import Iterable

import numpy as np
from PIL import Image

from .config import AppSettings


TEXTUAL_ELEMENT_NAMES = {"TEXT", "TITLE"}


@dataclass
class TextOCRResult:
    text: str
    score: float | None = None


class TextOCRBackend:
    name = "unknown"

    def recognize(self, image: Image.Image) -> TextOCRResult:
        raise NotImplementedError


class PaddleOCRBackend(TextOCRBackend):
    name = "paddleocr"

    def __init__(self, lang: str):
        try:
            from paddleocr import PaddleOCR
        except ImportError as exc:
            raise RuntimeError(
                "El backend `paddleocr` requiere instalar `paddleocr` y `paddlepaddle`."
            ) from exc

        self.lang = normalize_lang_for_backend("paddleocr", lang)
        self.engine = PaddleOCR(use_angle_cls=False, lang=self.lang, show_log=False)

    def recognize(self, image: Image.Image) -> TextOCRResult:
        result = self.engine.ocr(np.array(image), cls=False)
        lines = _extract_paddle_lines(result)
        text = "\n".join(line for line in lines if line).strip()
        return TextOCRResult(text=text, score=None)


class TesseractBackend(TextOCRBackend):
    name = "tesseract"

    def __init__(self, lang: str, tesseract_cmd: str | None = None):
        try:
            import pytesseract
        except ImportError as exc:
            raise RuntimeError(
                "El backend `tesseract` requiere instalar `pytesseract`."
            ) from exc

        self.pytesseract = pytesseract
        self.lang = normalize_lang_for_backend("tesseract", lang)
        if tesseract_cmd:
            self.pytesseract.pytesseract.tesseract_cmd = tesseract_cmd

        available_langs = set(self.pytesseract.get_languages(config=""))
        if self.lang not in available_langs:
            raise RuntimeError(
                f"Tesseract no tiene instalado el idioma `{self.lang}`. Disponibles: {sorted(available_langs)}"
            )

    def recognize(self, image: Image.Image) -> TextOCRResult:
        text = self.pytesseract.image_to_string(image, lang=self.lang)
        return TextOCRResult(text=text.strip(), score=None)


class NullBackend(TextOCRBackend):
    name = "pix2text"

    def recognize(self, image: Image.Image) -> TextOCRResult:
        return TextOCRResult(text="")


def _extract_paddle_lines(result: object) -> list[str]:
    lines: list[str] = []
    if not isinstance(result, list):
        return lines

    items: Iterable = result
    if len(result) == 1 and isinstance(result[0], list):
        items = result[0]

    for item in items:
        if (
            isinstance(item, list)
            and len(item) >= 2
            and isinstance(item[1], tuple)
            and len(item[1]) >= 1
        ):
            text = item[1][0]
            if isinstance(text, str):
                lines.append(text.strip())
    return lines


def normalize_lang_for_backend(backend_name: str, lang: str) -> str:
    lang = lang.strip().lower()
    if backend_name == "tesseract":
        return {
            "es": "spa",
            "en": "eng",
        }.get(lang, lang)
    if backend_name == "paddleocr":
        return {
            "spa": "es",
            "eng": "en",
        }.get(lang, lang)
    return lang


def build_text_ocr_backend(
    backend_name: str, lang: str, settings: AppSettings
) -> TextOCRBackend:
    if backend_name == "pix2text":
        return NullBackend()
    if backend_name == "paddleocr":
        return PaddleOCRBackend(lang=lang)
    if backend_name == "tesseract":
        return TesseractBackend(lang=lang, tesseract_cmd=settings.tesseract_cmd)
    if backend_name == "auto":
        for candidate in ("paddleocr", "tesseract", "pix2text"):
            try:
                return build_text_ocr_backend(candidate, lang, settings)
            except RuntimeError:
                continue
    raise RuntimeError(f"Backend de OCR textual no soportado: {backend_name}")


def should_override_text_element(element: object) -> bool:
    element_type = getattr(getattr(element, "type", None), "name", "")
    return element_type in TEXTUAL_ELEMENT_NAMES


def extract_element_image(element: object) -> Image.Image:
    return element.total_img.crop(element.box)


def normalize_text_ocr_output(text: str, is_title: bool) -> str:
    normalized = "\n".join(line.strip() for line in text.splitlines() if line.strip()).strip()
    if is_title:
        return " ".join(normalized.split())
    return normalized
