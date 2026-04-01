from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

import fitz


MAX_PAGES = 2


def prepare_runtime_cache() -> None:
    cache_root = Path(tempfile.gettempdir()) / "pix2text_poc_cache"
    matplotlib_dir = cache_root / "matplotlib"
    fontconfig_dir = cache_root / "fontconfig"
    pix2text_dir = cache_root / "pix2text"
    ultralytics_dir = cache_root / "ultralytics"
    matplotlib_dir.mkdir(parents=True, exist_ok=True)
    fontconfig_dir.mkdir(parents=True, exist_ok=True)
    pix2text_dir.mkdir(parents=True, exist_ok=True)
    ultralytics_dir.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("XDG_CACHE_HOME", str(cache_root))
    os.environ.setdefault("MPLCONFIGDIR", str(matplotlib_dir))
    os.environ.setdefault("FONTCONFIG_CACHE", str(fontconfig_dir))
    os.environ.setdefault("PIX2TEXT_HOME", str(pix2text_dir))
    os.environ.setdefault("YOLO_CONFIG_DIR", str(ultralytics_dir))


def prepare_latex_cache() -> dict[str, str]:
    env = os.environ.copy()
    cache_root = Path(tempfile.gettempdir()) / "pix2text_poc_tex"
    texmfvar = cache_root / "texmf-var"
    texmfconfig = cache_root / "texmf-config"
    texmfhome = cache_root / "texmf-home"
    for directory in (texmfvar, texmfconfig, texmfhome):
        directory.mkdir(parents=True, exist_ok=True)
    env.setdefault("TEXMFVAR", str(texmfvar))
    env.setdefault("TEXMFCONFIG", str(texmfconfig))
    env.setdefault("TEXMFHOME", str(texmfhome))
    return env


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "OCR mínimo para PDFs matemáticos con Pix2Text. "
            "Genera Markdown, LaTeX y PDF a partir de hasta 2 páginas."
        )
    )
    parser.add_argument(
        "--input",
        type=Path,
        help="Ruta al PDF de entrada. Si no se indica, se abre un selector de archivo.",
    )
    parser.add_argument(
        "--pages",
        help="Páginas a procesar (1-based). Formatos válidos: 1,2 o 1-2.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("output"),
        help="Directorio raíz donde se guardan los resultados.",
    )
    parser.add_argument(
        "--device",
        default="cpu",
        choices=("cpu", "cuda", "gpu"),
        help="Dispositivo para Pix2Text. Por simplicidad se usa CPU por defecto.",
    )
    return parser.parse_args()


def choose_pdf_with_dialog() -> Path | None:
    try:
        import tkinter as tk
        from tkinter import filedialog
    except Exception:
        return None

    root = tk.Tk()
    root.withdraw()
    selected = filedialog.askopenfilename(
        title="Selecciona un PDF",
        filetypes=[("PDF files", "*.pdf")],
    )
    root.destroy()
    return Path(selected) if selected else None


def parse_pages_spec(spec: str, total_pages: int) -> list[int]:
    spec = spec.strip()
    if not spec:
        raise ValueError("El valor de --pages no puede estar vacío.")

    pages: list[int] = []
    if "-" in spec:
        start_text, end_text = spec.split("-", maxsplit=1)
        start = int(start_text)
        end = int(end_text)
        if start > end:
            raise ValueError("El rango de --pages es inválido.")
        pages = list(range(start, end + 1))
    else:
        pages = [int(chunk.strip()) for chunk in spec.split(",") if chunk.strip()]

    unique_pages = sorted(set(pages))
    if not unique_pages:
        raise ValueError("No se han podido interpretar las páginas pedidas.")
    if len(unique_pages) > MAX_PAGES:
        raise ValueError(f"Solo se permiten {MAX_PAGES} páginas como máximo.")
    if min(unique_pages) < 1 or max(unique_pages) > total_pages:
        raise ValueError(
            f"Las páginas deben estar entre 1 y {total_pages}."
        )
    return [page - 1 for page in unique_pages]


def resolve_selected_pages(pdf_path: Path, pages_spec: str | None) -> list[int]:
    with fitz.open(pdf_path) as document:
        total_pages = document.page_count

    if total_pages == 0:
        raise ValueError("El PDF no contiene páginas.")

    if pages_spec:
        return parse_pages_spec(pages_spec, total_pages)

    if total_pages > MAX_PAGES:
        raise ValueError(
            f"El PDF tiene {total_pages} páginas. "
            f"Usa --pages para elegir una o dos páginas concretas."
        )
    return list(range(total_pages))


def create_output_dir(root: Path, pdf_path: Path) -> Path:
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    output_dir = root / f"{pdf_path.stem}-{timestamp}"
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir


def run_pix2text(pdf_path: Path, selected_pages: list[int], output_dir: Path, device: str) -> str:
    prepare_runtime_cache()
    try:
        from pix2text import Pix2Text
    except ImportError as exc:
        raise RuntimeError(
            "No se ha encontrado `pix2text`. Instala dependencias con "
            "`pip install -r requirements.txt`."
        ) from exc

    normalized_device = "cuda" if device == "gpu" else device
    p2t = Pix2Text.from_config(enable_table=False, device=normalized_device)
    doc = p2t.recognize_pdf(
        str(pdf_path),
        page_numbers=selected_pages,
        table_as_image=True,
    )

    bundle_dir = output_dir / "pix2text_markdown"
    bundle_dir.mkdir(parents=True, exist_ok=True)
    export_result = doc.to_markdown(str(bundle_dir))

    markdown_text = extract_markdown_text(bundle_dir, export_result)
    if not markdown_text.strip():
        raise RuntimeError("Pix2Text no devolvió contenido Markdown.")
    return markdown_text


def extract_markdown_text(bundle_dir: Path, export_result: object) -> str:
    if isinstance(export_result, str):
        if export_result.strip():
            return export_result

    output_md = bundle_dir / "output.md"
    if output_md.is_file():
        return output_md.read_text(encoding="utf-8")

    nested_files = sorted(bundle_dir.rglob("*.md"))
    if not nested_files:
        raise RuntimeError(
            "Pix2Text exportó el resultado, pero no se encontró ningún archivo .md."
        )

    combined_parts: list[str] = []
    for md_file in nested_files:
        content = md_file.read_text(encoding="utf-8").strip()
        if not content:
            continue
        title = f"## {md_file.stem}"
        combined_parts.append(f"{title}\n\n{content}")
    return "\n\n---\n\n".join(combined_parts)


def normalize_markdown(markdown_text: str) -> str:
    # Pix2Text suele exportar figuras relativas a `figures/` dentro de su carpeta de bundle.
    normalized = markdown_text.replace("(figures/", "(pix2text_markdown/figures/")

    # Algunas salidas OCR generan macros no soportadas por LaTeX estándar.
    # `\omicron` no existe como comando matemático y hace fallar la compilación.
    replacements = {
        r"\omicron": "o",
        r"\Omicron": "O",
    }
    for source, target in replacements.items():
        normalized = normalized.replace(source, target)

    # Corrige restos frecuentes del OCR como `o]` dentro de modo matemático.
    normalized = re.sub(r"\$o\]\$", r"$o$", normalized)
    normalized = re.sub(r"\\\(o\]\\\)", r"\\(o\\)", normalized)
    return normalized


def save_markdown(markdown_text: str, output_dir: Path) -> Path:
    markdown_path = output_dir / "ocr.md"
    markdown_path.write_text(normalize_markdown(markdown_text), encoding="utf-8")
    return markdown_path


def export_selected_pages_pdf(pdf_path: Path, selected_pages: list[int], output_dir: Path) -> Path:
    output_pdf = output_dir / "selected_pages.pdf"
    with fitz.open(pdf_path) as source, fitz.open() as target:
        for page_number in selected_pages:
            target.insert_pdf(source, from_page=page_number, to_page=page_number)
        target.save(output_pdf)
    return output_pdf


def require_command(command: str) -> str:
    command_path = shutil.which(command)
    if not command_path:
        raise RuntimeError(f"No se encontró el comando requerido: {command}")
    return command_path


def markdown_to_latex(markdown_path: Path, latex_path: Path) -> Path:
    pandoc = require_command("pandoc")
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


def latex_to_pdf(latex_path: Path) -> Path:
    xelatex = require_command("xelatex")
    env = prepare_latex_cache()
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


def markdown_to_latex_and_pdf(markdown_path: Path, output_dir: Path) -> tuple[Path, Path]:
    latex_path = output_dir / "ocr.tex"
    markdown_to_latex(markdown_path, latex_path)
    pdf_path = latex_to_pdf(latex_path)
    return latex_path, pdf_path


def main() -> int:
    args = parse_args()
    pdf_path = args.input or choose_pdf_with_dialog()

    if not pdf_path:
        print(
            "No se ha seleccionado ningún PDF. Usa --input si no tienes selector gráfico.",
            file=sys.stderr,
        )
        return 1

    pdf_path = pdf_path.expanduser().resolve()
    if not pdf_path.exists():
        print(f"No existe el archivo: {pdf_path}", file=sys.stderr)
        return 1
    if pdf_path.suffix.lower() != ".pdf":
        print("El archivo seleccionado no es un PDF.", file=sys.stderr)
        return 1

    try:
        selected_pages = resolve_selected_pages(pdf_path, args.pages)
        output_dir = create_output_dir(args.output_dir, pdf_path)
        markdown_text = run_pix2text(pdf_path, selected_pages, output_dir, args.device)
        markdown_path = save_markdown(markdown_text, output_dir)
        original_pages_pdf = export_selected_pages_pdf(pdf_path, selected_pages, output_dir)
        latex_path, ocr_pdf = markdown_to_latex_and_pdf(markdown_path, output_dir)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    pretty_pages = ", ".join(str(page + 1) for page in selected_pages)
    print(f"PDF procesado: {pdf_path}")
    print(f"Páginas OCR: {pretty_pages}")
    print(f"Markdown: {markdown_path}")
    print(f"LaTeX: {latex_path}")
    print(f"PDF OCR: {ocr_pdf}")
    print(f"PDF páginas seleccionadas: {original_pages_pdf}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
