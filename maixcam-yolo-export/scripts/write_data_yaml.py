from __future__ import annotations

import argparse
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Write a Ultralytics data.yaml file for a detection dataset.")
    parser.add_argument("--dataset-root", type=Path, required=True, help="Dataset root with images/train and labels/train.")
    parser.add_argument("--output", type=Path, help="Output yaml path. Default: <dataset-root>/data.yaml")
    parser.add_argument("--train", default="images/train", help="Train path relative to dataset root.")
    parser.add_argument("--val", default="images/val", help="Val path relative to dataset root.")
    parser.add_argument("--test", default="", help="Optional test path relative to dataset root.")
    parser.add_argument("--classes-file", type=Path, help="Text file with one class name per line.")
    parser.add_argument("--names", nargs="*", help="Class names. Example: --names person car dog")
    return parser.parse_args()


def load_class_names(args: argparse.Namespace) -> list[str]:
    if args.classes_file:
        class_file = args.classes_file.resolve()
        if not class_file.exists():
            raise SystemExit(f"Classes file not found: {class_file}")
        names = [line.strip() for line in class_file.read_text(encoding="utf-8").splitlines() if line.strip()]
    elif args.names:
        names = [name.strip() for name in args.names if name.strip()]
    else:
        raise SystemExit("Provide class names with --classes-file or --names.")

    if not names:
        raise SystemExit("Class names list is empty.")

    return names


def render_yaml(dataset_root: Path, train: str, val: str, test: str, names: list[str]) -> str:
    lines = [
        f"path: {dataset_root.as_posix()}",
        f"train: {train}",
        f"val: {val}",
        f"nc: {len(names)}",
        "names:",
    ]
    for name in names:
        lines.append(f"- {name}")
    if test:
        lines.insert(3, f"test: {test}")
    return "\n".join(lines) + "\n"


def main() -> None:
    args = parse_args()

    dataset_root = args.dataset_root.resolve()
    if not dataset_root.exists():
        raise SystemExit(f"Dataset root not found: {dataset_root}")

    names = load_class_names(args)
    output_path = args.output.resolve() if args.output else dataset_root / "data.yaml"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(render_yaml(dataset_root, args.train, args.val, args.test, names), encoding="utf-8")
    print(f"data.yaml written to: {output_path}")


if __name__ == "__main__":
    main()
