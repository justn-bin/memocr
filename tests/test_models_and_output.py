from memocr.output.json import to_json
from memocr.output.markdown import to_markdown
from memocr.output.memory import to_memory_dict
from memocr.output.text import to_text
from memocr.types import ExtractionResult, OCRBlock, OCRPage


def make_result() -> ExtractionResult:
    return ExtractionResult(
        file="sample.pdf",
        mode="fast",
        pages=[
            OCRPage(
                page=1,
                raw_text="Hello memocr",
                final_text="Hello memocr",
                blocks=[OCRBlock(text="Hello memocr", confidence=1.0, source_engine="test")],
            )
        ],
    )


def test_json_output_preserves_raw_text() -> None:
    output = to_json(make_result())
    assert '"raw_text": "Hello memocr"' in output
    assert '"source_engine": "test"' in output


def test_markdown_and_text_output() -> None:
    result = make_result()
    assert "# sample.pdf" in to_markdown(result)
    assert to_text(result) == "Hello memocr"


def test_memory_export_schema_name() -> None:
    memory = to_memory_dict(make_result())
    assert memory["schema"] == "memocr.memory.v1"
    assert memory["pages"][0]["raw_text"] == "Hello memocr"
