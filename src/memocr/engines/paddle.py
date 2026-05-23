from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any, TypeGuard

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

        try:
            ocr = PaddleOCR(**self.options)
            raw_result = ocr.predict(str(path))
        except RuntimeError as exc:
            raise BackendUnavailableError(str(exc)) from exc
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
    _collect_blocks(raw_result, blocks)
    return blocks


def _collect_blocks(value: object, blocks: list[OCRBlock]) -> None:
    dict_blocks = _parse_paddle_dict(value)
    if dict_blocks:
        blocks.extend(dict_blocks)
        return

    item = _parse_paddle_item(value)
    if item is not None:
        blocks.append(item)
        return

    if isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray)):
        for child in value:
            _collect_blocks(child, blocks)


def _parse_paddle_item(item: object) -> OCRBlock | None:
    if not _is_sequence(item) or len(item) < 2:
        return None

    bbox_value = item[0]
    if not _looks_like_bbox(bbox_value):
        return None

    payload = item[1]
    if _is_sequence(payload) and payload:
        text = str(payload[0])
        confidence = _to_float_or_none(payload[1]) if len(payload) > 1 else None
    else:
        text = str(payload)
        confidence = None

    return _make_block(text=text, confidence=confidence, bbox_value=bbox_value)


def _parse_paddle_dict(value: object) -> list[OCRBlock]:
    if not isinstance(value, Mapping):
        return []

    texts = value.get("rec_texts")
    if _is_sequence(texts):
        scores = value.get("rec_scores")
        boxes = value.get("rec_polys") or value.get("dt_polys") or value.get("rec_boxes")
        return [
            block
            for block in (
                _make_block(
                    text=str(text),
                    confidence=_indexed_float(scores, index),
                    bbox_value=_indexed_value(boxes, index),
                )
                for index, text in enumerate(texts)
            )
            if block is not None
        ]

    text = value.get("text") or value.get("rec_text")
    if text is None:
        return []

    block = _make_block(
        text=str(text),
        confidence=_to_float_or_none(value.get("confidence") or value.get("score")),
        bbox_value=value.get("points") or value.get("bbox") or value.get("poly"),
    )
    return [block] if block is not None else []


def _make_block(*, text: str, confidence: float | None, bbox_value: object) -> OCRBlock | None:
    clean_text = text.strip()
    if not clean_text:
        return None
    return OCRBlock(
        text=clean_text,
        bbox=_flatten_bbox(bbox_value),
        confidence=confidence,
        source_engine="paddleocr",
    )


def _flatten_bbox(value: object) -> tuple[float, float, float, float] | None:
    normalized = _normalize_array_like(value)
    if not _is_sequence(normalized):
        return None
    if _is_flat_box(normalized):
        return (
            _to_float(normalized[0]),
            _to_float(normalized[1]),
            _to_float(normalized[2]),
            _to_float(normalized[3]),
        )
    points = [point for point in normalized if _is_point(point)]
    if not points:
        return None
    xs = [_to_float(point[0]) for point in points]
    ys = [_to_float(point[1]) for point in points]
    return (min(xs), min(ys), max(xs), max(ys))


def _indexed_value(value: object, index: int) -> object | None:
    normalized = _normalize_array_like(value)
    if _is_sequence(normalized) and len(normalized) > index:
        return normalized[index]
    return None


def _indexed_float(value: object, index: int) -> float | None:
    return _to_float_or_none(_indexed_value(value, index))


def _to_float_or_none(value: object) -> float | None:
    if value is None:
        return None
    try:
        return _to_float(value)
    except (TypeError, ValueError):
        return None


def _to_float(value: object) -> float:
    return float(str(value))


def _looks_like_bbox(value: object) -> bool:
    normalized = _normalize_array_like(value)
    return _is_sequence(normalized) and (
        _is_flat_box(normalized) or any(_is_point(point) for point in normalized)
    )


def _is_flat_box(value: Sequence[object]) -> bool:
    return len(value) == 4 and all(_to_float_or_none(item) is not None for item in value)


def _is_point(value: object) -> TypeGuard[Sequence[object]]:
    return (
        _is_sequence(value)
        and len(value) >= 2
        and _to_float_or_none(value[0]) is not None
        and _to_float_or_none(value[1]) is not None
    )


def _is_sequence(value: object) -> TypeGuard[Sequence[object]]:
    return isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray))


def _normalize_array_like(value: object) -> object:
    tolist = getattr(value, "tolist", None)
    if callable(tolist):
        return tolist()
    return value
