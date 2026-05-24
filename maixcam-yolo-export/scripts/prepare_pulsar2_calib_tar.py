from __future__ import annotations

import argparse
import random
import shutil
import tarfile
from pathlib import Path


VALID_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Create Pulsar2 calibration images.tar from representative images.")
    parser.add_argument("--images", type=Path, required=True, help="Directory containing representative images.")
    parser.add_argument("--output", type=Path, required=True, help="Output tar path, usually tmp_images/images.tar.")
    parser.add_argument("--count", type=int, default=200, help="Number of images to include. Default: 200")
    parser.add_argument("--seed", type=int, default=0, help="Random sample seed. Default: 0")
    parser.add_argument("--copy-dir", type=Path, default=None, help="Optional directory to copy sampled images into before tarring.")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite output/copy-dir if they already exist.")
    return parser.parse_args()


def list_images(path: Path) -> list[Path]:
    return [
        item
        for item in sorted(path.iterdir())
        if item.is_file() and item.suffix.lower() in VALID_EXTENSIONS
    ]


def main() -> None:
    args = parse_args()
    images_dir = args.images.resolve()
    if not images_dir.is_dir():
        raise SystemExit(f"Images directory not found: {images_dir}")

    valid = list_images(images_dir)
    if len(valid) < args.count:
        raise SystemExit(f"Not enough calibration images: have {len(valid)}, need {args.count}")

    output = args.output.resolve()
    if output.exists() and not args.overwrite:
        raise SystemExit(f"Output already exists: {output}\nPass --overwrite to replace it.")
    output.parent.mkdir(parents=True, exist_ok=True)

    random.seed(args.seed)
    selected = random.sample(valid, args.count)

    copy_dir = args.copy_dir.resolve() if args.copy_dir else output.parent / "images"
    if copy_dir.exists():
        if not args.overwrite:
            raise SystemExit(f"Copy directory already exists: {copy_dir}\nPass --overwrite to replace it.")
        shutil.rmtree(copy_dir)
    copy_dir.mkdir(parents=True, exist_ok=True)

    for path in selected:
        shutil.copy2(path, copy_dir / path.name)

    if output.exists():
        output.unlink()
    with tarfile.open(output, "w") as tar:
        for path in sorted(copy_dir.iterdir()):
            if path.is_file():
                tar.add(path, arcname=path.name)

    print(f"Images: {images_dir}")
    print(f"Selected: {len(selected)}")
    print(f"Copied: {copy_dir}")
    print(f"Wrote: {output}")


if __name__ == "__main__":
    main()
