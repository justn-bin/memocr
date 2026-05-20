# memocr

memocr is a memory-ready document extraction pipeline. Phase 1 focuses on a small, stable MVP: native text extraction from PDFs, structured result models, CLI/API access, and JSON/Markdown/Text output.

## Phase 1 Scope

Supported in the Phase 1 MVP:

- Native text PDFs through PyMuPDF
- `fast` mode
- CLI command: `memocr extract <input>`
- Python API: `from memocr import extract`
- JSON, Markdown, and plain text output
- Tests for the public Phase 1 contract

Deferred to later phases:

- OCR fallback for scanned PDFs
- PaddleOCR image OCR
- Tesseract fallback
- AI verification
- Docling layout mapping
- Batch or recursive directory processing

## Quick Start

```bash
uv run memocr extract ./document.pdf --mode fast --format json
uv run memocr extract ./document.pdf --mode fast --format markdown
uv run memocr extract ./document.pdf --mode fast --format text
```

```python
from memocr import extract

result = extract("document.pdf", mode="fast")
print(result.text)
```

## Output Contract

Phase 1 results preserve the original native PDF text and expose a structured document shape:

- `raw_text`: text extracted from the source document
- `final_text`: current final text for the page
- `pages`: page-level extraction results
- `blocks`: native PDF text blocks with bounding boxes, confidence, and source engine
- `metadata`: source and document metadata
- `warnings`: non-fatal extraction warnings

## Development

Run the test suite with:

```bash
uv run --with pytest python -m pytest
```

The direct `python -m pytest` form is used so the test runner works even when a standalone `pytest` console script is not present in the uv environment.

## Dependency Strategy

PyMuPDF is the only required extraction backend for Phase 1. OCR and document-intelligence backends are optional/lazy so the native PDF path works without heavy OCR dependencies.

- Phase 1: PyMuPDF native PDF extraction
- Phase 2: optional PaddleOCR/image OCR and Korean-friendly normalization
- Phase 3: optional Tesseract and AI verification hooks
- Phase 4: optional Docling and memory-ready exports
