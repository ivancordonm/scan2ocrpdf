from __future__ import annotations

import re
from pathlib import Path

from .config import AppSettings
from .runtime import prepare_runtime_cache


def run_pix2text(
    pdf_path: Path,
    selected_pages: list[int],
    output_dir: Path,
    device: str,
    settings: AppSettings,
) -> str:
    prepare_runtime_cache(settings)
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
    if isinstance(export_result, str) and export_result.strip():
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
        combined_parts.append(f"## {md_file.stem}\n\n{content}")
    return "\n\n---\n\n".join(combined_parts)


def normalize_markdown(markdown_text: str) -> str:
    normalized = markdown_text.replace("(figures/", "(pix2text_markdown/figures/")

    replacements = {
        r"\omicron": "o",
        r"\Omicron": "O",
    }
    for source, target in replacements.items():
        normalized = normalized.replace(source, target)

    normalized = re.sub(r"\$o\]\$", r"$o$", normalized)
    normalized = re.sub(r"\\\(o\]\\\)", r"\\(o\\)", normalized)
    return normalized


def save_markdown(markdown_text: str, output_dir: Path) -> Path:
    markdown_path = output_dir / "ocr.md"
    markdown_path.write_text(normalize_markdown(markdown_text), encoding="utf-8")
    return markdown_path
