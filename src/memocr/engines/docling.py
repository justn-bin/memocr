from pathlib import Path
from typing import Any

from memocr.errors import BackendUnavailableError


class DoclingEngine:
    name = "docling"

    def convert(self, path: str | Path) -> Any:
        try:
            from docling.document_converter import DocumentConverter
        except ImportError as exc:
            raise BackendUnavailableError(
                "Docling is not installed. Install memocr with the 'docling' extra to use it."
            ) from exc

        return DocumentConverter().convert(str(path))
