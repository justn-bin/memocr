from typing import Literal

ExtractionMode = Literal["fast", "balanced", "accurate"]
OutputFormat = Literal["json", "markdown", "text", "memory-json"]

SUPPORTED_INPUT_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg", ".webp"}
SUPPORTED_OUTPUT_FORMATS = {"json", "markdown", "text", "memory-json"}
SUPPORTED_MODES = {"fast", "balanced", "accurate"}
