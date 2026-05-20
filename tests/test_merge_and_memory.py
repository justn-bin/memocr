from memocr.intelligence.chunking import build_chunks
from memocr.intelligence.layout import annotate_layout
from memocr.postprocess.merge import merge_pages
from memocr.types import OCRBlock, OCRPage


def test_merge_pages_keeps_conflict_candidates() -> None:
    paddle = OCRPage(page=1, raw_text="hello", blocks=[OCRBlock("hello", confidence=0.8, source_engine="paddle")])
    tess = OCRPage(page=1, raw_text="hello!", blocks=[OCRBlock("hello!", confidence=0.7, source_engine="tesseract")])
    merged = merge_pages([paddle, tess])
    assert "hello" in merged.final_text
    assert merged.conflicts


def test_chunking_splits_memory_text() -> None:
    page = OCRPage(page=1, final_text="A\n\nB")
    chunks = build_chunks(page, max_chars=10)
    assert len(chunks) == 1
    assert chunks[0].metadata["strategy"] == "paragraph"


def test_layout_annotation_marks_blocks() -> None:
    page = OCRPage(page=1, blocks=[OCRBlock("Title", bbox=(0, 10, 100, 30))])
    annotate_layout(page)
    assert page.blocks[0].metadata["layout_role"] == "heading"
