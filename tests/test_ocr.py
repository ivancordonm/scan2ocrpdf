from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

from PIL import Image

from pipeline.ocr import (
    apply_hybrid_text_ocr,
    extract_markdown_text,
    normalize_markdown,
)


def test_extract_markdown_text_prefers_output_md(tmp_path: Path) -> None:
    bundle_dir = tmp_path / "bundle"
    bundle_dir.mkdir()
    output_md = bundle_dir / "output.md"
    output_md.write_text("# hola", encoding="utf-8")

    assert extract_markdown_text(bundle_dir, export_result=None) == "# hola"


def test_normalize_markdown_fixes_common_latex_artifacts() -> None:
    source = r"texto \omicron y $o]$ y \(\omicron]\) ![](figures/a.png)"
    normalized = normalize_markdown(source)

    assert r"\omicron" not in normalized
    assert "$o$" in normalized
    assert r"\(o\)" in normalized
    assert "pix2text_markdown/figures/a.png" in normalized


def test_apply_hybrid_text_ocr_updates_only_text_elements(app_settings, monkeypatch) -> None:
    total_img = Image.new("RGB", (100, 40), "white")
    text_element = SimpleNamespace(
        type=SimpleNamespace(name="TEXT"),
        total_img=total_img,
        box=(0, 0, 50, 20),
        text="viejo",
    )
    formula_element = SimpleNamespace(
        type=SimpleNamespace(name="FORMULA"),
        total_img=total_img,
        box=(0, 0, 50, 20),
        text="formula",
    )
    doc = SimpleNamespace(pages=[SimpleNamespace(elements=[text_element, formula_element])])

    fake_backend = SimpleNamespace(recognize=lambda image: SimpleNamespace(text="nuevo", score=1.0), name="fake")
    monkeypatch.setattr("pipeline.ocr.build_text_ocr_backend", lambda backend, lang, settings: fake_backend)
    monkeypatch.setattr("pipeline.ocr.maybe_apply_bold_markdown", lambda text, image, settings, is_title=False: f"**{text}**")

    apply_hybrid_text_ocr(doc, app_settings, "auto", "es")

    assert text_element.text == "**nuevo**"
    assert formula_element.text == "formula"
