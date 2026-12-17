"""Command-line interface for the configuration language translator."""

import argparse
from pathlib import Path
import sys
from typing import Optional

from src.errors import ConfigError
from src.evaluator import evaluate_program
from src.parser import parse_config
from src.serializer import serialize_yaml

EXIT_SUCCESS = 0
EXIT_ERROR = 1


def translate_text(source: str) -> str:
    """Parse, evaluate, and serialize configuration text to YAML."""
    program = parse_config(source)
    evaluated = evaluate_program(program)
    return serialize_yaml(evaluated)


def translate_file(input_path: Path, output_path: Path) -> None:
    """Read a configuration file and write translated YAML to output_path."""
    source_text = input_path.read_text(encoding="utf-8")
    yaml_output = translate_text(source_text)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(yaml_output, encoding="utf-8")


def build_arg_parser() -> argparse.ArgumentParser:
    """Create the CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="config-translator",
        description=(
            "Translate educational configuration language (Variant 18) "
            "files to YAML."
        ),
    )
    parser.add_argument(
        "-i",
        "--input",
        required=True,
        type=Path,
        help="Path to the input configuration file.",
    )
    parser.add_argument(
        "-o",
        "--output",
        required=True,
        type=Path,
        help="Path to the output YAML file.",
    )
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    """Run the CLI entry point and return a process exit code."""
    arg_parser = build_arg_parser()
    args = arg_parser.parse_args(argv)
    try:
        translate_file(args.input, args.output)
    except (ConfigError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return EXIT_ERROR
    return EXIT_SUCCESS
