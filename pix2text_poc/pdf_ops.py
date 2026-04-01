from __future__ import annotations

from datetime import datetime
from pathlib import Path

import fitz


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


def parse_pages_spec(spec: str, total_pages: int, max_pages: int) -> list[int]:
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
    if len(unique_pages) > max_pages:
        raise ValueError(f"Solo se permiten {max_pages} páginas como máximo.")
    if min(unique_pages) < 1 or max(unique_pages) > total_pages:
        raise ValueError(f"Las páginas deben estar entre 1 y {total_pages}.")
    return [page - 1 for page in unique_pages]


def resolve_selected_pages(
    pdf_path: Path, pages_spec: str | None, max_pages: int
) -> list[int]:
    with fitz.open(pdf_path) as document:
        total_pages = document.page_count

    if total_pages == 0:
        raise ValueError("El PDF no contiene páginas.")

    if pages_spec:
        return parse_pages_spec(pages_spec, total_pages, max_pages)

    if total_pages > max_pages:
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


def export_selected_pages_pdf(
    pdf_path: Path, selected_pages: list[int], output_dir: Path
) -> Path:
    output_pdf = output_dir / "selected_pages.pdf"
    with fitz.open(pdf_path) as source, fitz.open() as target:
        for page_number in selected_pages:
            target.insert_pdf(source, from_page=page_number, to_page=page_number)
        target.save(output_pdf)
    return output_pdf
