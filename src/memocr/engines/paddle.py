from pathlib import Path
from typing import Any

from memocr.errors import BackendUnavailableError
from memocr.types import OCRBlock, OCRPage


class PaddleOCREngine:
    name = "paddleocr"

    def __init__(self, **options: Any) -> None:
        self.options = options

    def extract_image(self, path: str | Path, *, page_number: int = 1) -> OCRPage:
        try:
            from paddleocr import PaddleOCR
        except ImportError as exc:
            raise BackendUnavailableError(
                "PaddleOCR is not installed. Install memocr with the 'ocr' extra to use it."
            ) from exc

        ocr = PaddleOCR(**self.options)
        raw_result = ocr.ocr(str(path))
        blocks = _parse_paddle_result(raw_result)
        text = "\n".join(block.text for block in blocks).strip()
        return OCRPage(
            page=page_number,
            raw_text=text,
            final_text=text,
            blocks=blocks,
            metadata={"source": self.name, "input": str(path)},
        )


def _parse_paddle_result(raw_result: Any) -> list[OCRBlock]:
    blocks: list[OCRBlock] = []
    pages = raw_result if isinstance(raw_result, list) else [raw_result]
    for page in pages:
        if not page:
            continue
        for item in page:
            parsed = _parse_paddle_item(item)
            if parsed is not None:
                blocks.append(parsed)
    return blocks


def _parse_paddle_item(item: Any) -> OCRBlock | None:
    if not isinstance(item, (list, tuple)) or len(item) < 2:
        return None
    bbox = _flatten_bbox(item[0])
    payload = item[1]
    if isinstance(payload, (list, tuple)) and payload:
        text = str(payload[0])
        confidence = float(payload[1]) if len(payload) > 1 else None
    else:
        text = str(payload)
        confidence = None
    if not text.strip():
        return None
    return OCRBlock(
        text=text.strip(),
        bbox=bbox,
        confidence=confidence,
        source_engine="paddleocr",
    )


def _flatten_bbox(value: Any) -> tuple[float, float, float, float] | None:
    if not isinstance(value, (list, tuple)):
        return None
    points = [point for point in value if isinstance(point, (list, tuple)) and len(point) >= 2]
    if not points:
        return None
    xs = [float(point[0]) for point in points]
    ys = [float(point[1]) for point in points]
    return (min(xs), min(ys), max(xs), max(ys))
