from memocr.types import MemoryChunk, OCRPage


def build_chunks(page: OCRPage, *, max_chars: int = 800) -> list[MemoryChunk]:
    text = page.final_text.strip()
    if not text:
        return []

    paragraphs = [part.strip() for part in text.split("\n\n") if part.strip()]
    chunks: list[MemoryChunk] = []
    current = ""
    source_blocks: list[int] = []

    for index, paragraph in enumerate(paragraphs):
        next_text = paragraph if not current else f"{current}\n\n{paragraph}"
        if len(next_text) > max_chars and current:
            chunks.append(_make_chunk(page.page, len(chunks), current, source_blocks))
            current = paragraph
            source_blocks = [index]
        else:
            current = next_text
            source_blocks.append(index)

    if current:
        chunks.append(_make_chunk(page.page, len(chunks), current, source_blocks))
    return chunks


def _make_chunk(page: int, index: int, text: str, source_blocks: list[int]) -> MemoryChunk:
    return MemoryChunk(
        text=text,
        page=page,
        chunk_index=index,
        source_blocks=source_blocks,
        metadata={"strategy": "paragraph", "char_count": len(text)},
    )
