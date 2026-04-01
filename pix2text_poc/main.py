from __future__ import annotations

import sys
from dataclasses import replace

from .cli import parse_args
from .config import load_settings
from .latex import markdown_to_latex_and_pdf
from .ocr import run_pix2text, save_markdown
from .pdf_ops import (
    choose_pdf_with_dialog,
    create_output_dir,
    export_selected_pages_pdf,
    resolve_selected_pages,
)


def main() -> int:
    settings = load_settings()
    args = parse_args(settings)
    preprocess_enabled = (
        settings.preprocess_enabled if args.no_preprocess is None else not args.no_preprocess
    )
    preprocess_save_images = (
        settings.preprocess_save_images
        if args.preprocess_save_images is None
        else args.preprocess_save_images
    )
    preserve_bold = (
        settings.preserve_bold if args.no_preserve_bold is None else not args.no_preserve_bold
    )
    effective_settings = replace(
        settings,
        output_dir=args.output_dir,
        device=args.device,
        render_dpi=args.render_dpi,
        preprocess_enabled=preprocess_enabled,
        preprocess_contrast=args.preprocess_contrast,
        preprocess_sharpness=args.preprocess_sharpness,
        preprocess_median_filter=args.preprocess_median_filter,
        preprocess_binarize=args.preprocess_binarize,
        preprocess_save_images=preprocess_save_images,
        preserve_bold=preserve_bold,
        bold_dark_ratio_threshold=args.bold_dark_ratio_threshold,
        text_ocr_backend=args.text_ocr_backend,
        text_ocr_lang=args.text_ocr_lang,
    )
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
        selected_pages = resolve_selected_pages(pdf_path, args.pages, effective_settings.max_pages)
        output_dir = create_output_dir(args.output_dir, pdf_path)
        markdown_text = run_pix2text(
            pdf_path,
            selected_pages,
            output_dir,
            args.device,
            effective_settings,
            args.text_ocr_backend,
            args.text_ocr_lang,
        )
        markdown_path = save_markdown(markdown_text, output_dir)
        original_pages_pdf = export_selected_pages_pdf(
            pdf_path, selected_pages, output_dir
        )
        latex_path, ocr_pdf = markdown_to_latex_and_pdf(
            markdown_path, output_dir, effective_settings
        )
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
