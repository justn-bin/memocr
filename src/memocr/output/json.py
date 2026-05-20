from __future__ import annotations

import json
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from memocr.types import ExtractionResult


def to_json(result: ExtractionResult, *, indent: int = 2) -> str:
    return json.dumps(result.to_dict(), ensure_ascii=False, indent=indent)
