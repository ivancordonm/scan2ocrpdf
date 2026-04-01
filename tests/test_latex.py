from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pytest

from pipeline.latex import latex_to_pdf, markdown_to_latex, require_command


def test_require_command_raises_when_missing(monkeypatch) -> None:
    monkeypatch.setattr("pipeline.latex.shutil.which", lambda command: None)

    with pytest.raises(RuntimeError):
        require_command("missing-bin")


def test_markdown_to_latex_success(tmp_path: Path, app_settings, monkeypatch) -> None:
    markdown_path = tmp_path / "ocr.md"
    latex_path = tmp_path / "ocr.tex"
    markdown_path.write_text("# hola", encoding="utf-8")
    monkeypatch.setattr("pipeline.latex.require_command", lambda command: command)

    def fake_run(*args, **kwargs):
        latex_path.write_text("\\documentclass{article}", encoding="utf-8")
        return SimpleNamespace(returncode=0, stderr="", stdout="")

    monkeypatch.setattr("pipeline.latex.subprocess.run", fake_run)

    result = markdown_to_latex(markdown_path, latex_path, app_settings)

    assert result == latex_path
    assert latex_path.exists()


def test_latex_to_pdf_success(tmp_path: Path, app_settings, monkeypatch) -> None:
    latex_path = tmp_path / "ocr.tex"
    latex_path.write_text("\\documentclass{article}", encoding="utf-8")
    monkeypatch.setattr("pipeline.latex.require_command", lambda command: command)

    def fake_run(cmd, cwd, env, capture_output, text, check):
        output_dir = Path(cmd[cmd.index("-output-directory") + 1])
        (output_dir / "ocr.pdf").write_bytes(b"%PDF-1.4")
        (output_dir / "ocr.log").write_text("ok", encoding="utf-8")
        return SimpleNamespace(returncode=0, stderr="", stdout="")

    monkeypatch.setattr("pipeline.latex.subprocess.run", fake_run)

    pdf_path = latex_to_pdf(latex_path, app_settings)

    assert pdf_path.exists()
    assert latex_path.with_suffix(".log").exists()
