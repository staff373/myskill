---
name: maixcam-yolo-export
description: Convert annotated YOLO detection datasets into MaixCAM-ready YOLO model packages. Use when Codex needs to take a labeled dataset through the local Ultralytics training/export workflow and the Ubuntu-22.04 WSL MaixCAM TPU-MLIR converter, producing best.pt/best.onnx plus MaixPy .mud and .cvimodel files for MaixCAM or MaixCAM-Pro deployment.
---

# MaixCAM YOLO Export

## Outcome

Drive the work to deployable MaixCAM artifacts, not just a trained YOLO checkpoint.
The final package must contain:

- `*_int8.cvimodel`
- `*_int8.mud`
- `*.labels.txt`
- training results such as `best.pt`, `results.csv`, and validation images
- conversion logs or enough command history to reproduce the conversion

## Local Toolchain

Prefer the user's existing local tools before creating new training or conversion code.

- Windows YOLO project: `E:\School competition\assets\yolo`
- Reusable Windows scripts: `E:\School competition\assets\yolo\scripts`
- Example converted project: `E:\competition_version1\competition\signs_320_e150_gpu_nomosaic`
- WSL distro for MaixCAM conversion: `Ubuntu-22.04`
- WSL converter command: `maixcam-yolo-convert`
- WSL converter source: `E:\competition_version1\competition\signs_320_e150_gpu_nomosaic\wsl_maixcam_yolo_converter`
- Existing MaixCAM runtime project: `E:\competition_version1\competition\stm32F407VET6\modular\vision_maixcam`

Read `references/local-toolchain.md` before changing commands or paths.

## Workflow

1. Inspect the dataset layout and labels.
2. Ensure every image has a same-stem YOLO `.txt` label file, including empty labels for negative images.
3. Split to `images/train`, `images/val`, `labels/train`, `labels/val`.
4. Generate `data.yaml` from the class list.
5. Train with the local Ultralytics wrapper.
6. Validate predictions from `best.pt` before exporting.
7. Export static-shape ONNX at the MaixCAM input size, usually `320`, with ONNX opset 19.
8. Preflight the ONNX in the WSL converter venv with `onnxruntime` before conversion.
9. Prepare a representative `calib200` image directory.
10. Run `maixcam-yolo-convert` in WSL to produce `.cvimodel` and `.mud`.
11. Check that the `.mud` references the generated `.cvimodel` and that label order matches training.
12. Copy or rename artifacts to match the MaixCAM runtime, or patch the runtime model filenames deliberately.

Read `references/dataset-to-maixcam-workflow.md` for command examples.

## Important Defaults

- Use `imgsz=320` for the current MaixCAM sign-recognition workflow unless the user asks otherwise.
- Use `model-type yolo11` when starting from `yolo11n.pt` or local YOLO11 training.
- Export ONNX with `opset=19`. The local WSL converter venv uses `onnxruntime 1.16.x`, which rejects opset 20 models with a misleading `model_transform.py` `UnboundLocalError: session` failure.
- Keep `fliplr=0.0` for left/right/uturn style classes; horizontal flips can corrupt labels.
- Keep the label file order identical to `data.yaml` `names`.
- Use representative calibration images from the target camera and lighting, not random internet images.
- Prefer `calib200` with 200 images; use fewer only when the dataset is small and record that limitation.
- For MaixCAM and MaixCAM-Pro, the expected converter output is `.cvimodel + .mud`.
- Treat training and WSL conversion as long-running commands. Do not rely on default shell timeouts; use generous multi-hour `timeout_ms` values for the first real run, or launch a background process and poll durable outputs.
- Do not pre-create the intended Ultralytics `--project/--name` directory before training. If it exists, Ultralytics auto-increments to `name2`; always use the actual `Training outputs` path or `args.yaml`.
- Run WSL conversion in the foreground when validating a new export. Background `Start-Process wsl.exe` can hide converter output and leave only WSL warning noise.
- Do not treat the older local `best.kmodel` flow as the MaixCAM target unless the user explicitly asks for K230/KModel.

## Long-Running Commands

When running through Codex shell tools, set explicit timeouts:

- Dataset prep, YAML writing, ONNX export, and artifact checks: use `timeout_ms=1800000` by default.
- Full GPU training: use `timeout_ms=28800000` by default, even when the expected runtime is only 1-2 hours.
- CPU training, very large datasets, or 150+ epoch jobs with uncertain speed: use `timeout_ms=43200000` or higher.
- WSL `maixcam-yolo-convert`: use `timeout_ms=28800000` by default for full calibration and TPU-MLIR compilation.

The local training launch path is already validated, so do not run a real training job first with a short one-hour or two-hour timeout just to test startup. If runtime is still uncertain, start training as a background process with redirected logs, then poll `results.csv`, `weights/best.pt`, `weights/last.pt`, and process status every 30-120 seconds. Keep the first WSL conversion foreground with a long timeout unless converter behavior is already known, because foreground output exposes TPU-MLIR errors directly.

## Runtime Contract

The current runtime loads `nn.YOLO11` and expects these model names unless edited:

- `signs_yolo11_320_maixcam_int8.mud`
- `signs_yolo11_320_maixcam.labels.txt`

Read `references/runtime-contract.md` before deploying into the MaixCAM app.

Training, export, and conversion alone do not update `PROJECT.md`. When a generated artifact is actually deployed and changes the active model filename, labels, input shape, runtime API, or verification path, complete that deployment through `maixcam-vision-competition` and incrementally backfill only the affected map facts.

## Skill Scripts

Use these helper scripts only for the gaps around the existing toolchain:

- `scripts/prepare_calib_images.py`: copy representative images into `calib200`.
- `scripts/export_yolo_onnx.py`: export `best.pt` to static ONNX through Ultralytics, defaulting to opset 19.
- `scripts/write_maixcam_convert_sh.py`: generate a project-local WSL conversion shell script.
- `scripts/check_maixcam_artifacts.py`: validate `.mud`, `.cvimodel`, and label consistency.

Do not replace the user's existing training scripts unless they are missing a required capability.
