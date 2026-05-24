from __future__ import annotations

import argparse
from pathlib import Path

from ultralytics import YOLO


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train a YOLO detection model with a reusable wrapper.")
    parser.add_argument("--model", required=True, help="Model weights or model yaml path.")
    parser.add_argument("--data", required=True, help="Path to data.yaml.")
    parser.add_argument("--epochs", type=int, default=100, help="Training epochs. Default: 100")
    parser.add_argument("--imgsz", type=int, default=640, help="Train image size. Default: 640")
    parser.add_argument("--batch", type=int, default=16, help="Batch size. Default: 16")
    parser.add_argument("--workers", type=int, default=0, help="Data loader workers. Default: 0")
    parser.add_argument("--device", default=None, help="Training device. Example: cpu, 0, 0,1")
    parser.add_argument("--project", default="runs/train", help="Training output root.")
    parser.add_argument("--name", default="exp", help="Experiment name.")
    parser.add_argument("--resume", action="store_true", help="Resume from the last checkpoint.")
    parser.add_argument("--skip-val", action="store_true", help="Skip the extra validation call after training.")
    parser.add_argument("--save-dir-file", default=None, help="Optional file to write the resolved training output dir.")
    parser.add_argument("--val-project", default=None, help="Optional output root for the extra best.pt validation pass.")
    parser.add_argument("--val-name", default=None, help="Optional experiment name for the extra best.pt validation pass.")
    parser.add_argument("--fliplr", type=float, help="Horizontal flip probability. Example: 0.0")
    parser.add_argument("--flipud", type=float, help="Vertical flip probability. Example: 0.0")
    parser.add_argument("--degrees", type=float, help="Rotation range in degrees.")
    parser.add_argument("--shear", type=float, help="Shear range in degrees.")
    parser.add_argument("--perspective", type=float, help="Perspective transform strength.")
    parser.add_argument("--translate", type=float, help="Translation fraction.")
    parser.add_argument("--scale", type=float, help="Scale gain.")
    parser.add_argument("--mosaic", type=float, help="Mosaic augmentation probability.")
    parser.add_argument("--close-mosaic", dest="close_mosaic", type=int, help="Disable mosaic in the last N epochs.")
    parser.add_argument("--mixup", type=float, help="MixUp augmentation probability.")
    parser.add_argument("--cutmix", type=float, help="CutMix augmentation probability.")
    parser.add_argument("--copy-paste", dest="copy_paste", type=float, help="Copy-paste augmentation probability.")
    parser.add_argument("--hsv-h", dest="hsv_h", type=float, help="HSV hue augmentation fraction.")
    parser.add_argument("--hsv-s", dest="hsv_s", type=float, help="HSV saturation augmentation fraction.")
    parser.add_argument("--hsv-v", dest="hsv_v", type=float, help="HSV brightness augmentation fraction.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    model = YOLO(args.model)
    train_kwargs = {
        "data": args.data,
        "epochs": args.epochs,
        "imgsz": args.imgsz,
        "batch": args.batch,
        "workers": args.workers,
        "project": args.project,
        "name": args.name,
        "resume": args.resume,
    }
    if args.device is not None:
        train_kwargs["device"] = args.device

    optional_train_args = (
        "fliplr",
        "flipud",
        "degrees",
        "shear",
        "perspective",
        "translate",
        "scale",
        "mosaic",
        "close_mosaic",
        "mixup",
        "cutmix",
        "copy_paste",
        "hsv_h",
        "hsv_s",
        "hsv_v",
    )
    for key in optional_train_args:
        value = getattr(args, key)
        if value is not None:
            train_kwargs[key] = value

    model.train(**train_kwargs)

    save_dir = getattr(getattr(model, "trainer", None), "save_dir", None)
    resolved_save_dir = Path(save_dir).resolve() if save_dir else None
    if resolved_save_dir:
        print(f"Training outputs: {resolved_save_dir}")
        if args.save_dir_file:
            save_dir_file = Path(args.save_dir_file).resolve()
            save_dir_file.parent.mkdir(parents=True, exist_ok=True)
            save_dir_file.write_text(str(resolved_save_dir), encoding="utf-8")

    if not args.skip_val:
        if resolved_save_dir and (resolved_save_dir / "weights" / "best.pt").is_file():
            val_model = YOLO(str((resolved_save_dir / "weights" / "best.pt").resolve()))
        else:
            val_model = YOLO(args.model)

        val_kwargs = {
            "data": args.data,
            "imgsz": args.imgsz,
            "exist_ok": True,
        }
        if args.device is not None:
            val_kwargs["device"] = args.device
        if args.val_project is not None:
            val_kwargs["project"] = args.val_project
        elif resolved_save_dir:
            val_kwargs["project"] = str((resolved_save_dir / "validation").resolve())
        if args.val_name is not None:
            val_kwargs["name"] = args.val_name
        elif resolved_save_dir:
            val_kwargs["name"] = "best_pt"

        metrics = val_model.val(**val_kwargs)
        print(f"mAP50: {metrics.box.map50:.6f}")
        print(f"mAP50-95: {metrics.box.map:.6f}")


if __name__ == "__main__":
    main()
