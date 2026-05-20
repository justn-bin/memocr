from __future__ import annotations

import json
from dataclasses import asdict
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from memocr.types import ExtractionResult


def to_memory_dict(result: ExtractionResult) -> dict[str, Any]:
    return {
        "schema": "memocr.memory.v1",
        "file": result.file,
        "mode": result.mode,
        "warnings": result.warnings,
        "document": {
            "page_count": len(result.pages),
            "metadata": result.metadata,
        },
        "pages": [
            {
                "page": page.page,
                "text": page.final_text,
                "raw_text": page.raw_text,
                "blocks": [asdict(block) for block in page.blocks],
                "chunks": [asdict(chunk) for chunk in page.chunks],
                "metadata": page.metadata,
            }
            for page in result.pages
        ],
    }


def to_memory_json(result: ExtractionResult, *, indent: int = 2) -> str:
    return json.dumps(to_memory_dict(result), ensure_ascii=False, indent=indent)
