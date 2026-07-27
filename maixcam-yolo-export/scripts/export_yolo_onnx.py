from __future__ import annotations

import argparse
from pathlib import Path

from ultralytics import YOLO


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Export a trained Ultralytics YOLO .pt model to static ONNX.")
    parser.add_argument("--model", required=True, help="Path to best.pt.")
    parser.add_argument("--imgsz", type=int, default=320, help="Static export image size. Default: 320")
    parser.add_argument("--device", default=None, help="Export device, for example cpu or 0.")
    parser.add_argument(
        "--opset",
        type=int,
        default=19,
        help="ONNX opset. Default: 19 for MaixCAM TPU-MLIR/onnxruntime compatibility.",
    )
    parser.add_argument("--simplify", action="store_true", help="Simplify ONNX during export.")
    parser.add_argument("--dynamic", action="store_true", help="Export dynamic shape ONNX. Do not use for MaixCAM conversion.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    model_path = Path(args.model).resolve()
    if not model_path.is_file():
        raise SystemExit(f"Model not found: {model_path}")

    export_kwargs = {
        "format": "onnx",
        "imgsz": args.imgsz,
        "simplify": args.simplify,
        "dynamic": args.dynamic,
    }
    if args.device is not None:
        export_kwargs["device"] = args.device
    if args.opset is not None:
        export_kwargs["opset"] = args.opset

    model = YOLO(str(model_path))
    export_path = Path(model.export(**export_kwargs)).resolve()
    print(f"ONNX export: {export_path}")


if __name__ == "__main__":
    main()
