from pathlib import Path

import pymupdf

from memocr.pipeline import extract


def make_pdf(path: Path, text: str = "Hello native PDF") -> None:
    document = pymupdf.open()
    page = document.new_page()
    page.insert_text((72, 72), text)
    document.save(path)
    document.close()


def test_native_pdf_extraction(tmp_path: Path) -> None:
    pdf = tmp_path / "native.pdf"
    make_pdf(pdf)
    result = extract(pdf, mode="fast")
    assert result.pages[0].raw_text == "Hello native PDF"
    assert result.pages[0].blocks


def test_docling_engine_is_lazy_optional(tmp_path: Path) -> None:
    pdf = tmp_path / "native.pdf"
    make_pdf(pdf)
    result = extract(pdf, mode="fast", engines=["docling"])
    assert result.pages[0].raw_text == "Hello native PDF"
    assert result.warnings
