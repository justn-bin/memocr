from pathlib import Path

from memocr.pipeline import extract


def test_missing_ocr_dependency_does_not_break_image_path(tmp_path: Path) -> None:
    image = tmp_path / "sample.png"
    image.write_bytes(b"not a real image")
    result = extract(image, mode="balanced")
    assert result.pages[0].page == 1
    assert result.warnings


def test_accurate_mode_with_unavailable_backends_returns_warning(tmp_path: Path) -> None:
    image = tmp_path / "sample.png"
    image.write_bytes(b"not a real image")
    result = extract(image, mode="accurate", engines=["paddle", "tesseract"])
    assert result.mode == "accurate"
    assert result.warnings
