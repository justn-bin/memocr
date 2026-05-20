from pathlib import Path

from memocr.errors import BackendUnavailableError
from memocr.types import OCRBlock, OCRPage


class TesseractEngine:
    name = "tesseract"

    def __init__(self, *, lang: str = "kor+eng") -> None:
        self.lang = lang

    def extract_image(self, path: str | Path, *, page_number: int = 1) -> OCRPage:
        try:
            import pytesseract
            from PIL import Image
        except ImportError as exc:
            raise BackendUnavailableError(
                "pytesseract and Pillow are required for the Tesseract backend."
            ) from exc

        try:
            with Image.open(path) as image:
                text = pytesseract.image_to_string(image, lang=self.lang).strip()
        except pytesseract.TesseractNotFoundError as exc:
            raise BackendUnavailableError("The system tesseract binary is not available.") from exc

        block = OCRBlock(text=text, confidence=None, source_engine=self.name) if text else None
        return OCRPage(
            page=page_number,
            raw_text=text,
            final_text=text,
            blocks=[block] if block else [],
            metadata={"source": self.name, "lang": self.lang},
        )
