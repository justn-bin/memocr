from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from memocr.types import ExtractionResult


def to_markdown(result: ExtractionResult) -> str:
    parts = [f"# {result.file}"]
    for page in result.pages:
        parts.append(f"\n## Page {page.page}\n")
        if page.final_text:
            parts.append(page.final_text.strip())
        if page.chunks:
            parts.append("\n### Memory Chunks")
            for chunk in page.chunks:
                parts.append(f"- {chunk.text.strip()}")
    return "\n".join(part for part in parts if part).strip() + "\n"
