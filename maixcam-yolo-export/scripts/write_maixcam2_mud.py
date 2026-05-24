from __future__ import annotations

import argparse
import shutil
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Write a MaixCAM2 axmodel .mud plus labels copy.")
    parser.add_argument("--output-dir", type=Path, required=True, help="Directory for runtime files.")
    parser.add_argument("--mud-name", default="target_yolo.mud", help="MUD filename. Default: target_yolo.mud")
    parser.add_argument("--model-name", required=True, help="Base model name used for axmodel filenames.")
    parser.add_argument("--model-type", choices=("yolo11", "yolov8", "yolov5"), default="yolo11")
    parser.add_argument("--labels-file", type=Path, required=True, help="One-label-per-line class file.")
    parser.add_argument("--labels-output-name", default=None, help="Optional output labels filename.")
    return parser.parse_args()


def read_labels(path: Path) -> list[str]:
    labels = [line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if not labels:
        raise SystemExit(f"No labels found in: {path}")
    return labels


def main() -> None:
    args = parse_args()
    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    labels_file = args.labels_file.resolve()
    if not labels_file.is_file():
        raise SystemExit(f"Labels file not found: {labels_file}")

    labels = read_labels(labels_file)
    npu_name = f"{args.model_name}_npu.axmodel"
    vnpu_name = f"{args.model_name}_vnpu.axmodel"
    labels_output_name = args.labels_output_name or f"{args.model_name}.labels.txt"

    mud_text = "\n".join(
        [
            "[basic]",
            "type = axmodel",
            f"model_npu = {npu_name}",
            f"model_vnpu = {vnpu_name}",
            "",
            "[extra]",
            f"model_type = {args.model_type}",
            "type=detector",
            "input_type = rgb",
            f"labels = {','.join(labels)}",
            "",
            "input_cache = true",
            "output_cache = true",
            "input_cache_flush = false",
            "output_cache_inval = true",
            "",
            "mean = 0,0,0",
            "scale = 0.00392156862745098, 0.00392156862745098, 0.00392156862745098",
            "",
        ]
    )

    mud_path = output_dir / args.mud_name
    mud_path.write_text(mud_text, encoding="utf-8", newline="\n")
    labels_copy = output_dir / labels_output_name
    shutil.copy2(labels_file, labels_copy)

    print(f"MUD: {mud_path}")
    print(f"Labels: {labels_copy}")


if __name__ == "__main__":
    main()
