from __future__ import annotations

import argparse
import re
import shlex
from pathlib import Path


DRIVE_PATH_RE = re.compile(r"^([A-Za-z]):[\\/](.*)$")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Write a project-local WSL shell script for maixcam-yolo-convert.")
    parser.add_argument("--onnx", required=True, help="Windows or WSL path to best.onnx.")
    parser.add_argument("--outdir", required=True, help="Windows or WSL output directory for MaixCAM artifacts.")
    parser.add_argument("--model-name", required=True, help="Base model name, without _int8 suffix.")
    parser.add_argument("--model-type", choices=("yolo11", "yolov8", "yolov5"), default="yolo11")
    parser.add_argument("--calib-dir", required=True, help="Windows or WSL path to calibration images.")
    parser.add_argument("--labels-file", required=True, help="Windows or WSL path to one-label-per-line class file.")
    parser.add_argument("--test-input", default=None, help="Optional Windows or WSL path to one calibration image.")
    parser.add_argument("--input-num", type=int, default=200, help="Calibration image count. Default: 200")
    parser.add_argument("--node-scheme", choices=("auto", "npu", "cpu"), default="auto")
    parser.add_argument("--output", type=Path, required=True, help="Shell script path to write.")
    return parser.parse_args()


def to_wsl_path(value: str) -> str:
    text = str(value).strip()
    match = DRIVE_PATH_RE.match(text)
    if not match:
        return text.replace("\\", "/")
    drive = match.group(1).lower()
    rest = match.group(2).replace("\\", "/")
    return f"/mnt/{drive}/{rest}"


def q(value: str) -> str:
    return shlex.quote(value)


def main() -> None:
    args = parse_args()
    output = args.output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)

    lines = [
        "#!/usr/bin/env bash",
        "set -euo pipefail",
        "",
        "maixcam-yolo-convert \\",
        f"  --onnx {q(to_wsl_path(args.onnx))} \\",
        f"  --outdir {q(to_wsl_path(args.outdir))} \\",
        f"  --model-name {q(args.model_name)} \\",
        f"  --model-type {q(args.model_type)} \\",
        f"  --node-scheme {q(args.node_scheme)} \\",
        f"  --calib-dir {q(to_wsl_path(args.calib_dir))} \\",
        f"  --input-num {q(str(args.input_num))} \\",
        f"  --labels-file {q(to_wsl_path(args.labels_file))}",
    ]
    if args.test_input:
        lines[-1] += " \\"
        lines.append(f"  --test-input {q(to_wsl_path(args.test_input))}")
    lines.append("")

    output.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(f"Wrote: {output}")
    print("Run with:")
    print(f"wsl.exe -d Ubuntu-22.04 -- bash -lc {q('bash ' + q(to_wsl_path(str(output))))}")


if __name__ == "__main__":
    main()
