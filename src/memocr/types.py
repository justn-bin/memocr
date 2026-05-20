from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


BBox = tuple[float, float, float, float]


@dataclass(slots=True)
class OCRBlock:
    text: str
    bbox: BBox | None = None
    confidence: float | None = None
    source_engine: str = "unknown"
    correction_count: int = 0
    block_type: str = "text"
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class OCRConflict:
    candidates: list[OCRBlock]
    selected_text: str
    reason: str


@dataclass(slots=True)
class MemoryChunk:
    text: str
    page: int
    chunk_index: int
    source_blocks: list[int] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class OCRPage:
    page: int
    raw_text: str = ""
    corrected_text: str = ""
    verified_text: str = ""
    final_text: str = ""
    blocks: list[OCRBlock] = field(default_factory=list)
    conflicts: list[OCRConflict] = field(default_factory=list)
    chunks: list[MemoryChunk] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.final_text:
            self.final_text = self.verified_text or self.corrected_text or self.raw_text


@dataclass(slots=True)
class ExtractionResult:
    file: str
    mode: str
    pages: list[OCRPage]
    metadata: dict[str, Any] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)

    @property
    def markdown(self) -> str:
        from memocr.output.markdown import to_markdown

        return to_markdown(self)

    @property
    def text(self) -> str:
        from memocr.output.text import to_text

        return to_text(self)

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["file"] = str(Path(self.file))
        return data
