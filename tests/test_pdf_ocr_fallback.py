from pathlib import Path

import pymupdf

from memocr import pipeline
from memocr.errors import BackendUnavailableError
from memocr.pipeline import extract
from memocr.types import OCRBlock, OCRPage


def make_blank_pdf(path: Path, page_count: int = 1) -> None:
    document = pymupdf.open()
    for _ in range(page_count):
        document.new_page()
    document.save(path)
    document.close()


def test_fast_mode_does_not_render_blank_pdf(monkeypatch, tmp_path: Path) -> None:
    pdf = tmp_path / "blank.pdf"
    make_blank_pdf(pdf)

    def fail_render(_path: Path) -> list[bytes]:
        raise AssertionError("fast mode should not render PDF pages")

    monkeypatch.setattr(pipeline, "render_pdf_pages", fail_render)

    result = extract(pdf, mode="fast", memory_ready=False)

    assert result.pages[0].page == 1
    assert result.pages[0].raw_text == ""
    assert result.pages[0].metadata["source"] == "pdf_native"


def test_balanced_mode_ocr_fallback_uses_rendered_pdf_pages(monkeypatch, tmp_path: Path) -> None:
    pdf = tmp_path / "blank.pdf"
    make_blank_pdf(pdf, page_count=2)
    seen_calls: list[tuple[str, bytes]] = []

    def render_pages(path: Path) -> list[bytes]:
        assert path == pdf
        return [b"first-page", b"second-page"]

    def extract_with_engine(path: Path, engine: str) -> OCRPage:
        seen_calls.append((engine, path.read_bytes()))
        return OCRPage(
            page=0,
            raw_text=f"ocr {len(seen_calls)}",
            final_text=f"ocr {len(seen_calls)}",
            blocks=[OCRBlock(text=f"ocr {len(seen_calls)}", source_engine=engine)],
        )

    monkeypatch.setattr(pipeline, "render_pdf_pages", render_pages)
    monkeypatch.setattr(pipeline, "_extract_with_engine", extract_with_engine)

    result = extract(pdf, mode="balanced", engines=["paddle"], memory_ready=False)

    assert [(page.page, page.raw_text, page.final_text) for page in result.pages] == [
        (1, "ocr 1", "ocr 1"),
        (2, "ocr 2", "ocr 2"),
    ]
    assert seen_calls == [("paddle", b"first-page"), ("paddle", b"second-page")]
    assert result.warnings == []


def test_pdf_ocr_fallback_returns_warning_when_backends_unavailable(monkeypatch, tmp_path: Path) -> None:
    pdf = tmp_path / "blank.pdf"
    make_blank_pdf(pdf)

    monkeypatch.setattr(pipeline, "render_pdf_pages", lambda _path: [b"page"])

    def unavailable(_path: Path, engine: str) -> OCRPage:
        raise BackendUnavailableError(f"{engine} unavailable")

    monkeypatch.setattr(pipeline, "_extract_with_engine", unavailable)

    result = extract(pdf, mode="balanced", engines=["paddle"], memory_ready=False)

    assert result.pages[0].page == 1
    assert result.pages[0].metadata["source"] == "ocr_unavailable"
    assert result.warnings == ["paddle unavailable"]


def test_accurate_pdf_ocr_fallback_tries_engines_in_order_without_merge(
    monkeypatch,
    tmp_path: Path,
) -> None:
    pdf = tmp_path / "blank.pdf"
    make_blank_pdf(pdf)
    seen_engines: list[str] = []

    monkeypatch.setattr(pipeline, "render_pdf_pages", lambda _path: [b"page"])
    monkeypatch.setattr(
        pipeline,
        "merge_pages",
        lambda pages: (_ for _ in ()).throw(AssertionError("PDF fallback should not merge engines")),
    )

    def extract_with_engine(_path: Path, engine: str) -> OCRPage:
        seen_engines.append(engine)
        if engine == "paddle":
            raise BackendUnavailableError("paddle unavailable")
        return OCRPage(page=0, raw_text="tesseract text", final_text="tesseract text")

    monkeypatch.setattr(pipeline, "_extract_with_engine", extract_with_engine)

    result = extract(
        pdf,
        mode="accurate",
        engines=["paddle", "tesseract"],
        memory_ready=False,
    )

    assert seen_engines == ["paddle", "tesseract"]
    assert result.pages[0].page == 1
    assert result.pages[0].raw_text == "tesseract text"
    assert result.warnings == ["paddle unavailable"]
