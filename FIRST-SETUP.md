# memocr First Setup

This document records the current Phase 1 MVP setup for memocr.

## Goal

memocr converts documents into structured text that can later feed RAG and memory systems. Phase 1 intentionally keeps the runnable surface small: native text PDFs in, structured JSON/Markdown/Text out.

## Requirements

- Python 3.12+
- uv
- PyMuPDF, installed through the project dependencies

Optional OCR/document intelligence dependencies are not required for Phase 1.

## Install And Run

From the repository root:

```bash
uv run memocr extract ./document.pdf --mode fast --format json
uv run memocr extract ./document.pdf --mode fast --format markdown
uv run memocr extract ./document.pdf --mode fast --format text
```

Python API:

```python
from memocr import extract

result = extract("document.pdf", mode="fast")
print(result.text)
```

## Test

```bash
uv run --with pytest python -m pytest
```

Use `python -m pytest` because some uv environments may not expose a standalone `pytest` executable.

## Phase 1 MVP Contract

Phase 1 supports:

- Native text PDF extraction with PyMuPDF
- `fast` mode
- `memocr extract <input>` CLI usage
- `from memocr import extract` Python API usage
- JSON, Markdown, and plain text output
- Preservation of `raw_text`, `final_text`, page data, block data, confidence, and source engine

Phase 1 does not require:

- OCR fallback for scanned PDFs
- PaddleOCR runtime integration
- Tesseract fallback
- AI verification
- Docling layout mapping
- Batch extraction
- Recursive directory extraction
- GUI or web UI

## Repository Structure

```txt
memocr/
├─ pyproject.toml
├─ README.md
├─ ROADMAP-4-PHASE.md
├─ FIRST-SETUP.md
├─ src/
│  └─ memocr/
│     ├─ __init__.py
│     ├─ __main__.py
│     ├─ cli.py
│     ├─ config.py
│     ├─ pipeline.py
│     ├─ types.py
│     ├─ extractors/
│     ├─ output/
│     ├─ postprocess/
│     ├─ engines/
│     ├─ intelligence/
│     └─ utils/
└─ tests/
```

## Next Phase

Phase 2 should focus on scanned PDFs and image OCR. The key missing product capability is turning rendered PDF pages or image files into OCR-backed `OCRPage` results while keeping optional dependencies lazy.
