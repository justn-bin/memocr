from memocr.types import OCRBlock


def block_confidence(block: OCRBlock) -> float:
    if block.confidence is None:
        return 0.0
    return max(0.0, min(1.0, block.confidence))


def page_confidence(blocks: list[OCRBlock]) -> float | None:
    if not blocks:
        return None
    return sum(block_confidence(block) for block in blocks) / len(blocks)
