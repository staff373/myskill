from __future__ import annotations

import argparse
import configparser
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate MaixCAM2 .mud, .axmodel, and labels artifacts.")
    parser.add_argument("--export-dir", type=Path, required=True, help="Directory containing MaixCAM2 runtime files.")
    parser.add_argument("--mud-name", default="target_yolo.mud", help="MUD filename. Default: target_yolo.mud")
    parser.add_argument("--model-name", required=True, help="Base model name used for axmodel filenames.")
    parser.add_argument("--model-type", choices=("yolo11", "yolov8", "yolov5"), default=None)
    parser.add_argument("--labels-file", type=Path, default=None, help="Expected one-label-per-line class file.")
    return parser.parse_args()


def read_labels_file(path: Path) -> list[str]:
    return [line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def split_mud_labels(text: str) -> list[str]:
    return [item.strip() for item in text.split(",") if item.strip()]


def read_mud(path: Path) -> configparser.ConfigParser:
    parser = configparser.ConfigParser()
    with path.open("r", encoding="utf-8") as handle:
        parser.read_file(handle)
    return parser


def main() -> None:
    args = parse_args()
    export_dir = args.export_dir.resolve()
    if not export_dir.is_dir():
        raise SystemExit(f"Export directory not found: {export_dir}")

    mud_path = export_dir / args.mud_name
    if not mud_path.is_file():
        raise SystemExit(f"MUD not found: {mud_path}")

    mud = read_mud(mud_path)
    if mud.get("basic", "type", fallback="") != "axmodel":
        raise SystemExit("MUD [basic] type must be axmodel.")

    npu_name = mud.get("basic", "model_npu", fallback="")
    vnpu_name = mud.get("basic", "model_vnpu", fallback="")
    if npu_name != f"{args.model_name}_npu.axmodel":
        raise SystemExit(f"Unexpected model_npu: {npu_name}")
    if vnpu_name != f"{args.model_name}_vnpu.axmodel":
        raise SystemExit(f"Unexpected model_vnpu: {vnpu_name}")

    npu_path = export_dir / npu_name
    vnpu_path = export_dir / vnpu_name
    if not npu_path.is_file():
        raise SystemExit(f"NPU axmodel not found: {npu_path}")
    if not vnpu_path.is_file():
        raise SystemExit(f"VNPU axmodel not found: {vnpu_path}")

    mud_model_type = mud.get("extra", "model_type", fallback="")
    if args.model_type and mud_model_type != args.model_type:
        raise SystemExit(f"Unexpected model_type: {mud_model_type}, expected {args.model_type}")

    mud_labels = split_mud_labels(mud.get("extra", "labels", fallback=""))
    if not mud_labels:
        raise SystemExit("MUD labels are empty.")

    labels_copy = export_dir / f"{args.model_name}.labels.txt"
    if not labels_copy.is_file():
        raise SystemExit(f"Labels copy not found: {labels_copy}")
    copied_labels = read_labels_file(labels_copy)
    if copied_labels != mud_labels:
        raise SystemExit("MUD labels and labels copy differ.")

    if args.labels_file:
        expected_labels = read_labels_file(args.labels_file.resolve())
        if expected_labels != mud_labels:
            raise SystemExit("Expected labels file and MUD labels differ.")

    print("MaixCAM2 artifacts OK")
    print(f"MUD: {mud_path}")
    print(f"NPU: {npu_path}")
    print(f"VNPU: {vnpu_path}")
    print(f"Labels: {labels_copy}")
    print(f"Model type: {mud_model_type}")
    print(f"Class count: {len(mud_labels)}")


if __name__ == "__main__":
    main()
