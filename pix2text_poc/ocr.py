from __future__ import annotations

import re
from pathlib import Path

from .config import AppSettings
from .preprocess import preprocess_page_image, render_selected_pages
from .runtime import prepare_runtime_cache
from .style import maybe_apply_bold_markdown
from .text_ocr import (
    build_text_ocr_backend,
    extract_element_image,
    normalize_text_ocr_output,
    should_override_text_element,
)


def run_pix2text(
    pdf_path: Path,
    selected_pages: list[int],
    output_dir: Path,
    device: str,
    settings: AppSettings,
    text_ocr_backend_name: str,
    text_ocr_lang: str,
) -> str:
    prepare_runtime_cache(settings)
    try:
        from pix2text import Pix2Text
        from pix2text.page_elements import Document
    except ImportError as exc:
        raise RuntimeError(
            "No se ha encontrado `pix2text`. Instala dependencias con "
            "`pip install -r requirements.txt`."
        ) from exc

    normalized_device = "cuda" if device == "gpu" else device
    p2t = Pix2Text.from_config(
        total_configs={"languages": ("es", "en")},
        enable_table=False,
        device=normalized_device,
    )
    pages = []
    for page_number, image in render_selected_pages(
        pdf_path, selected_pages, settings.render_dpi
    ):
        processed_image = preprocess_page_image(
            image,
            settings,
            output_dir=output_dir,
            page_number=page_number,
        )
        page = p2t.recognize_page(
            processed_image,
            page_number=page_number,
            page_id=str(page_number),
            table_as_image=True,
        )
        pages.append(page)

    doc = Document(
        number=0,
        id=pdf_path.stem,
        pages=pages,
        spellchecker=p2t.text_formula_ocr.spellchecker,
        config={},
    )
    apply_hybrid_text_ocr(doc, settings, text_ocr_backend_name, text_ocr_lang)

    bundle_dir = output_dir / "pix2text_markdown"
    bundle_dir.mkdir(parents=True, exist_ok=True)
    export_result = doc.to_markdown(str(bundle_dir))

    markdown_text = extract_markdown_text(bundle_dir, export_result)
    if not markdown_text.strip():
        raise RuntimeError("Pix2Text no devolvió contenido Markdown.")
    return markdown_text


def apply_hybrid_text_ocr(
    doc: object,
    settings: AppSettings,
    backend_name: str,
    lang: str,
) -> None:
    text_backend = build_text_ocr_backend(backend_name, lang, settings)
    if text_backend.name == "pix2text":
        return

    for page in getattr(doc, "pages", []):
        for element in getattr(page, "elements", []):
            if not should_override_text_element(element):
                continue

            element_image = extract_element_image(element)
            result = text_backend.recognize(element_image)
            cleaned_text = normalize_text_ocr_output(
                result.text,
                is_title=getattr(element.type, "name", "") == "TITLE",
            )
            if cleaned_text:
                element.text = maybe_apply_bold_markdown(
                    cleaned_text,
                    element_image,
                    settings,
                    is_title=getattr(element.type, "name", "") == "TITLE",
                )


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
