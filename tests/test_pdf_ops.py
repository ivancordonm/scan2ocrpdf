from __future__ import annotations

import fitz
import pytest

from pipeline.pdf_ops import (
    export_selected_pages_pdf,
    parse_pages_spec,
    resolve_selected_pages,
)


def test_parse_pages_spec_handles_range_and_comma() -> None:
    assert parse_pages_spec("1,2", total_pages=5, max_pages=2) == [0, 1]
    assert parse_pages_spec("2-3", total_pages=5, max_pages=2) == [1, 2]


def test_parse_pages_spec_rejects_too_many_pages() -> None:
    with pytest.raises(ValueError):
        parse_pages_spec("1-3", total_pages=5, max_pages=2)


def test_resolve_selected_pages_and_export(sample_pdf, tmp_path) -> None:
    selected = resolve_selected_pages(sample_pdf, "1,3", max_pages=2)
    assert selected == [0, 2]

    exported = export_selected_pages_pdf(sample_pdf, selected, tmp_path)
    with fitz.open(exported) as doc:
        assert doc.page_count == 2
