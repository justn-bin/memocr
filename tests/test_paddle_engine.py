import sys
from pathlib import Path
from types import ModuleType

from memocr.engines.paddle import PaddleOCREngine, _parse_paddle_result
from memocr.errors import BackendUnavailableError


def test_parse_legacy_paddle_result_shapes() -> None:
    raw_result = [
        [
            [[0, 0], [20, 0], [20, 10], [0, 10]],
            ("tuple text", 0.91),
        ],
        [
            [[0, 20], [30, 20], [30, 30], [0, 30]],
            ["list text", 0.82],
        ],
    ]

    blocks = _parse_paddle_result(raw_result)

    assert [block.text for block in blocks] == ["tuple text", "list text"]
    assert [block.confidence for block in blocks] == [0.91, 0.82]
    assert blocks[0].bbox == (0.0, 0.0, 20.0, 10.0)
    assert blocks[1].source_engine == "paddleocr"


def test_parse_nested_page_paddle_result_shape() -> None:
    raw_result = [
        [
            [
                [[0, 0], [10, 0], [10, 10], [0, 10]],
                ("page one", 0.9),
            ]
        ],
        [
            [
                [[0, 0], [10, 0], [10, 10], [0, 10]],
                ("page two", 0.8),
            ]
        ],
    ]

    blocks = _parse_paddle_result(raw_result)

    assert [block.text for block in blocks] == ["page one", "page two"]


def test_parse_current_paddle_result_dict_shape() -> None:
    class ArrayLike:
        def __init__(self, value: list[object]) -> None:
            self.value = value

        def tolist(self) -> list[object]:
            return self.value

    raw_result = [
        {
            "rec_texts": ["first", "second"],
            "rec_scores": [0.96, 0.88],
            "rec_polys": [
                ArrayLike([[0, 0], [20, 0], [20, 10], [0, 10]]),
                ArrayLike([[0, 20], [30, 20], [30, 30], [0, 30]]),
            ],
        }
    ]

    blocks = _parse_paddle_result(raw_result)

    assert [block.text for block in blocks] == ["first", "second"]
    assert [block.confidence for block in blocks] == [0.96, 0.88]
    assert blocks[1].bbox == (0.0, 20.0, 30.0, 30.0)


def test_parse_current_paddle_result_rec_boxes_shape() -> None:
    raw_result = [
        {
            "rec_texts": ["flat box"],
            "rec_scores": [0.93],
            "rec_boxes": [[73, 173, 337, 267]],
        }
    ]

    blocks = _parse_paddle_result(raw_result)

    assert blocks[0].text == "flat box"
    assert blocks[0].bbox == (73.0, 173.0, 337.0, 267.0)


def test_parse_simple_paddle_result_dict_items() -> None:
    raw_result = [
        {"text": "plain dict", "confidence": 0.7, "points": [[1, 2], [3, 2], [3, 4], [1, 4]]},
        {"text": "score dict", "score": 0.6, "bbox": [[0, 0], [5, 0], [5, 5], [0, 5]]},
        {"text": ""},
        {"unexpected": "shape"},
    ]

    blocks = _parse_paddle_result(raw_result)

    assert [block.text for block in blocks] == ["plain dict", "score dict"]
    assert [block.confidence for block in blocks] == [0.7, 0.6]


def test_paddle_engine_converts_missing_paddlepaddle_runtime(monkeypatch, tmp_path: Path) -> None:
    image = tmp_path / "sample.png"
    image.write_bytes(b"not real image data")

    class FakePaddleOCR:
        def __init__(self, **options: object) -> None:
            raise RuntimeError("dependency 'paddlepaddle' is not installed")

    fake_module = ModuleType("paddleocr")
    setattr(fake_module, "PaddleOCR", FakePaddleOCR)
    monkeypatch.setitem(sys.modules, "paddleocr", fake_module)

    try:
        PaddleOCREngine().extract_image(image)
    except BackendUnavailableError as exc:
        assert "paddlepaddle" in str(exc)
    else:
        raise AssertionError("BackendUnavailableError was not raised")


def test_paddle_engine_uses_lazy_imported_paddleocr(monkeypatch, tmp_path: Path) -> None:
    image = tmp_path / "sample.png"
    image.write_bytes(b"not real image data")

    class FakePaddleOCR:
        def __init__(self, **options: object) -> None:
            assert options == {"lang": "korean"}

        def predict(self, path: str) -> list[object]:
            assert path == str(image)
            return [
                [
                    [[0, 0], [10, 0], [10, 10], [0, 10]],
                    ("engine text", 0.99),
                ]
            ]

    fake_module = ModuleType("paddleocr")
    setattr(fake_module, "PaddleOCR", FakePaddleOCR)
    monkeypatch.setitem(sys.modules, "paddleocr", fake_module)

    page = PaddleOCREngine(lang="korean").extract_image(image, page_number=7)

    assert page.page == 7
    assert page.raw_text == "engine text"
    assert page.final_text == "engine text"
    assert page.metadata["source"] == "paddleocr"
    assert page.blocks[0].confidence == 0.99
