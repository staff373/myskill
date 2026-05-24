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
    parser = argparse.ArgumentParser(description="Run the bundled end-to-end YOLO to MaixCAM export pipeline.")
    parser.add_argument("--dataset-root", type=Path, required=True, help="Raw dataset root with images/, labels/, classes.txt.")
    parser.add_argument("--workdir", type=Path, required=True, help="Working directory for staging, training, and conversion outputs.")
    parser.add_argument("--model", required=True, help="Training bootstrap model, for example yolo11n.pt or a local .pt path.")
    parser.add_argument("--model-name", required=True, help="Base model name used for the MaixCAM export artifacts.")
    parser.add_argument("--existing-best-pt", type=Path, default=None, help="Optional existing best.pt. If set, skip training and start from this checkpoint.")
    parser.add_argument("--classes-file", type=Path, default=None, help="Optional class list. Default: <dataset-root>/classes.txt")
    parser.add_argument("--images-dir-name", default="images", help="Image directory name under dataset root. Default: images")
    parser.add_argument("--labels-dir-name", default="labels", help="Label directory name under dataset root. Default: labels")
    parser.add_argument("--train-python", type=Path, default=None, help="Python executable with ultralytics installed.")
    parser.add_argument("--conda-env", default="yolov11", help="Fallback conda env to resolve if --train-python is omitted.")
    parser.add_argument("--epochs", type=int, default=150, help="Training epochs. Default: 150")
    parser.add_argument("--imgsz", type=int, default=320, help="Training and export image size. Default: 320")
    parser.add_argument("--batch", type=int, default=16, help="Batch size. Default: 16")
    parser.add_argument("--workers", type=int, default=0, help="Data loader workers. Default: 0")
    parser.add_argument("--device", default="0", help="Training/export device. Default: 0")
    parser.add_argument("--train-ratio", type=float, default=0.9, help="Train split ratio. Default: 0.9")
    parser.add_argument("--seed", type=int, default=42, help="Shuffle seed. Default: 42")
    parser.add_argument("--fliplr", type=float, default=0.0, help="Horizontal flip probability. Default: 0.0")
    parser.add_argument("--close-mosaic", type=int, default=10, help="Disable mosaic in the last N epochs. Default: 10")
    parser.add_argument("--model-type", choices=("yolo11", "yolov8", "yolov5"), default="yolo11")
    parser.add_argument("--targets", choices=("maixcam-pro", "maixcam2", "both"), default="maixcam-pro", help="Conversion target. Default: maixcam-pro")
    parser.add_argument("--maixcam2-model-name", default=None, help="Optional MaixCAM2 base model name. Default: derive from --model-name.")
    parser.add_argument("--maixcam2-output-names", default="", help="Optional comma-separated ONNX YOLO head output names for Pulsar2.")
    parser.add_argument("--maixcam2-pulsar2", default="/opt/ax_pulsar2_6.0_lite_package/bin/pulsar2", help="Pulsar2 path inside WSL.")
    parser.add_argument("--maixcam2-target-hardware", default="AX620E", help="Pulsar2 target hardware. Default: AX620E")
    parser.add_argument("--wsl-distro", default="Ubuntu-22.04", help="WSL distro name. Default: Ubuntu-22.04")
    parser.add_argument("--calib-count", type=int, default=200, help="Calibration image count. Default: 200")
    parser.add_argument("--overwrite", action="store_true", help="Rebuild the workdir if it already exists.")
    return parser.parse_args()


def print_cmd(cmd: list[str], cwd: Path | None = None) -> None:
    rendered = subprocess.list2cmdline(cmd) if sys.platform.startswith("win") else " ".join(shlex.quote(part) for part in cmd)
    if cwd is not None:
        print(f"[cwd] {cwd}", flush=True)
    print(f"[cmd] {rendered}", flush=True)


def run(cmd: list[str], cwd: Path | None = None) -> None:
    print_cmd(cmd, cwd)
    subprocess.run(cmd, cwd=str(cwd) if cwd else None, check=True)


def maybe_resolve_train_python(args: argparse.Namespace) -> list[str]:
    if args.train_python is not None:
        python_path = args.train_python.resolve()
        if not python_path.is_file():
            raise SystemExit(f"Train python not found: {python_path}")
        return [str(python_path)]

    current = Path(sys.executable).resolve()
    conda_root = None
    if current.parent.name == "envs":
        conda_root = current.parents[2]
    elif current.parent.parent.name == "envs":
        conda_root = current.parents[2]
    elif current.parent.name:
        sibling = current.parent / "envs" / args.conda_env / "python.exe"
        if sibling.is_file():
            return [str(sibling)]
    if conda_root is not None:
        candidate = conda_root / "envs" / args.conda_env / "python.exe"
        if candidate.is_file():
            return [str(candidate)]

    conda_exe = shutil.which("conda")
    if conda_exe:
        return [conda_exe, "run", "-n", args.conda_env, "python"]

    raise SystemExit("Unable to resolve a training Python. Pass --train-python explicitly.")


def to_wsl_path(path: Path) -> str:
    resolved = path.resolve()
    drive = resolved.drive.rstrip(":").lower()
    tail = str(resolved).replace("\\", "/").split(":", 1)[1].lstrip("/")
    return f"/mnt/{drive}/{tail}"


def stage_raw_dataset(args: argparse.Namespace, stage_root: Path) -> Path:
    raw_images = (args.dataset_root / args.images_dir_name).resolve()
    raw_labels = (args.dataset_root / args.labels_dir_name).resolve()
    classes_file = args.classes_file.resolve() if args.classes_file else (args.dataset_root / "classes.txt").resolve()

    if not raw_images.is_dir():
        raise SystemExit(f"Images directory not found: {raw_images}")
    if not raw_labels.is_dir():
        raise SystemExit(f"Labels directory not found: {raw_labels}")
    if not classes_file.is_file():
        raise SystemExit(f"Classes file not found: {classes_file}")

    if stage_root.exists():
        shutil.rmtree(stage_root)
    (stage_root / "images").mkdir(parents=True, exist_ok=True)
    (stage_root / "labels").mkdir(parents=True, exist_ok=True)

    for image_path in raw_images.iterdir():
        if image_path.is_file():
            shutil.copy2(image_path, stage_root / "images" / image_path.name)
    for label_path in raw_labels.iterdir():
        if label_path.is_file() and label_path.suffix.lower() == ".txt":
            shutil.copy2(label_path, stage_root / "labels" / label_path.name)
    shutil.copy2(classes_file, stage_root / "classes.txt")
    return stage_root


def load_actual_run_dir(save_dir_file: Path, fallback_run_dir: Path) -> Path:
    if save_dir_file.is_file():
        text = save_dir_file.read_text(encoding="utf-8").strip()
        if text:
            return Path(text).resolve()
    return fallback_run_dir.resolve()


def check_projected_converter_path(workdir: Path, model_name: str) -> None:
    projected = workdir / "runs" / "train" / model_name / "maixcam_export" / "workspace" / model_name
    projected_len = len(str(projected))
    if projected_len > 180:
        raise SystemExit(
            "Projected converter workspace path is too long for reliable TPU-MLIR output generation.\n"
            f"Path length: {projected_len}\n"
            f"Projected path: {projected}\n"
            "Use a shorter --model-name or a shallower --workdir."
        )


def derive_maixcam2_model_name(model_name: str) -> str:
    if model_name.endswith("_maixcam"):
        return model_name[: -len("_maixcam")] + "_maixcam2"
    if model_name.endswith("_maixcam_pro"):
        return model_name[: -len("_maixcam_pro")] + "_maixcam2"
    return model_name + "_maixcam2"


def main() -> None:
    args = parse_args()
    dataset_root = args.dataset_root.resolve()
    workdir = args.workdir.resolve()
    model_arg = args.model
    model_candidate = Path(args.model)
    if model_candidate.exists():
        model_arg = str(model_candidate.resolve())
    if workdir.exists():
        if not args.overwrite:
            raise SystemExit(f"Workdir already exists: {workdir}\nPass --overwrite to rebuild it.")
        shutil.rmtree(workdir)
    workdir.mkdir(parents=True, exist_ok=True)
    check_projected_converter_path(workdir, args.model_name)

    stage_root = stage_raw_dataset(args, workdir / "dataset_prepared")
    train_launcher = maybe_resolve_train_python(args)
    yolo_dataset_root = workdir / "yolo_dataset"
    runs_root = workdir / "runs" / "train"
    expected_run_dir = runs_root / args.model_name
    save_dir_file = workdir / "train_output_dir.txt"
    validation_root = workdir / "validation"

    run([sys.executable, str(SCRIPT_DIR / "create_empty_labels.py"), "--images", str(stage_root / "images"), "--labels", str(stage_root / "labels")])
    run(
        [
            sys.executable,
            str(SCRIPT_DIR / "split_yolo_dataset.py"),
            "--images",
            str(stage_root / "images"),
            "--labels",
            str(stage_root / "labels"),
            "--output",
            str(yolo_dataset_root),
            "--train-ratio",
            str(args.train_ratio),
            "--seed",
            str(args.seed),
            "--overwrite",
        ]
    )
    run(
        [
            sys.executable,
            str(SCRIPT_DIR / "write_data_yaml.py"),
            "--dataset-root",
            str(yolo_dataset_root),
            "--classes-file",
            str(stage_root / "classes.txt"),
        ]
    )

    if args.existing_best_pt is not None:
        source_best_pt = args.existing_best_pt.resolve()
        if not source_best_pt.is_file():
            raise SystemExit(f"Existing best.pt not found: {source_best_pt}")
        actual_run_dir = expected_run_dir.resolve()
        weights_dir = actual_run_dir / "weights"
        weights_dir.mkdir(parents=True, exist_ok=True)
        best_pt = weights_dir / "best.pt"
        shutil.copy2(source_best_pt, best_pt)
        save_dir_file.write_text(str(actual_run_dir), encoding="utf-8")
        print(f"Using existing best.pt: {source_best_pt}", flush=True)
    else:
        train_cmd = list(train_launcher) + [
            str(SCRIPT_DIR / "train_yolo.py"),
            "--model",
            model_arg,
            "--data",
            str(yolo_dataset_root / "data.yaml"),
            "--epochs",
            str(args.epochs),
            "--imgsz",
            str(args.imgsz),
            "--batch",
            str(args.batch),
            "--workers",
            str(args.workers),
            "--device",
            str(args.device),
            "--project",
            str(runs_root),
            "--name",
            args.model_name,
            "--save-dir-file",
            str(save_dir_file),
            "--val-project",
            str(validation_root),
            "--val-name",
            "best_pt",
            "--fliplr",
            str(args.fliplr),
            "--close-mosaic",
            str(args.close_mosaic),
        ]
        run(train_cmd)

        actual_run_dir = load_actual_run_dir(save_dir_file, expected_run_dir)
        best_pt = actual_run_dir / "weights" / "best.pt"
        if not best_pt.is_file():
            raise SystemExit(f"best.pt not found after training: {best_pt}")

    export_cmd = list(train_launcher) + [
        str(SCRIPT_DIR / "export_yolo_onnx.py"),
        "--model",
        str(best_pt),
        "--imgsz",
        str(args.imgsz),
        "--opset",
        "19",
    ]
    try:
        run(export_cmd + ["--simplify"])
    except subprocess.CalledProcessError:
        print("ONNX export with --simplify failed, retrying without simplification.", flush=True)
        run(export_cmd)

    best_onnx = actual_run_dir / "weights" / "best.onnx"
    if not best_onnx.is_file():
        raise SystemExit(f"best.onnx not found after export: {best_onnx}")

    calib_dir = actual_run_dir / "calib200"
    run(
        [
            sys.executable,
            str(SCRIPT_DIR / "prepare_calib_images.py"),
            "--dataset-root",
            str(yolo_dataset_root),
            "--output",
            str(calib_dir),
            "--count",
            str(args.calib_count),
            "--overwrite",
        ]
    )

    maixcam_export_dir = None
    maixcam2_export_dir = None
    if args.targets in ("maixcam-pro", "both"):
        run([sys.executable, str(SCRIPT_DIR / "preflight_onnx_wsl.py"), "--onnx", str(best_onnx), "--wsl-distro", args.wsl_distro])

        convert_script = actual_run_dir / "convert_with_wsl.sh"
        maixcam_export_dir = actual_run_dir / "maixcam_export"
        run(
            [
                sys.executable,
                str(SCRIPT_DIR / "write_maixcam_convert_sh.py"),
                "--onnx",
                str(best_onnx),
                "--outdir",
                str(maixcam_export_dir),
                "--model-name",
                args.model_name,
                "--model-type",
                args.model_type,
                "--calib-dir",
                str(calib_dir),
                "--labels-file",
                str(stage_root / "classes.txt"),
                "--test-input",
                str(calib_dir / "0001.jpg"),
                "--output",
                str(convert_script),
            ]
        )

        wsl_script = to_wsl_path(convert_script)
        run(["wsl.exe", "-d", args.wsl_distro, "--", "bash", "-lc", f"bash {shlex.quote(wsl_script)}"])

        run(
            [
                sys.executable,
                str(SCRIPT_DIR / "check_maixcam_artifacts.py"),
                "--export-dir",
                str(maixcam_export_dir),
                "--model-name",
                args.model_name,
                "--model-type",
                args.model_type,
                "--labels-file",
                str(stage_root / "classes.txt"),
            ]
        )

    if args.targets in ("maixcam2", "both"):
        maixcam2_model_name = args.maixcam2_model_name or derive_maixcam2_model_name(args.model_name)
        maixcam2_export_dir = actual_run_dir / "maixcam2_export"
        maixcam2_cmd = [
            sys.executable,
            str(SCRIPT_DIR / "run_maixcam2_axmodel_export.py"),
            "--onnx",
            str(best_onnx),
            "--export-dir",
            str(maixcam2_export_dir),
            "--model-name",
            maixcam2_model_name,
            "--model-type",
            args.model_type,
            "--calib-dir",
            str(calib_dir),
            "--labels-file",
            str(stage_root / "classes.txt"),
            "--calib-count",
            str(args.calib_count),
            "--wsl-distro",
            args.wsl_distro,
            "--pulsar2",
            args.maixcam2_pulsar2,
            "--target-hardware",
            args.maixcam2_target_hardware,
            "--overwrite",
        ]
        if args.maixcam2_output_names:
            maixcam2_cmd.extend(["--output-names", args.maixcam2_output_names])
        run(maixcam2_cmd)

    summary = {
        "dataset_root": str(dataset_root),
        "workdir": str(workdir),
        "actual_run_dir": str(actual_run_dir),
        "best_pt": str(best_pt),
        "best_onnx": str(best_onnx),
        "calib_dir": str(calib_dir),
        "targets": args.targets,
    }
    if maixcam_export_dir is not None:
        summary["maixcam_export_dir"] = str(maixcam_export_dir)
        summary["maixcam_mud"] = str(maixcam_export_dir / f"{args.model_name}_int8.mud")
        summary["maixcam_cvimodel"] = str(maixcam_export_dir / f"{args.model_name}_int8.cvimodel")
        summary["maixcam_labels"] = str(maixcam_export_dir / f"{args.model_name}.labels.txt")
    if maixcam2_export_dir is not None:
        maixcam2_model_name = args.maixcam2_model_name or derive_maixcam2_model_name(args.model_name)
        maixcam2_runtime_dir = maixcam2_export_dir / "out"
        summary["maixcam2_export_dir"] = str(maixcam2_export_dir)
        summary["maixcam2_runtime_dir"] = str(maixcam2_runtime_dir)
        summary["maixcam2_mud"] = str(maixcam2_runtime_dir / "target_yolo.mud")
        summary["maixcam2_npu_axmodel"] = str(maixcam2_runtime_dir / f"{maixcam2_model_name}_npu.axmodel")
        summary["maixcam2_vnpu_axmodel"] = str(maixcam2_runtime_dir / f"{maixcam2_model_name}_vnpu.axmodel")
        summary["maixcam2_labels"] = str(maixcam2_runtime_dir / f"{maixcam2_model_name}.labels.txt")
    summary_path = actual_run_dir / "maixcam_export_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Summary: {summary_path}")


if __name__ == "__main__":
    main()
