from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Inspect ONNX graph names and infer YOLO head outputs.")
    parser.add_argument("onnx", type=Path, help="ONNX model path.")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON.")
    parser.add_argument("--wsl-distro", default="Ubuntu-22.04", help="Fallback WSL distro when local Python has no onnx.")
    return parser.parse_args()


def to_wsl_path(path: Path) -> str:
    resolved = path.resolve()
    drive = resolved.drive.rstrip(":").lower()
    if not drive:
        return str(resolved).replace("\\", "/")
    tail = str(resolved).replace("\\", "/").split(":", 1)[1].lstrip("/")
    return f"/mnt/{drive}/{tail}"


def fallback_to_wsl(args: argparse.Namespace) -> None:
    if not sys.platform.startswith("win"):
        raise
    cmd = [
        "wsl.exe",
        "-d",
        args.wsl_distro,
        "--",
        "python3",
        to_wsl_path(Path(__file__)),
        to_wsl_path(args.onnx),
    ]
    if args.json:
        cmd.append("--json")
    subprocess.run(cmd, check=True)


def tensor_dims(value_info) -> list[str]:
    dims: list[str] = []
    tensor_type = value_info.type.tensor_type
    for dim in tensor_type.shape.dim:
        if dim.dim_value:
            dims.append(str(dim.dim_value))
        elif dim.dim_param:
            dims.append(dim.dim_param)
        else:
            dims.append("?")
    return dims


MODEL_PART_RE = re.compile(r"/model\.(\d+)/")


def shape_map(model) -> dict[str, list[str]]:
    try:
        import onnx

        inferred = onnx.shape_inference.infer_shapes(model)
    except Exception:
        inferred = model

    shapes: dict[str, list[str]] = {}
    for item in list(inferred.graph.input) + list(inferred.graph.value_info) + list(inferred.graph.output):
        shapes[item.name] = tensor_dims(item)
    return shapes


def model_part_index(name: str) -> int:
    match = MODEL_PART_RE.search(name)
    if not match:
        return -1
    return int(match.group(1))


def infer_yolo_concat_outputs(model) -> list[str]:
    shapes = shape_map(model)
    candidates: list[tuple[str, str]] = []
    for node in model.graph.node:
        for output in node.output:
            if "Concat" in node.name or "Concat" in output:
                candidates.append((node.name, output))

    four_dim = [(name, output) for name, output in candidates if len(shapes.get(output, [])) == 4]
    if len(four_dim) >= 3:
        groups: dict[int, list[str]] = {}
        for name, output in four_dim:
            groups.setdefault(model_part_index(name), []).append(output)
        for index in sorted(groups, reverse=True):
            if len(groups[index]) >= 3:
                return groups[index][-3:]
        return [output for _, output in four_dim[-3:]]

    outputs = [output for _, output in candidates]
    if len(outputs) >= 3:
        return outputs[-3:]
    return outputs


def main() -> None:
    args = parse_args()
    try:
        import onnx
    except ModuleNotFoundError:
        fallback_to_wsl(args)
        return

    model = onnx.load(str(args.onnx.resolve()))
    inputs = [{"name": item.name, "dims": tensor_dims(item)} for item in model.graph.input]
    outputs = [{"name": item.name, "dims": tensor_dims(item)} for item in model.graph.output]
    concat_outputs = infer_yolo_concat_outputs(model)
    opsets = [{"domain": item.domain or "ai.onnx", "version": item.version} for item in model.opset_import]

    data = {
        "onnx": str(args.onnx.resolve()),
        "opsets": opsets,
        "inputs": inputs,
        "outputs": outputs,
        "inferred_yolo_concat_outputs": concat_outputs,
    }

    if args.json:
        print(json.dumps(data, indent=2))
        return

    print("onnx:", data["onnx"])
    print("opsets:")
    for item in opsets:
        print(" ", item["domain"], item["version"])
    print("inputs:")
    for item in inputs:
        print(" ", item["name"], "x".join(item["dims"]))
    print("outputs:")
    for item in outputs:
        print(" ", item["name"], "x".join(item["dims"]))
    print("inferred YOLO concat outputs:")
    for name in concat_outputs:
        print(" ", name)


if __name__ == "__main__":
    main()
