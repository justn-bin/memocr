from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from memocr.types import ExtractionResult


def to_text(result: ExtractionResult) -> str:
    return "\n\n".join(page.final_text.strip() for page in result.pages if page.final_text.strip())
