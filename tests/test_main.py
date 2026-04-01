from __future__ import annotations

from argparse import Namespace
from pathlib import Path

from pipeline.config import AppSettings
from pipeline.main import main


def test_main_orchestrates_pipeline(tmp_path: Path, monkeypatch, app_settings: AppSettings) -> None:
    pdf_path = tmp_path / "input.pdf"
    pdf_path.write_bytes(b"%PDF-1.4")
    output_dir = tmp_path / "out"

    args = Namespace(
        input=pdf_path,
        pages="1,2",
        output_dir=output_dir,
        device="cpu",
        render_dpi=200,
        no_preprocess=None,
        preprocess_contrast=1.3,
        preprocess_sharpness=1.1,
        preprocess_median_filter=0,
        preprocess_binarize="off",
        preprocess_save_images=None,
        no_preserve_bold=None,
        bold_dark_ratio_threshold=0.3,
        text_ocr_backend="pix2text",
        text_ocr_lang="es",
    )

    monkeypatch.setattr("pipeline.main.load_settings", lambda: app_settings)
    monkeypatch.setattr("pipeline.main.parse_args", lambda settings: args)
    monkeypatch.setattr("pipeline.main.resolve_selected_pages", lambda pdf_path, pages, max_pages: [0, 1])
    monkeypatch.setattr("pipeline.main.create_output_dir", lambda root, pdf_path: output_dir)
    monkeypatch.setattr("pipeline.main.run_pix2text", lambda *a, **k: "# md")
    monkeypatch.setattr("pipeline.main.save_markdown", lambda markdown, output_dir: output_dir / "ocr.md")
    monkeypatch.setattr("pipeline.main.export_selected_pages_pdf", lambda *a, **k: output_dir / "selected_pages.pdf")
    monkeypatch.setattr("pipeline.main.markdown_to_latex_and_pdf", lambda *a, **k: (output_dir / "ocr.tex", output_dir / "ocr.pdf"))

    exit_code = main()

    assert exit_code == 0
