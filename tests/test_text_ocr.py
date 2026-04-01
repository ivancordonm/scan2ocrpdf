from __future__ import annotations

from types import SimpleNamespace

from PIL import Image

from pipeline.text_ocr import (
    NullBackend,
    _extract_paddle_lines,
    build_text_ocr_backend,
    normalize_lang_for_backend,
    normalize_text_ocr_output,
    should_override_text_element,
)


def test_normalize_lang_for_backend_maps_expected_values() -> None:
    assert normalize_lang_for_backend("tesseract", "es") == "spa"
    assert normalize_lang_for_backend("paddleocr", "spa") == "es"


def test_extract_paddle_lines_reads_api_shape() -> None:
    result = [[[[0, 0]], ("Hola", 0.99)], [[[1, 1]], ("Mundo", 0.95)]]

    assert _extract_paddle_lines(result) == ["Hola", "Mundo"]


def test_build_text_ocr_backend_auto_falls_back_to_null(app_settings, monkeypatch) -> None:
    monkeypatch.setattr(
        "pipeline.text_ocr.PaddleOCRBackend",
        lambda lang: (_ for _ in ()).throw(RuntimeError("missing")),
    )
    monkeypatch.setattr(
        "pipeline.text_ocr.TesseractBackend",
        lambda lang, tesseract_cmd=None: (_ for _ in ()).throw(RuntimeError("missing")),
    )

    backend = build_text_ocr_backend("auto", "es", app_settings)

    assert isinstance(backend, NullBackend)


def test_should_override_text_element_and_normalize_output() -> None:
    text_element = SimpleNamespace(type=SimpleNamespace(name="TEXT"))
    formula_element = SimpleNamespace(type=SimpleNamespace(name="FORMULA"))

    assert should_override_text_element(text_element) is True
    assert should_override_text_element(formula_element) is False
    assert normalize_text_ocr_output(" Hola \n Mundo ", is_title=True) == "Hola Mundo"
    assert normalize_text_ocr_output(" Hola \n Mundo ", is_title=False) == "Hola\nMundo"
