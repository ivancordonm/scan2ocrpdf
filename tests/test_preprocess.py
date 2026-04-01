from __future__ import annotations

from dataclasses import replace

from PIL import Image

from pipeline.preprocess import preprocess_page_image, render_selected_pages


def test_render_selected_pages_returns_requested_pages(sample_pdf) -> None:
    rendered = render_selected_pages(sample_pdf, [0, 2], render_dpi=144)

    assert [page_number for page_number, _ in rendered] == [0, 2]
    assert all(image.mode == "RGB" for _, image in rendered)


def test_preprocess_page_image_saves_debug_image(app_settings, tmp_path) -> None:
    settings = replace(
        app_settings,
        preprocess_save_images=True,
        preprocess_binarize="otsu",
        preprocess_median_filter=3,
    )
    image = Image.new("RGB", (80, 40), "white")
    processed = preprocess_page_image(image, settings, tmp_path, page_number=0)

    assert processed.mode == "RGB"
    assert (tmp_path / "preprocessed_pages" / "page-1.png").exists()
