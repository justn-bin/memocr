# ROADMAP: memocr 4-Phase Plan

## Goal

memocr is a memory-ready document extraction pipeline. It converts PDFs and images into structured text suitable for RAG and memory systems while preserving raw extraction data, source engines, confidence, and correction history.

Core principles:

- Never overwrite raw extraction text.
- Preserve `confidence`, `source_engine`, and correction history.
- Keep extraction, correction, verification, merge, and output traceable.
- Keep AI correction and heavyweight OCR/document backends optional.

## Current Status

Phase 1 has a runnable MVP baseline: project skeleton, PyMuPDF native PDF extraction, `fast` mode, CLI/API entry points, JSON/Markdown/Text output, and tests for the public Phase 1 contract.

Phase 2 has started with optional PaddleOCR image OCR and scanned PDF OCR fallback for `balanced` and `accurate` modes. The native PDF path remains independent of OCR dependencies.

Some later-phase scaffolding exists in the repository, including optional Tesseract, Docling, AI verification, memory export, chunking, and layout modules. Those pieces are not Phase 1 completion requirements and should remain optional/deferred until their phase is implemented.

## Phase 1: Project Foundation + Minimal Extraction Core

Status: MVP baseline complete when tests and CLI/API smoke checks pass.

### Purpose

Create the smallest reliable extraction unit. A native text PDF should produce structured results and convert to JSON, Markdown, and plain text.

### Included

- Python 3.12+ project skeleton
- `pyproject.toml`, `src/memocr/`, and `tests/`
- Core data models such as `OCRBlock`, `OCRPage`, and `ExtractionResult`
- PyMuPDF native PDF text extraction
- File type routing
- `fast` mode
- JSON, Markdown, and Text output
- CLI `memocr extract <input>`
- Python API `from memocr import extract`
- Minimal tests for the public contract

### Excluded

- PaddleOCR runtime OCR
- OCR fallback for scanned PDFs
- Tesseract fallback
- Multi-engine merge as a required path
- AI verification
- Docling layout mapping
- Batch or recursive directory processing

### Done Criteria

- A native text PDF returns page-level extraction results.
- Results include `raw_text`, `final_text`, page metadata, block metadata, confidence, and source engine.
- JSON, Markdown, and Text outputs work.
- `fast` mode works without optional OCR dependencies.
- CLI and Python API smoke checks pass.
- Tests cover the Phase 1 contract.

## Phase 2: OCR Quality + Korean-Friendly Processing

### Purpose

Add OCR for images and scanned PDFs, then improve readability for Korean documents without losing raw OCR data.

### Included

- PaddleOCR adapter as an optional/lazy dependency
- Image input processing
- PDF page render to OCR fallback
- Minimal image preprocessing with Pillow/OpenCV
- `balanced` mode
- `raw_text`, `corrected_text`, and `final_text` separation
- Korean-friendly normalization and correction
- OCR confidence and source engine preservation

### Done Criteria

- Image files and scanned PDFs can produce text through OCR.
- Raw OCR and corrected text are both preserved.
- PaddleOCR absence does not break the native PDF path.
- Heavy OCR tests are separated from pure logic tests.

## Phase 3: Accurate Mode + Multi-Engine Verification

### Purpose

Support accuracy-first extraction by comparing multiple OCR engines and preserving conflicts.

### Included

- Tesseract fallback as an optional dependency
- `accurate` mode
- PaddleOCR/Tesseract comparison
- Page/block-level diff strategy
- Confidence-based selection rules
- Conflict candidate preservation
- Optional AI verification

### Done Criteria

- The same document can be processed by multiple engines.
- Conflicts retain candidates and final selection reasons.
- AI verification remains optional.
- Traceability is preserved across all paths.

## Phase 4: Document Intelligence + Memory Pipeline Integration

### Purpose

Turn extracted text into richer document structure for RAG and memory ingestion.

### Included

- Docling integration as an optional backend
- Layout-aware parsing
- Headings, paragraphs, tables, and block structure
- Chunking-friendly output
- Stable memory-ready JSON schema
- Consistent Markdown/Text/JSON exports

### Done Criteria

- Document structure is preserved beyond plain OCR text.
- Paragraph, table, layout, and chunk metadata are usable downstream.
- Docling is optional, not required for the default path.
- memocr can be described as a memory-ready extraction pipeline.

## Dependency Strategy

- PyMuPDF is the Phase 1 core dependency.
- PaddleOCR starts in Phase 2 as an optional/lazy dependency.
- Tesseract starts in Phase 3 as an optional fallback.
- Docling starts in Phase 4 as an optional document-intelligence backend.
- Korean NLP libraries should be added only after concrete quality needs are confirmed.

## Next Recommended Work

After the initial Phase 2 OCR fallback work, the highest-value next task is Korean-friendly normalization and correction while preserving raw OCR text and confidence metadata.
