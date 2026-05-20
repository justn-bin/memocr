import argparse
from pathlib import Path

from memocr.config import SUPPORTED_MODES, SUPPORTED_OUTPUT_FORMATS
from memocr.output.json import to_json
from memocr.output.markdown import to_markdown
from memocr.output.memory import to_memory_json
from memocr.output.text import to_text
from memocr.pipeline import extract


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="memocr")
    subparsers = parser.add_subparsers(dest="command", required=True)
    extract_parser = subparsers.add_parser("extract", help="Extract structured text from a PDF or image")
    extract_parser.add_argument("input", type=Path)
    extract_parser.add_argument("--mode", choices=sorted(SUPPORTED_MODES), default="balanced")
    extract_parser.add_argument("--format", choices=sorted(SUPPORTED_OUTPUT_FORMATS), default="json")
    extract_parser.add_argument("--engines", default=None, help="Comma-separated OCR engines")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "extract":
        engines = [part.strip() for part in args.engines.split(",") if part.strip()] if args.engines else None
        result = extract(args.input, mode=args.mode, engines=engines)
        print(_format_result(result, args.format))
        return 0
    parser.error("unknown command")
    return 2


def _format_result(result, output_format: str) -> str:
    if output_format == "json":
        return to_json(result)
    if output_format == "markdown":
        return to_markdown(result)
    if output_format == "text":
        return to_text(result)
    if output_format == "memory-json":
        return to_memory_json(result)
    raise ValueError(f"Unsupported output format: {output_format}")
