from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

from .config import AppSettings
from .runtime import prepare_latex_env


def require_command(command: str) -> str:
    command_path = shutil.which(command)
    if not command_path:
        raise RuntimeError(f"No se encontró el comando requerido: {command}")
    return command_path


def markdown_to_latex(
    markdown_path: Path, latex_path: Path, settings: AppSettings
) -> Path:
    pandoc = require_command(settings.pandoc_bin)
    result = subprocess.run(
        [
            pandoc,
            "--from",
            "markdown",
            "--to",
            "latex",
            "--standalone",
            "--wrap=preserve",
            "--resource-path",
            str(markdown_path.parent),
            "--output",
            str(latex_path),
            str(markdown_path),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(f"Pandoc falló al generar LaTeX:\n{result.stderr.strip()}")
    if not latex_path.exists():
        raise RuntimeError("Pandoc terminó sin generar el archivo LaTeX.")
    return latex_path


def latex_to_pdf(latex_path: Path, settings: AppSettings) -> Path:
    xelatex = require_command(settings.xelatex_bin)
    env = prepare_latex_env(settings)

    with tempfile.TemporaryDirectory(prefix="pix2text-tex-") as temp_build_dir:
        temp_build_path = Path(temp_build_dir)
        result = subprocess.run(
            [
                xelatex,
                "-interaction=nonstopmode",
                "-halt-on-error",
                "-output-directory",
                str(temp_build_path),
                latex_path.name,
            ],
            cwd=latex_path.parent,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )

        built_pdf = temp_build_path / latex_path.with_suffix(".pdf").name
        built_log = temp_build_path / latex_path.with_suffix(".log").name
        final_pdf = latex_path.with_suffix(".pdf")
        final_log = latex_path.with_suffix(".log")

        if built_log.exists():
            shutil.copy2(built_log, final_log)

        if result.returncode != 0:
            compiler_output = "\n".join(
                chunk for chunk in (result.stdout.strip(), result.stderr.strip()) if chunk
            )
            raise RuntimeError(
                f"XeLaTeX falló al generar el PDF. Revisa {final_log}.\n{compiler_output}"
            )

        if not built_pdf.exists():
            raise RuntimeError("XeLaTeX terminó sin generar el PDF.")

        shutil.copy2(built_pdf, final_pdf)
        return final_pdf


def markdown_to_latex_and_pdf(
    markdown_path: Path, output_dir: Path, settings: AppSettings
) -> tuple[Path, Path]:
    latex_path = output_dir / "ocr.tex"
    markdown_to_latex(markdown_path, latex_path, settings)
    pdf_path = latex_to_pdf(latex_path, settings)
    return latex_path, pdf_path
