import json
import subprocess
import sys
from pathlib import Path

import pymupdf

from memocr import ExtractionResult, extract
from memocr.cli import main
from memocr.errors import UnsupportedInputError


def make_pdf(path: Path, text: str = "Phase 1 native PDF") -> None:
    document = pymupdf.open()
    page = document.new_page()
    page.insert_text((72, 72), text)
    document.save(path)
    document.close()


def test_public_api_extracts_native_pdf_in_fast_mode(tmp_path: Path) -> None:
    pdf = tmp_path / "sample.pdf"
    make_pdf(pdf)

    result = extract(pdf, mode="fast")

    assert isinstance(result, ExtractionResult)
    assert result.mode == "fast"
    assert result.pages[0].raw_text == "Phase 1 native PDF"
    assert result.pages[0].final_text == "Phase 1 native PDF"
    assert result.metadata["input_type"] == "pdf"
    assert result.pages[0].metadata["source"] == "pdf_native"
    assert result.pages[0].blocks[0].source_engine == "pymupdf"


def test_cli_outputs_valid_json_for_native_pdf(tmp_path: Path, capsys) -> None:
    pdf = tmp_path / "sample.pdf"
    make_pdf(pdf)

    exit_code = main(["extract", str(pdf), "--mode", "fast", "--format", "json"])

    assert exit_code == 0
    output = json.loads(capsys.readouterr().out)
    assert output["mode"] == "fast"
    assert output["pages"][0]["raw_text"] == "Phase 1 native PDF"
    assert output["pages"][0]["final_text"] == "Phase 1 native PDF"
    assert output["pages"][0]["blocks"][0]["source_engine"] == "pymupdf"


def test_cli_outputs_markdown_and_text_for_native_pdf(tmp_path: Path, capsys) -> None:
    pdf = tmp_path / "sample.pdf"
    make_pdf(pdf)

    assert main(["extract", str(pdf), "--mode", "fast", "--format", "markdown"]) == 0
    markdown = capsys.readouterr().out
    assert "# " in markdown
    assert "## Page 1" in markdown
    assert "Phase 1 native PDF" in markdown

    assert main(["extract", str(pdf), "--mode", "fast", "--format", "text"]) == 0
    assert capsys.readouterr().out.strip() == "Phase 1 native PDF"


def test_python_module_entrypoint_runs_cli(tmp_path: Path) -> None:
    pdf = tmp_path / "sample.pdf"
    make_pdf(pdf)

    completed = subprocess.run(
        [
            sys.executable,
            "-m",
            "memocr",
            "extract",
            str(pdf),
            "--mode",
            "fast",
            "--format",
            "text",
        ],
        check=True,
        capture_output=True,
        text=True,
    )

    assert completed.stdout.strip() == "Phase 1 native PDF"


def test_public_api_rejects_unsupported_input(tmp_path: Path) -> None:
    unsupported = tmp_path / "sample.txt"
    unsupported.write_text("not a pdf", encoding="utf-8")

    try:
        extract(unsupported, mode="fast")
    except UnsupportedInputError:
        pass
    else:
        raise AssertionError("UnsupportedInputError was not raised")
