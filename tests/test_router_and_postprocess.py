from memocr.errors import UnsupportedInputError
from memocr.extractors.router import detect_input_type
from memocr.postprocess.korean_correction import correct_korean_friendly
from memocr.postprocess.normalize import normalize_text


def test_detect_input_type() -> None:
    assert detect_input_type("a.pdf") == "pdf"
    assert detect_input_type("a.PNG") == "image"


def test_detect_input_type_rejects_unknown() -> None:
    try:
        detect_input_type("a.txt")
    except UnsupportedInputError:
        pass
    else:
        raise AssertionError("UnsupportedInputError was not raised")


def test_normalize_text() -> None:
    assert normalize_text(" a   b\r\n\n\n c ") == "a b\n\nc"


def test_korean_friendly_correction_counts_changes() -> None:
    corrected, count = correct_korean_friendly("안녕ㅤ하세요")
    assert corrected == "안녕 하세요"
    assert count > 0
