from __future__ import annotations

import argparse
from pathlib import Path

import onnx


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Extract an ONNX subgraph by input and output tensor names.")
    parser.add_argument("--onnx", type=Path, required=True, help="Source ONNX path.")
    parser.add_argument("--output", type=Path, required=True, help="Extracted ONNX path.")
    parser.add_argument("--input-names", required=True, help="Comma-separated graph input names.")
    parser.add_argument("--output-names", required=True, help="Comma-separated graph output tensor names.")
    return parser.parse_args()


def split_names(text: str) -> list[str]:
    return [item.strip() for item in text.split(",") if item.strip()]


def main() -> None:
    args = parse_args()
    output = args.output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    onnx.utils.extract_model(
        str(args.onnx.resolve()),
        str(output),
        split_names(args.input_names),
        split_names(args.output_names),
    )
    print(f"Wrote: {output}")


if __name__ == "__main__":
    main()
