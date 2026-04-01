from __future__ import annotations

import os
import tempfile
from dataclasses import dataclass
from pathlib import Path


ENV_PREFIX = "P2T_"


@dataclass(frozen=True)
class AppSettings:
    input_pdf: Path | None
    pages: str | None
    output_dir: Path
    device: str
    max_pages: int
    render_dpi: int
    preprocess_enabled: bool
    preprocess_grayscale: bool
    preprocess_autocontrast: bool
    preprocess_contrast: float
    preprocess_sharpness: float
    preprocess_median_filter: int
    preprocess_binarize: str
    preprocess_save_images: bool
    preserve_bold: bool
    bold_dark_ratio_threshold: float
    bold_max_words: int
    text_ocr_backend: str
    text_ocr_lang: str
    tesseract_cmd: str | None
    pandoc_bin: str
    xelatex_bin: str
    runtime_cache_dir: Path
    latex_cache_dir: Path


def load_dotenv(dotenv_path: Path = Path(".env")) -> None:
    if not dotenv_path.exists():
        return

    for raw_line in dotenv_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", maxsplit=1)
        key = key.strip()
        value = value.strip().strip("'").strip('"')
        if key:
            os.environ.setdefault(key, value)


def _get_env(name: str, default: str | None = None) -> str | None:
    return os.environ.get(f"{ENV_PREFIX}{name}", default)


def _get_path_env(name: str, default: Path | None = None) -> Path | None:
    value = _get_env(name)
    if value is None or value == "":
        return default
    return Path(value)


def _get_int_env(name: str, default: int) -> int:
    value = _get_env(name)
    if value is None or value == "":
        return default
    return int(value)


def _get_float_env(name: str, default: float) -> float:
    value = _get_env(name)
    if value is None or value == "":
        return default
    return float(value)


def _get_bool_env(name: str, default: bool) -> bool:
    value = _get_env(name)
    if value is None or value == "":
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def load_settings() -> AppSettings:
    load_dotenv()

    temp_root = Path(tempfile.gettempdir())
    return AppSettings(
        input_pdf=_get_path_env("INPUT"),
        pages=_get_env("PAGES"),
        output_dir=_get_path_env("OUTPUT_DIR", Path("output")) or Path("output"),
        device=_get_env("DEVICE", "cpu") or "cpu",
        max_pages=_get_int_env("MAX_PAGES", 2),
        render_dpi=_get_int_env("RENDER_DPI", 300),
        preprocess_enabled=_get_bool_env("PREPROCESS_ENABLED", True),
        preprocess_grayscale=_get_bool_env("PREPROCESS_GRAYSCALE", True),
        preprocess_autocontrast=_get_bool_env("PREPROCESS_AUTOCONTRAST", True),
        preprocess_contrast=_get_float_env("PREPROCESS_CONTRAST", 1.15),
        preprocess_sharpness=_get_float_env("PREPROCESS_SHARPNESS", 1.2),
        preprocess_median_filter=_get_int_env("PREPROCESS_MEDIAN_FILTER", 0),
        preprocess_binarize=_get_env("PREPROCESS_BINARIZE", "off") or "off",
        preprocess_save_images=_get_bool_env("PREPROCESS_SAVE_IMAGES", False),
        preserve_bold=_get_bool_env("PRESERVE_BOLD", True),
        bold_dark_ratio_threshold=_get_float_env("BOLD_DARK_RATIO_THRESHOLD", 0.22),
        bold_max_words=_get_int_env("BOLD_MAX_WORDS", 8),
        text_ocr_backend=_get_env("TEXT_OCR_BACKEND", "auto") or "auto",
        text_ocr_lang=_get_env("TEXT_OCR_LANG", "es") or "es",
        tesseract_cmd=_get_env("TESSERACT_CMD"),
        pandoc_bin=_get_env("PANDOC_BIN", "pandoc") or "pandoc",
        xelatex_bin=_get_env("XELATEX_BIN", "xelatex") or "xelatex",
        runtime_cache_dir=_get_path_env(
            "RUNTIME_CACHE_DIR", temp_root / "pix2text_poc_cache"
        )
        or (temp_root / "pix2text_poc_cache"),
        latex_cache_dir=_get_path_env(
            "LATEX_CACHE_DIR", temp_root / "pix2text_poc_tex"
        )
        or (temp_root / "pix2text_poc_tex"),
    )
