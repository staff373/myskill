from __future__ import annotations

import argparse
import random
import shutil
from pathlib import Path


IMAGE_SUFFIXES = {".bmp", ".jpeg", ".jpg", ".png", ".webp"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Copy representative images into a MaixCAM calibration directory.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--dataset-root", type=Path, help="YOLO dataset root with images/train and images/val.")
    group.add_argument("--images-dir", type=Path, help="Directory containing calibration candidate images.")
    parser.add_argument("--output", type=Path, required=True, help="Output calibration directory, often calib200.")
    parser.add_argument("--count", type=int, default=200, help="Maximum images to copy. Default: 200")
    parser.add_argument("--seed", type=int, default=42, help="Shuffle seed. Default: 42")
    parser.add_argument("--overwrite", action="store_true", help="Rebuild the output directory if it exists.")
    return parser.parse_args()


def collect_images_from_dir(path: Path) -> list[Path]:
    if not path.is_dir():
        return []
    return sorted(item for item in path.iterdir() if item.is_file() and item.suffix.lower() in IMAGE_SUFFIXES)


def collect_candidates(args: argparse.Namespace) -> list[Path]:
    if args.images_dir:
        return collect_images_from_dir(args.images_dir.resolve())

    root = args.dataset_root.resolve()
    candidates: list[Path] = []
    for rel in ("images/val", "images/train", "images/test"):
        candidates.extend(collect_images_from_dir(root / rel))
    return candidates


def ensure_output(path: Path, overwrite: bool) -> None:
    if path.exists():
        if not overwrite:
            raise SystemExit(f"Output already exists: {path}\nUse --overwrite to rebuild it.")
        if not path.is_dir():
            raise SystemExit(f"Output exists but is not a directory: {path}")
        shutil.rmtree(path)
    path.mkdir(parents=True, exist_ok=True)


def main() -> None:
    args = parse_args()
    if args.count <= 0:
        raise SystemExit("--count must be positive.")

    output = args.output.resolve()
    candidates = collect_candidates(args)
    if not candidates:
        raise SystemExit("No calibration candidate images found.")

    selected = list(candidates)
    random.Random(args.seed).shuffle(selected)
    selected = selected[: args.count]

    ensure_output(output, args.overwrite)
    for index, source in enumerate(selected, start=1):
        target = output / f"{index:04d}{source.suffix.lower()}"
        shutil.copy2(source, target)

    manifest = output.parent / f"{output.name}_manifest.txt"
    manifest.write_text("\n".join(str(path) for path in selected) + "\n", encoding="utf-8")

    print(f"Calibration images: {len(selected)}")
    print(f"Output: {output}")
    print(f"Manifest: {manifest}")
    if len(selected) < args.count:
        print(f"Warning: requested {args.count}, only found {len(selected)} images.")


if __name__ == "__main__":
    main()
