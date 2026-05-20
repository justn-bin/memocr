from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
from typing import Protocol, cast

from memocr.types import OCRBlock, OCRPage


class _RectLike(Protocol):
    width: float
    height: float


class _PixmapLike(Protocol):
    def tobytes(self, output: str) -> bytes: ...


class _PageLike(Protocol):
    rect: _RectLike

    def get_text(self, option: str, *, sort: bool = False) -> object: ...

    def get_pixmap(self, *, dpi: int, alpha: bool = False) -> _PixmapLike: ...


def extract_pdf_native(path: str | Path) -> list[OCRPage]:
    import pymupdf

    pages: list[OCRPage] = []
    with pymupdf.open(path) as document:
        for page_index in range(document.page_count):
            page = cast(_PageLike, cast(object, document.load_page(page_index)))
            text = str(page.get_text("text", sort=True)).strip()
            blocks = _extract_blocks(page)
            pages.append(
                OCRPage(
                    page=page_index + 1,
                    raw_text=text,
                    final_text=text,
                    blocks=blocks,
                    metadata={
                        "source": "pdf_native",
                        "width": page.rect.width,
                        "height": page.rect.height,
                    },
                )
            )
    return pages


def render_pdf_pages(path: str | Path, *, dpi: int = 200) -> list[bytes]:
    import pymupdf

    images: list[bytes] = []
    with pymupdf.open(path) as document:
        for page_index in range(document.page_count):
            page = cast(_PageLike, cast(object, document.load_page(page_index)))
            pixmap = page.get_pixmap(dpi=dpi, alpha=False)
            images.append(pixmap.tobytes("png"))
    return images


def _extract_blocks(page: _PageLike) -> list[OCRBlock]:
    raw_blocks = cast(Sequence[Sequence[object]], page.get_text("blocks", sort=True))
    blocks: list[OCRBlock] = []
    for raw in raw_blocks:
        if len(raw) < 5:
            continue
        text = str(raw[4]).strip()
        if not text:
            continue
        blocks.append(
            OCRBlock(
                text=text,
                bbox=(
                    _to_float(raw[0]),
                    _to_float(raw[1]),
                    _to_float(raw[2]),
                    _to_float(raw[3]),
                ),
                confidence=1.0,
                source_engine="pymupdf",
                block_type="text",
            )
        )
    return blocks


def _to_float(value: object) -> float:
    return float(str(value))
