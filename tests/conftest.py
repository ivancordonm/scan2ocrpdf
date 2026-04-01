from __future__ import annotations

from pathlib import Path

from PIL import Image
import fitz
import pytest

from pipeline.config import AppSettings


@pytest.fixture
def app_settings(tmp_path: Path) -> AppSettings:
    return AppSettings(
        input_pdf=None,
        pages=None,
        output_dir=tmp_path / "output",
        device="cpu",
        max_pages=2,
        render_dpi=300,
        preprocess_enabled=True,
        preprocess_grayscale=True,
        preprocess_autocontrast=True,
        preprocess_contrast=1.15,
        preprocess_sharpness=1.2,
        preprocess_median_filter=0,
        preprocess_binarize="off",
        preprocess_save_images=False,
        preserve_bold=True,
        bold_dark_ratio_threshold=0.22,
        bold_max_words=8,
        text_ocr_backend="auto",
        text_ocr_lang="es",
        tesseract_cmd=None,
        pandoc_bin="pandoc",
        xelatex_bin="xelatex",
        runtime_cache_dir=tmp_path / "runtime-cache",
        latex_cache_dir=tmp_path / "latex-cache",
    )


@pytest.fixture
def sample_pdf(tmp_path: Path) -> Path:
    pdf_path = tmp_path / "sample.pdf"
    doc = fitz.open()
    for idx in range(3):
        page = doc.new_page()
        page.insert_text((72, 72), f"Page {idx + 1}")
    doc.save(pdf_path)
    doc.close()
    return pdf_path


@pytest.fixture
def sample_image() -> Image.Image:
    return Image.new("RGB", (120, 40), "white")
