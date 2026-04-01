from __future__ import annotations

from pathlib import Path

from pipeline.config import load_settings


def test_load_settings_reads_dotenv_and_env_override(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    (tmp_path / ".env").write_text(
        "\n".join(
            [
                "P2T_DEVICE=cpu",
                "P2T_MAX_PAGES=4",
                "P2T_TEXT_OCR_BACKEND=tesseract",
                "P2T_PREPROCESS_BINARIZE=otsu",
            ]
        ),
        encoding="utf-8",
    )
    monkeypatch.setenv("P2T_DEVICE", "gpu")

    settings = load_settings()

    assert settings.device == "gpu"
    assert settings.max_pages == 4
    assert settings.text_ocr_backend == "tesseract"
    assert settings.preprocess_binarize == "otsu"
