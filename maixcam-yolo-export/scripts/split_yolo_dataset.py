from __future__ import annotations

import argparse
import random
import shutil
from pathlib import Path


IMAGE_SUFFIXES = {".bmp", ".jpeg", ".jpg", ".png", ".webp"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Split a YOLO detection dataset into train/val folders with the standard Ultralytics layout."
    )
    parser.add_argument("--images", type=Path, required=True, help="Directory that contains raw image files.")
    parser.add_argument("--labels", type=Path, required=True, help="Directory that contains raw YOLO .txt label files.")
    parser.add_argument("--output", type=Path, required=True, help="Output dataset root.")
    parser.add_argument("--train-ratio", type=float, default=0.9, help="Train split ratio. Default: 0.9")
    parser.add_argument("--seed", type=int, default=42, help="Random seed. Default: 42")
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Remove the output directory first if it already exists.",
    )
    return parser.parse_args()


def collect_images(images_dir: Path) -> list[Path]:
    return sorted(path for path in images_dir.iterdir() if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES)


def ensure_output_dirs(output_root: Path, overwrite: bool) -> None:
    if output_root.exists():
        if not overwrite:
            raise SystemExit(f"Output already exists: {output_root}\nUse --overwrite to rebuild it.")
        shutil.rmtree(output_root)

    for split_name in ("train", "val"):
        (output_root / "images" / split_name).mkdir(parents=True, exist_ok=True)
        (output_root / "labels" / split_name).mkdir(parents=True, exist_ok=True)


def copy_pair(image_path: Path, label_path: Path, target_root: Path, split_name: str) -> None:
    shutil.copy2(image_path, target_root / "images" / split_name / image_path.name)
    shutil.copy2(label_path, target_root / "labels" / split_name / label_path.name)


def main() -> None:
    args = parse_args()

    images_dir = args.images.resolve()
    labels_dir = args.labels.resolve()
    output_root = args.output.resolve()

    if not images_dir.exists():
        raise SystemExit(f"Images directory not found: {images_dir}")
    if not labels_dir.exists():
        raise SystemExit(f"Labels directory not found: {labels_dir}")
    if not 0 < args.train_ratio < 1:
        raise SystemExit("--train-ratio must be between 0 and 1.")

    images = collect_images(images_dir)
    if not images:
        raise SystemExit(f"No supported images found in: {images_dir}")

    valid_pairs: list[tuple[Path, Path]] = []
    skipped_images: list[str] = []

    for image_path in images:
        label_path = labels_dir / f"{image_path.stem}.txt"
        if not label_path.exists():
            skipped_images.append(image_path.name)
            continue
        valid_pairs.append((image_path, label_path))

    if not valid_pairs:
        raise SystemExit("No image/label pairs were found. Check that image basenames match label basenames.")

    random.Random(args.seed).shuffle(valid_pairs)
    train_count = int(len(valid_pairs) * args.train_ratio)

    if train_count == 0:
        raise SystemExit("Train split would be empty. Increase --train-ratio or add more data.")
    if train_count == len(valid_pairs):
        train_count = len(valid_pairs) - 1

    train_pairs = valid_pairs[:train_count]
    val_pairs = valid_pairs[train_count:]

    ensure_output_dirs(output_root, args.overwrite)

    for image_path, label_path in train_pairs:
        copy_pair(image_path, label_path, output_root, "train")
    for image_path, label_path in val_pairs:
        copy_pair(image_path, label_path, output_root, "val")

    print(f"Input images: {len(images)}")
    print(f"Usable pairs: {len(valid_pairs)}")
    print(f"Train pairs:  {len(train_pairs)}")
    print(f"Val pairs:    {len(val_pairs)}")
    if skipped_images:
        print(f"Skipped images without labels: {len(skipped_images)}")
        for name in skipped_images[:10]:
            print(f"  - {name}")
        if len(skipped_images) > 10:
            print("  - ...")
    print(f"Dataset written to: {output_root}")


if __name__ == "__main__":
    main()
