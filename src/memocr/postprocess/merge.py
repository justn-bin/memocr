from memocr.types import OCRBlock, OCRConflict, OCRPage
from memocr.utils.confidence import block_confidence


def merge_pages(pages: list[OCRPage]) -> OCRPage:
    if not pages:
        return OCRPage(page=1)
    base = pages[0]
    all_blocks = [block for page in pages for block in page.blocks]
    selected_blocks = _select_blocks(all_blocks)
    final_text = "\n".join(block.text for block in selected_blocks).strip()
    conflicts = _build_conflicts(all_blocks, selected_blocks)
    return OCRPage(
        page=base.page,
        raw_text="\n".join(page.raw_text for page in pages if page.raw_text).strip(),
        corrected_text=base.corrected_text,
        verified_text=base.verified_text,
        final_text=final_text or base.final_text,
        blocks=selected_blocks,
        conflicts=conflicts,
        metadata={"source": "multi_engine_merge", "engines": [page.metadata.get("source") for page in pages]},
    )


def _select_blocks(blocks: list[OCRBlock]) -> list[OCRBlock]:
    by_text: dict[str, OCRBlock] = {}
    for block in blocks:
        key = block.text.strip()
        current = by_text.get(key)
        if current is None or block_confidence(block) > block_confidence(current):
            by_text[key] = block
    return sorted(by_text.values(), key=lambda block: block_confidence(block), reverse=True)


def _build_conflicts(blocks: list[OCRBlock], selected: list[OCRBlock]) -> list[OCRConflict]:
    distinct_texts = {block.text.strip() for block in blocks if block.text.strip()}
    if len(blocks) <= 1 or len(distinct_texts) <= 1:
        return []
    return [
        OCRConflict(
            candidates=blocks,
            selected_text="\n".join(block.text for block in selected),
            reason="Multiple OCR engines produced different text candidates.",
        )
    ]
