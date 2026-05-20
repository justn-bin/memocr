from pathlib import Path

from memocr.engines.paddle import PaddleOCREngine
from memocr.errors import BackendUnavailableError
from memocr.postprocess.korean_correction import correct_korean_friendly
from memocr.types import OCRPage


def extract_image(path: str | Path, *, engine: str = "paddle", apply_correction: bool = True) -> OCRPage:
    if engine != "paddle":
        raise BackendUnavailableError(f"Image engine '{engine}' is not available for image extraction")

    page = PaddleOCREngine().extract_image(path, page_number=1)
    if apply_correction:
        corrected, correction_count = correct_korean_friendly(page.raw_text)
        page.corrected_text = corrected
        page.final_text = corrected
        for block in page.blocks:
            block.correction_count += correction_count
    return page
