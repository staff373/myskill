from __future__ import annotations

import argparse
from pathlib import Path


IMAGE_SUFFIXES = {".bmp", ".jpeg", ".jpg", ".png", ".webp"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Create empty YOLO label files for images that do not have one yet.")
    parser.add_argument("--images", type=Path, required=True, help="Directory containing raw images.")
    parser.add_argument("--labels", type=Path, required=True, help="Directory containing YOLO .txt labels.")
    parser.add_argument("--dry-run", action="store_true", help="Print planned changes without writing files.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    images_dir = args.images.resolve()
    labels_dir = args.labels.resolve()

    if not images_dir.is_dir():
        raise SystemExit(f"Images directory not found: {images_dir}")

    labels_dir.mkdir(parents=True, exist_ok=True)

    created = 0
    skipped = 0
    for image_path in sorted(images_dir.iterdir()):
        if not image_path.is_file() or image_path.suffix.lower() not in IMAGE_SUFFIXES:
            continue
        label_path = labels_dir / f"{image_path.stem}.txt"
        if label_path.exists():
            skipped += 1
            continue
        created += 1
        if not args.dry_run:
            label_path.write_text("", encoding="utf-8")

    print(f"Images scanned: {created + skipped}")
    print(f"Existing labels: {skipped}")
    print(f"Empty labels created: {created}")
    if args.dry_run:
        print("Dry run only, no files written.")


if __name__ == "__main__":
    main()
