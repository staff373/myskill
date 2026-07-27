from __future__ import annotations

import argparse
import configparser
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate MaixCAM .mud, .cvimodel, and labels artifacts.")
    parser.add_argument("--export-dir", type=Path, required=True, help="Directory containing converter outputs.")
    parser.add_argument("--model-name", help="Base model name, without _int8 suffix.")
    parser.add_argument("--model-type", choices=("yolo11", "yolov8", "yolov5"), help="Expected MUD model_type.")
    parser.add_argument("--labels-file", type=Path, help="Expected one-label-per-line label file.")
    return parser.parse_args()


def read_labels_file(path: Path) -> list[str]:
    return [line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def read_mud(path: Path) -> configparser.ConfigParser:
    parser = configparser.ConfigParser()
    with path.open("r", encoding="utf-8") as handle:
        parser.read_file(handle)
    return parser


def split_mud_labels(text: str) -> list[str]:
    return [item.strip() for item in text.split(",") if item.strip()]


def find_single(paths: list[Path], kind: str) -> Path:
    if not paths:
        raise SystemExit(f"No {kind} file found.")
    if len(paths) > 1:
        rendered = "\n".join(str(path) for path in paths)
        raise SystemExit(f"Multiple {kind} files found; pass --model-name.\n{rendered}")
    return paths[0]


def main() -> None:
    args = parse_args()
    export_dir = args.export_dir.resolve()
    if not export_dir.is_dir():
        raise SystemExit(f"Export directory not found: {export_dir}")

    if args.model_name:
        mud_path = export_dir / f"{args.model_name}_int8.mud"
    else:
        mud_path = find_single(sorted(export_dir.glob("*_int8.mud")), "MUD")
        args.model_name = mud_path.name[: -len("_int8.mud")]

    if not mud_path.is_file():
        raise SystemExit(f"MUD not found: {mud_path}")

    mud = read_mud(mud_path)
    if not mud.has_section("basic") or not mud.has_section("extra"):
        raise SystemExit("MUD must contain [basic] and [extra] sections.")

    if mud.get("basic", "type", fallback="") != "cvimodel":
        raise SystemExit("MUD [basic] type must be cvimodel.")

    cvimodel_name = mud.get("basic", "model", fallback="")
    if not cvimodel_name:
        raise SystemExit("MUD [basic] model is empty.")
    cvimodel_path = export_dir / cvimodel_name
    if not cvimodel_path.is_file():
        raise SystemExit(f"Referenced cvimodel not found: {cvimodel_path}")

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

    print("MaixCAM artifacts OK")
    print(f"MUD: {mud_path}")
    print(f"CVIMODEL: {cvimodel_path}")
    print(f"Labels: {labels_copy}")
    print(f"Model type: {mud_model_type}")
    print(f"Class count: {len(mud_labels)}")


if __name__ == "__main__":
    main()
