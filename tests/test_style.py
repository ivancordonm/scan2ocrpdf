from __future__ import annotations

from dataclasses import replace

from PIL import Image, ImageDraw

from pipeline.style import is_probably_bold, maybe_apply_bold_markdown


def test_is_probably_bold_detects_dense_text_area(app_settings) -> None:
    image = Image.new("RGB", (120, 40), "white")
    draw = ImageDraw.Draw(image)
    draw.rectangle((10, 10, 110, 30), fill="black")

    assert is_probably_bold(image, app_settings.bold_dark_ratio_threshold)


def test_maybe_apply_bold_markdown_wraps_short_text(app_settings) -> None:
    image = Image.new("RGB", (120, 40), "white")
    draw = ImageDraw.Draw(image)
    draw.rectangle((10, 10, 110, 30), fill="black")

    result = maybe_apply_bold_markdown("Resumen", image, app_settings, is_title=False)

    assert result == "**Resumen**"


def test_maybe_apply_bold_markdown_skips_long_text(app_settings) -> None:
    image = Image.new("RGB", (120, 40), "white")
    settings = replace(app_settings, bold_max_words=2)

    result = maybe_apply_bold_markdown(
        "texto demasiado largo para negrita", image, settings, is_title=False
    )

    assert result == "texto demasiado largo para negrita"
