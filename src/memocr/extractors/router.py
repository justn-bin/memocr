from pathlib import Path

from memocr.config import SUPPORTED_INPUT_EXTENSIONS
from memocr.errors import UnsupportedInputError


def detect_input_type(path: str | Path) -> str:
    suffix = Path(path).suffix.lower()
    if suffix not in SUPPORTED_INPUT_EXTENSIONS:
        supported = ", ".join(sorted(SUPPORTED_INPUT_EXTENSIONS))
        raise UnsupportedInputError(f"Unsupported input extension '{suffix}'. Supported: {supported}")
    if suffix == ".pdf":
        return "pdf"
    return "image"
