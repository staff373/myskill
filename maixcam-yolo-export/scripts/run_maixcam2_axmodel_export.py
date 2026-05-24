from __future__ import annotations

import argparse
import json
import shlex
import shutil
import subprocess
import sys
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parent


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Convert YOLO ONNX to MaixCAM2 axmodel runtime files with Pulsar2.")
    parser.add_argument("--onnx", type=Path, required=True, help="Static-shape YOLO ONNX path.")
    parser.add_argument("--export-dir", type=Path, required=True, help="MaixCAM2 export workspace. Runtime files go under out/.")
    parser.add_argument("--model-name", required=True, help="Base model name for *_npu.axmodel and *_vnpu.axmodel.")
    parser.add_argument("--model-type", choices=("yolo11", "yolov8", "yolov5"), default="yolo11")
    parser.add_argument("--calib-dir", type=Path, required=True, help="Representative calibration image directory.")
    parser.add_argument("--labels-file", type=Path, required=True, help="One-label-per-line class file.")
    parser.add_argument("--calib-count", type=int, default=200, help="Calibration image count. Default: 200")
    parser.add_argument("--input-names", default="", help="Comma-separated ONNX input names. Default: infer first input.")
    parser.add_argument("--output-names", default="", help="Comma-separated YOLO head output names. Default: infer last 3 Concat outputs.")
    parser.add_argument("--wsl-distro", default="Ubuntu-22.04", help="WSL distro name. Default: Ubuntu-22.04")
    parser.add_argument("--pulsar2", default="/opt/ax_pulsar2_6.0_lite_package/bin/pulsar2", help="Pulsar2 binary path inside WSL.")
    parser.add_argument("--target-hardware", default="AX620E", help="Pulsar2 target hardware. Default: AX620E")
    parser.add_argument("--mud-name", default="target_yolo.mud", help="Runtime MUD filename. Default: target_yolo.mud")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite existing export workspace.")
    return parser.parse_args()


def to_wsl_path(path: Path) -> str:
    resolved = path.resolve()
    drive = resolved.drive.rstrip(":").lower()
    if not drive:
        return str(resolved).replace("\\", "/")
    tail = str(resolved).replace("\\", "/").split(":", 1)[1].lstrip("/")
    return f"/mnt/{drive}/{tail}"


def write_shell_script(args: argparse.Namespace, shell_path: Path) -> None:
    scripts_dir = to_wsl_path(SCRIPT_DIR)
    onnx_path = to_wsl_path(args.onnx)
    export_dir = to_wsl_path(args.export_dir)
    calib_dir = to_wsl_path(args.calib_dir)
    input_names = args.input_names
    output_names = args.output_names

    build_config = {
        "model_type": "ONNX",
        "npu_mode": "NPU2",
        "quant": {
            "input_configs": [
                {
                    "tensor_name": "__INPUT_NAME__",
                    "calibration_dataset": "tmp_images/images.tar",
                    "calibration_size": args.calib_count,
                    "calibration_mean": [0, 0, 0],
                    "calibration_std": [255, 255, 255],
                }
            ],
            "calibration_method": "MinMax",
            "precision_analysis": True,
        },
        "input_processors": [
            {
                "tensor_name": "__INPUT_NAME__",
                "tensor_format": "RGB",
                "tensor_layout": "NCHW",
                "src_format": "RGB",
                "src_dtype": "U8",
                "src_layout": "NHWC",
                "csc_mode": "NoCSC",
            }
        ],
        "output_processors": [],
        "compiler": {
            "check": 3,
            "check_mode": "CheckOutput",
            "check_cosine_simularity": 0.9,
        },
    }
    build_config_json = json.dumps(build_config, indent=2)

    shell = f"""#!/usr/bin/env bash
set -euo pipefail

ONNX_SRC={shlex.quote(onnx_path)}
EXPORT_DIR={shlex.quote(export_dir)}
CALIB_SRC={shlex.quote(calib_dir)}
SCRIPTS_DIR={shlex.quote(scripts_dir)}
PULSAR2={shlex.quote(args.pulsar2)}
TARGET_HARDWARE={shlex.quote(args.target_hardware)}
MODEL_NAME={shlex.quote(args.model_name)}
IMAGES_NUM={shlex.quote(str(args.calib_count))}
INPUT_NAMES={shlex.quote(input_names)}
OUTPUT_NAMES={shlex.quote(output_names)}

mkdir -p "${{EXPORT_DIR}}/tmp1" "${{EXPORT_DIR}}/out" "${{EXPORT_DIR}}/logs"
cd "${{EXPORT_DIR}}"

echo "[1/6] Inspect ONNX"
GRAPH_JSON="$(python3 "${{SCRIPTS_DIR}}/inspect_onnx_graph.py" "${{ONNX_SRC}}" --json)"
printf '%s\\n' "${{GRAPH_JSON}}" > logs/inspect_onnx.json
python3 "${{SCRIPTS_DIR}}/inspect_onnx_graph.py" "${{ONNX_SRC}}" | tee logs/inspect_onnx.log

if [ -z "${{INPUT_NAMES}}" ]; then
  INPUT_NAMES="$(printf '%s' "${{GRAPH_JSON}}" | python3 -c 'import json,sys; d=json.load(sys.stdin); print(d["inputs"][0]["name"])')"
fi
if [ -z "${{OUTPUT_NAMES}}" ]; then
  OUTPUT_NAMES="$(printf '%s' "${{GRAPH_JSON}}" | python3 -c 'import json,sys; d=json.load(sys.stdin); outs=d["inferred_yolo_concat_outputs"]; assert len(outs)==3, "pass --output-names, inferred %d outputs" % len(outs); print(",".join(outs))')"
fi
FIRST_INPUT="${{INPUT_NAMES%%,*}}"

echo "input names: ${{INPUT_NAMES}}"
echo "output names: ${{OUTPUT_NAMES}}"

echo "[2/6] Extract YOLO head outputs"
python3 "${{SCRIPTS_DIR}}/extract_onnx_outputs.py" \\
  --onnx "${{ONNX_SRC}}" \\
  --output "tmp1/${{MODEL_NAME}}_extracted.onnx" \\
  --input-names "${{INPUT_NAMES}}" \\
  --output-names "${{OUTPUT_NAMES}}"

echo "[3/6] Simplify ONNX"
python3 -m onnxsim "tmp1/${{MODEL_NAME}}_extracted.onnx" "tmp1/${{MODEL_NAME}}.onnx"

echo "[4/6] Prepare Pulsar2 calibration tar"
python3 "${{SCRIPTS_DIR}}/prepare_pulsar2_calib_tar.py" \\
  --images "${{CALIB_SRC}}" \\
  --output "tmp_images/images.tar" \\
  --count "${{IMAGES_NUM}}" \\
  --overwrite

write_config() {{
  local mode="$1"
  local output_path="$2"
  python3 - "${{mode}}" "${{FIRST_INPUT}}" "${{OUTPUT_NAMES}}" "${{IMAGES_NUM}}" "${{output_path}}" <<'PY'
import json
import sys

mode, input_name, output_names, images_num, output_path = sys.argv[1:6]
config = json.loads(r'''{build_config_json}''')
config["npu_mode"] = mode
config["quant"]["input_configs"][0]["tensor_name"] = input_name
config["quant"]["input_configs"][0]["calibration_size"] = int(images_num)
config["input_processors"][0]["tensor_name"] = input_name
config["output_processors"] = [
    {{"tensor_name": name, "dst_perm": [0, 2, 3, 1]}}
    for name in output_names.split(",")
    if name.strip()
]
with open(output_path, "w", encoding="utf-8") as fp:
    json.dump(config, fp, indent=2)
PY
}}

build_one() {{
  local mode="$1"
  local suffix="$2"
  local tmp_dir="tmp_${{suffix}}"
  local config_path="${{tmp_dir}}/yolo_build_config.json"

  echo "[5/6] Build ${{suffix}}.axmodel with ${{mode}}"
  rm -rf "${{tmp_dir}}"
  mkdir -p "${{tmp_dir}}"
  write_config "${{mode}}" "${{config_path}}"
  "${{PULSAR2}}" build \\
    --target_hardware "${{TARGET_HARDWARE}}" \\
    --input "tmp1/${{MODEL_NAME}}.onnx" \\
    --output_dir "${{tmp_dir}}" \\
    --config "${{config_path}}" \\
    2>&1 | tee "logs/build_${{suffix}}.log"
  cp "${{tmp_dir}}/compiled.axmodel" "out/${{MODEL_NAME}}_${{suffix}}.axmodel"
}}

build_one "NPU2" "npu"
build_one "NPU1" "vnpu"

echo "[6/6] Runtime axmodel files"
ls -lh out
"""
    shell_path.write_text(shell, encoding="utf-8", newline="\n")


def run(cmd: list[str]) -> None:
    print("[cmd]", subprocess.list2cmdline(cmd), flush=True)
    subprocess.run(cmd, check=True)


def main() -> None:
    args = parse_args()
    onnx_path = args.onnx.resolve()
    export_dir = args.export_dir.resolve()
    calib_dir = args.calib_dir.resolve()
    labels_file = args.labels_file.resolve()

    if not onnx_path.is_file():
        raise SystemExit(f"ONNX not found: {onnx_path}")
    if not calib_dir.is_dir():
        raise SystemExit(f"Calibration directory not found: {calib_dir}")
    if not labels_file.is_file():
        raise SystemExit(f"Labels file not found: {labels_file}")

    if export_dir.exists():
        if not args.overwrite:
            raise SystemExit(f"Export directory already exists: {export_dir}\nPass --overwrite to rebuild it.")
        shutil.rmtree(export_dir)
    export_dir.mkdir(parents=True, exist_ok=True)

    shell_path = export_dir / "convert_maixcam2_with_wsl.sh"
    write_shell_script(args, shell_path)
    run(["wsl.exe", "-d", args.wsl_distro, "--", "bash", "-lc", f"bash {shlex.quote(to_wsl_path(shell_path))}"])

    runtime_dir = export_dir / "out"
    run(
        [
            sys.executable,
            str(SCRIPT_DIR / "write_maixcam2_mud.py"),
            "--output-dir",
            str(runtime_dir),
            "--mud-name",
            args.mud_name,
            "--model-name",
            args.model_name,
            "--model-type",
            args.model_type,
            "--labels-file",
            str(labels_file),
        ]
    )
    run(
        [
            sys.executable,
            str(SCRIPT_DIR / "check_maixcam2_artifacts.py"),
            "--export-dir",
            str(runtime_dir),
            "--mud-name",
            args.mud_name,
            "--model-name",
            args.model_name,
            "--model-type",
            args.model_type,
            "--labels-file",
            str(labels_file),
        ]
    )

    summary = {
        "onnx": str(onnx_path),
        "export_dir": str(export_dir),
        "runtime_dir": str(runtime_dir),
        "mud": str(runtime_dir / args.mud_name),
        "npu_axmodel": str(runtime_dir / f"{args.model_name}_npu.axmodel"),
        "vnpu_axmodel": str(runtime_dir / f"{args.model_name}_vnpu.axmodel"),
        "labels": str(runtime_dir / f"{args.model_name}.labels.txt"),
        "convert_script": str(shell_path),
    }
    summary_path = export_dir / "maixcam2_export_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Summary: {summary_path}")


if __name__ == "__main__":
    main()
