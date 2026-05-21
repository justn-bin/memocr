from collections.abc import Sequence
from pathlib import Path
from tempfile import TemporaryDirectory

from memocr.config import ExtractionMode
from memocr.engines.ai_verify import AIVerifier, apply_ai_verification
from memocr.engines.docling import DoclingEngine
from memocr.errors import BackendUnavailableError
from memocr.extractors.image import extract_image
from memocr.extractors.pdf_native import extract_pdf_native, render_pdf_pages
from memocr.extractors.router import detect_input_type
from memocr.intelligence.chunking import build_chunks
from memocr.intelligence.layout import annotate_layout
from memocr.postprocess.korean_correction import correct_korean_friendly
from memocr.postprocess.merge import merge_pages
from memocr.types import ExtractionResult, OCRPage


def extract(
    path: str | Path,
    *,
    mode: ExtractionMode = "balanced",
    engines: Sequence[str] | None = None,
    ai_verifier: AIVerifier | None = None,
    memory_ready: bool = True,
) -> ExtractionResult:
    input_path = Path(path)
    input_type = detect_input_type(input_path)
    selected_engines = list(engines or _default_engines(mode))
    warnings: list[str] = []

    if input_type == "pdf":
        pages = _extract_pdf(input_path, mode=mode, engines=selected_engines, warnings=warnings)
    else:
        pages = _extract_image_file(input_path, mode=mode, engines=selected_engines, warnings=warnings)

    if mode in {"balanced", "accurate"}:
        pages = [_apply_korean_correction(page) for page in pages]
    if ai_verifier is not None and mode == "accurate":
        pages = [apply_ai_verification(page, ai_verifier) for page in pages]
    if memory_ready:
        pages = [_prepare_memory_page(page) for page in pages]

    return ExtractionResult(
        file=str(input_path),
        mode=mode,
        pages=pages,
        metadata={"input_type": input_type, "engines": selected_engines},
        warnings=warnings,
    )


def _extract_pdf(path: Path, *, mode: str, engines: list[str], warnings: list[str]) -> list[OCRPage]:
    if "docling" in engines:
        try:
            DoclingEngine().convert(path)
            warnings.append("Docling conversion completed; structured mapping is reserved for Phase 4 refinement.")
        except BackendUnavailableError as exc:
            warnings.append(str(exc))

    pages = extract_pdf_native(path)
    has_text = any(page.raw_text.strip() for page in pages)
    if mode == "fast" or has_text:
        return pages

    return _extract_rendered_pdf_pages(path, engines=engines, warnings=warnings)


def _extract_rendered_pdf_pages(path: Path, *, engines: list[str], warnings: list[str]) -> list[OCRPage]:
    ocr_engines = [engine for engine in engines if engine != "docling"]
    rendered_pages = render_pdf_pages(path)
    ocr_pages: list[OCRPage] = []

    with TemporaryDirectory(prefix="memocr-pdf-ocr-") as temp_dir:
        temp_path = Path(temp_dir)
        for index, image_bytes in enumerate(rendered_pages, start=1):
            image_path = temp_path / f"page-{index}.png"
            image_path.write_bytes(image_bytes)
            ocr_pages.append(
                _extract_rendered_pdf_page(
                    image_path,
                    page_number=index,
                    byte_count=len(image_bytes),
                    engines=ocr_engines,
                    warnings=warnings,
                )
            )
    return ocr_pages


def _extract_rendered_pdf_page(
    image_path: Path,
    *,
    page_number: int,
    byte_count: int,
    engines: list[str],
    warnings: list[str],
) -> OCRPage:
    if not engines:
        warnings.append(f"Page {page_number} requires OCR fallback, but no OCR engine was selected.")
        return OCRPage(page=page_number, metadata={"source": "ocr_unavailable", "bytes": byte_count})

    for engine in engines:
        try:
            page = _extract_with_engine(image_path, engine)
            page.page = page_number
            return page
        except BackendUnavailableError as exc:
            warnings.append(str(exc))

    return OCRPage(page=page_number, metadata={"source": "ocr_unavailable", "bytes": byte_count})


def _extract_image_file(path: Path, *, mode: str, engines: list[str], warnings: list[str]) -> list[OCRPage]:
    if mode == "accurate" and len(engines) > 1:
        pages = []
        for engine in engines:
            try:
                pages.append(_extract_with_engine(path, engine))
            except BackendUnavailableError as exc:
                warnings.append(str(exc))
        return [merge_pages(pages)] if pages else [OCRPage(page=1)]

    engine = engines[0] if engines else "paddle"
    try:
        return [_extract_with_engine(path, engine)]
    except BackendUnavailableError as exc:
        warnings.append(str(exc))
        return [OCRPage(page=1, metadata={"source": "ocr_unavailable"})]


def _extract_with_engine(path: Path, engine: str) -> OCRPage:
    if engine == "paddle":
        return extract_image(path, engine="paddle", apply_correction=False)
    if engine == "tesseract":
        from memocr.engines.tesseract import TesseractEngine

        return TesseractEngine().extract_image(path)
    raise BackendUnavailableError(f"OCR engine '{engine}' is not supported")


def _apply_korean_correction(page: OCRPage) -> OCRPage:
    corrected, correction_count = correct_korean_friendly(page.raw_text)
    page.corrected_text = corrected
    if not page.verified_text:
        page.final_text = corrected
    for block in page.blocks:
        block.correction_count += correction_count
    return page


def _prepare_memory_page(page: OCRPage) -> OCRPage:
    annotate_layout(page)
    page.chunks = build_chunks(page)
    return page


def _default_engines(mode: str) -> tuple[str, ...]:
    if mode == "fast":
        return ()
    if mode == "accurate":
        return ("paddle", "tesseract")
    return ("paddle",)
