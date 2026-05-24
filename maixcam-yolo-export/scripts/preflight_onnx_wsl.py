from __future__ import annotations

import argparse
import subprocess
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Load an exported ONNX model in the MaixCAM WSL runtime with onnxruntime.")
    parser.add_argument("--onnx", type=Path, required=True, help="Windows path to the exported ONNX file.")
    parser.add_argument("--wsl-distro", default="Ubuntu-22.04", help="WSL distro name. Default: Ubuntu-22.04")
    parser.add_argument(
        "--venv-activate",
        default="/root/.venvs/maixcam-tpu-mlir/bin/activate",
        help="WSL venv activation path. Default: /root/.venvs/maixcam-tpu-mlir/bin/activate",
    )
    return parser.parse_args()


def to_wsl_path(path: Path) -> str:
    resolved = path.resolve()
    drive = resolved.drive.rstrip(":").lower()
    tail = str(resolved).replace("\\", "/").split(":", 1)[1].lstrip("/")
    return f"/mnt/{drive}/{tail}"


def main() -> None:
    args = parse_args()
    onnx_path = args.onnx.resolve()
    if not onnx_path.is_file():
        raise SystemExit(f"ONNX not found: {onnx_path}")

    wsl_onnx = to_wsl_path(onnx_path)
    bash_script = "\n".join(
        [
            f"source {args.venv_activate}",
            "python - <<'PY'",
            "import onnx",
            "import onnxruntime as ort",
            f"p = {wsl_onnx!r}",
            "print('opsets', [(o.domain or 'ai.onnx', o.version) for o in onnx.load(p).opset_import])",
            "session = ort.InferenceSession(p, providers=['CPUExecutionProvider'])",
            "print('inputs', [i.name for i in session.get_inputs()])",
            "print('outputs', [o.name for o in session.get_outputs()])",
            "PY",
        ]
    )

    subprocess.run(
        ["wsl.exe", "-d", args.wsl_distro, "--", "bash", "-lc", bash_script],
        check=True,
    )


if __name__ == "__main__":
    main()
