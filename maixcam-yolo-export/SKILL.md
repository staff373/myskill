---
name: maixcam-yolo-export
description: Convert annotated YOLO detection datasets into MaixCAM-ready YOLO model packages. Use when Codex needs to take a labeled dataset through the local Ultralytics training/export workflow and WSL converters, producing best.pt/best.onnx plus MaixPy .mud/.cvimodel files for MaixCAM or MaixCAM-Pro and .mud/.axmodel files for MaixCAM2 deployment.
---

## Codex Compatibility Adapter

This skill was imported from a Codex installation and has been adapted for Codex.

- Treat references to "Codex" as references to the active Codex agent when they describe agent behavior, unless the user explicitly asks for Codex CLI files, commands, or plugins.
- When instructions mention Codex-only tools such as `web.run`, `image_gen`, `spawn_agent`, `wait_agent`, `functions.*`, `multi_tool_use`, or `apply_patch`, use the closest Codex capability available in the current session: `WebSearch`/`WebFetch`, `Read`, `Edit`/`Write`, `Bash`, `Task`/agents, MCP/plugin tools, or local CLI scripts.
- Resolve bundled files relative to this imported skill directory under `C:\Users\1\.Codex\skills`.
- If the original skill depends on a Codex plugin runtime that is not installed in Codex, prefer bundled scripts and standard local tools; if no equivalent exists, state the missing runtime clearly before using a fallback.
# MaixCAM YOLO Export

## Outcome

Drive the work to deployable MaixCAM artifacts, not just a trained YOLO checkpoint.
The final package must contain:

- MaixCAM / MaixCAM-Pro target: `*_int8.cvimodel` and `*_int8.mud`
- MaixCAM2 target: `target_yolo.mud`, `*_npu.axmodel`, and `*_vnpu.axmodel`
- `*.labels.txt`
- training results such as `best.pt`, `results.csv`, and validation images
- conversion logs or enough command history to reproduce the conversion

## Local Toolchain

Bundle the orchestration and lightweight dataset helpers inside this skill. Keep only the runtime dependencies external.

- Bundled dataset/training/export wrappers: `scripts\`
- Example converted project: `E:\competition_version1\competition\signs_320_e150_gpu_nomosaic`
- Existing local YOLO weights cache or checkpoint path if the user already has one
- WSL distro for MaixCAM conversion: `Ubuntu-22.04`
- WSL converter command: `maixcam-yolo-convert`
- WSL converter source: `E:\competition_version1\competition\signs_320_e150_gpu_nomosaic\wsl_maixcam_yolo_converter`
- WSL MaixCAM2 converter: Pulsar2, default binary `/opt/ax_pulsar2_6.0_lite_package/bin/pulsar2`
- MaixCAM2 hardware target: `AX620E`
- Existing MaixCAM runtime project: `E:\competition_version1\competition\stm32F407VET6\modular\vision_maixcam`

Read `references/local-toolchain.md` before changing commands or paths.

## Workflow

1. Inspect the raw dataset layout and class file.
2. Stage the raw dataset into a workdir so empty labels and split outputs do not mutate the user's source tree.
3. Ensure every image has a same-stem YOLO `.txt` label file, including empty labels for negative images.
4. Split to `images/train`, `images/val`, `labels/train`, `labels/val`.
5. Generate `data.yaml` from the class list.
6. Train with the bundled Ultralytics wrapper and write the resolved training output dir to disk.
   Or, when the user already has a good checkpoint, stage it into the workdir with `--existing-best-pt` and continue from export.
7. Validate `best.pt` into a workdir-local validation folder instead of polluting the caller's current directory.
8. Export static-shape ONNX at the MaixCAM input size, usually `320`, with ONNX opset 19.
9. Preflight the ONNX in the WSL converter venv with `onnxruntime` before conversion.
10. Prepare a representative `calib200` image directory.
11. For MaixCAM / MaixCAM-Pro, run `maixcam-yolo-convert` in WSL to produce `.cvimodel` and `.mud`.
12. For MaixCAM2, run the bundled Pulsar2 AX620E flow to extract YOLO head outputs, simplify ONNX, create `images.tar`, compile NPU/VNPU `.axmodel` files, and write `target_yolo.mud`.
13. Check that every `.mud` references the generated model file names and that label order matches training.
14. Copy or rename artifacts to match the MaixPy runtime, or patch the runtime model filenames deliberately.

Read `references/dataset-to-maixcam-workflow.md` for command examples.

## Important Defaults

- Use `imgsz=320` for the current MaixCAM sign-recognition workflow unless the user asks otherwise.
- Use `model-type yolo11` when starting from `yolo11n.pt` or local YOLO11 training.
- Export ONNX with `opset=19`. The local WSL converter venv uses `onnxruntime 1.16.x`, which rejects opset 20 models with a misleading `model_transform.py` `UnboundLocalError: session` failure.
- Keep `fliplr=0.0` for left/right/uturn style classes; horizontal flips can corrupt labels.
- Keep the label file order identical to `data.yaml` `names`.
- Keep the export `model-name` short enough that `<workdir>\runs\train\<model-name>\maixcam_export\workspace\<model-name>` does not become a very long path. TPU-MLIR output generation gets brittle on long workspace paths.
- Use representative calibration images from the target camera and lighting, not random internet images.
- Prefer `calib200` with 200 images; use fewer only when the dataset is small and record that limitation.
- For MaixCAM and MaixCAM-Pro, the expected converter output is `.cvimodel + .mud`.
- For MaixCAM2, the expected converter output is `.axmodel + .mud`: `*_npu.axmodel`, `*_vnpu.axmodel`, `target_yolo.mud`, and `*.labels.txt`.
- For MaixCAM2 YOLO11 exports, infer the three YOLO head output tensors from the ONNX `Concat` nodes when possible. If inference is ambiguous, pass explicit `--maixcam2-output-names` or `--output-names`.
- Treat training and WSL conversion as long-running commands. Do not rely on default shell timeouts; use generous multi-hour `timeout_ms` values for the first real run, or launch a background process and poll durable outputs.
- Do not pre-create the intended Ultralytics `--project/--name` directory before training. If it exists, Ultralytics auto-increments to `name2`; always use the actual `Training outputs` path or `args.yaml`.
- Run WSL conversion in the foreground when validating a new export. Background `Start-Process wsl.exe` can hide converter output and leave only WSL warning noise.
- Prefer subprocess list arguments inside bundled Python scripts over PowerShell string composition. This avoids path-with-spaces failures and brittle quote escaping when calling `wsl.exe`.
- Do not use obviously undertrained checkpoints for MaixCAM converter smoke tests. TPU-MLIR `model_deploy.py` can fail its output-compare stage on poor checkpoints even when the orchestration is correct.
- Do not treat the older local `best.kmodel` flow as the MaixCAM target unless the user explicitly asks for K230/KModel.

## Long-Running Commands

When running through Codex shell tools, set explicit timeouts:

- Dataset prep, YAML writing, ONNX export, and artifact checks: use `timeout_ms=1800000` by default.
- Full GPU training: use `timeout_ms=28800000` by default, even when the expected runtime is only 1-2 hours.
- CPU training, very large datasets, or 150+ epoch jobs with uncertain speed: use `timeout_ms=43200000` or higher.
- WSL `maixcam-yolo-convert`: use `timeout_ms=28800000` by default for full calibration and TPU-MLIR compilation.
- WSL MaixCAM2 Pulsar2 conversion: use `timeout_ms=28800000` by default for ONNX extraction, simplification, calibration tar creation, NPU compilation, and VNPU compilation.

The local training launch path is already validated, so do not run a real training job first with a short one-hour or two-hour timeout just to test startup. If runtime is still uncertain, start training as a background process with redirected logs, then poll `results.csv`, `weights/best.pt`, `weights/last.pt`, and process status every 30-120 seconds. Keep the first WSL conversion foreground with a long timeout unless converter behavior is already known, because foreground output exposes TPU-MLIR errors directly.

## Runtime Contract

The current runtime loads `nn.YOLO11` and expects these model names unless edited:

- `signs_yolo11_320_maixcam_int8.mud`
- `signs_yolo11_320_maixcam.labels.txt`

For MaixCAM2, MaixPy loads an `axmodel` descriptor. The adapted single-vision-module runtime expects:

- `target_yolo.mud`
- `<model-name>_npu.axmodel`
- `<model-name>_vnpu.axmodel`
- `<model-name>.labels.txt`

The MaixCAM2 `.mud` must use `[basic] type = axmodel`, `model_npu`, and `model_vnpu`.

Read `references/runtime-contract.md` before deploying into the MaixCAM app.

## Skill Scripts

Prefer the bundled orchestration script first. Fall back to individual helper scripts only when the user wants to stop at a specific stage.

- `scripts/run_maixcam_yolo_export.py`: end-to-end raw-dataset to MaixCAM pipeline using bundled wrappers plus external train/WSL runtimes. Use `--targets both` to produce MaixCAM-Pro `.cvimodel` and MaixCAM2 `.axmodel` artifacts from the same `best.onnx`.
- `scripts/create_empty_labels.py`: create empty labels for missing negative-image annotations.
- `scripts/split_yolo_dataset.py`: split a raw dataset into Ultralytics `train/val` layout.
- `scripts/write_data_yaml.py`: write `data.yaml` without depending on external helper folders.
- `scripts/train_yolo.py`: bundled training wrapper that keeps validation outputs inside the workdir.
- `scripts/preflight_onnx_wsl.py`: verify ONNX opset, inputs, and outputs in the same WSL venv used by TPU-MLIR.
- `scripts/prepare_calib_images.py`: copy representative images into `calib200`.
- `scripts/export_yolo_onnx.py`: export `best.pt` to static ONNX through Ultralytics, defaulting to opset 19.
- `scripts/write_maixcam_convert_sh.py`: generate a project-local WSL conversion shell script.
- `scripts/check_maixcam_artifacts.py`: validate `.mud`, `.cvimodel`, and label consistency.
- `scripts/run_maixcam2_axmodel_export.py`: convert an existing static YOLO ONNX to MaixCAM2 `target_yolo.mud`, `*_npu.axmodel`, `*_vnpu.axmodel`, and labels using WSL Pulsar2.
- `scripts/inspect_onnx_graph.py`: inspect ONNX inputs/outputs and infer the last three YOLO `Concat` output tensors.
- `scripts/extract_onnx_outputs.py`: extract a YOLO head subgraph by input and output tensor names.
- `scripts/prepare_pulsar2_calib_tar.py`: build the Pulsar2 `tmp_images/images.tar` calibration archive.
- `scripts/write_maixcam2_mud.py`: write MaixCAM2 `axmodel` `.mud` and labels copy.
- `scripts/check_maixcam2_artifacts.py`: validate MaixCAM2 `.mud`, `.axmodel`, and label consistency.

Do not assume `E:\School competition\assets\yolo\scripts` exists. The skill should remain usable when those external helper scripts are missing, moved, or stale.

