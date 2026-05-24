# Dataset To MaixCAM Workflow

## 1. Dataset Shape

For raw labeled data, expect:

```text
datasets\
  images\
    0001.jpg
    0002.jpg
  labels\
    0001.txt
    0002.txt
  classes.txt
```

For Ultralytics training, produce:

```text
yolo_dataset\
  images\
    train\
    val\
  labels\
    train\
    val\
  data.yaml
```

Each label line must be YOLO detect format:

```text
class_id x_center y_center width height
```

Coordinates are normalized floats. `class_id` is zero-based and must match `classes.txt` order.

## 2. Preferred End-to-End Entry Point

Prefer the bundled orchestration script for normal use:

```powershell
python 'C:\Users\1\.agents\skills\maixcam-yolo-export\scripts\run_maixcam_yolo_export.py' `
  --dataset-root 'E:\my_dataset' `
  --workdir 'E:\my_export_project' `
  --model 'E:\models\yolo11n.pt' `
  --model-name 'my_yolo11_320_maixcam' `
  --train-python 'E:\Anaconda\envs\yolov11\python.exe' `
  --epochs 150 `
  --imgsz 320 `
  --batch 16 `
  --device 0 `
  --overwrite
```

The script stages the raw dataset, creates empty labels, splits train/val, writes `data.yaml`, trains, exports ONNX, performs the WSL preflight, builds `calib200`, runs `maixcam-yolo-convert`, and validates the final artifacts.

To produce both MaixCAM-Pro and MaixCAM2 artifacts from one training run and one `best.onnx`, add:

```powershell
  --targets both `
  --maixcam2-model-name 'my_yolo11_320_maixcam2'
```

The MaixCAM-Pro files are written under `maixcam_export`. The MaixCAM2 files are written under `maixcam2_export\out`.

If a good checkpoint already exists and retraining is unnecessary, skip training and continue from it:

```powershell
python 'C:\Users\1\.agents\skills\maixcam-yolo-export\scripts\run_maixcam_yolo_export.py' `
  --dataset-root 'E:\my_dataset' `
  --workdir 'E:\my_export_project' `
  --model 'yolo11n.pt' `
  --existing-best-pt 'E:\some_previous_run\weights\best.pt' `
  --model-name 'my_yolo11_320_maixcam' `
  --train-python 'E:\Anaconda\envs\yolov11\python.exe' `
  --overwrite
```

## 3. Manual Dataset Prep

Use the individual bundled helpers only when you want to stop mid-pipeline or inspect intermediate outputs.

Create empty labels:

```powershell
python 'C:\Users\1\.agents\skills\maixcam-yolo-export\scripts\create_empty_labels.py' `
  --images 'E:\my_dataset\images' `
  --labels 'E:\my_dataset\labels'
```

Split train/val:

```powershell
python 'C:\Users\1\.agents\skills\maixcam-yolo-export\scripts\split_yolo_dataset.py' `
  --images 'E:\my_dataset\images' `
  --labels 'E:\my_dataset\labels' `
  --output 'E:\my_export_project\yolo_dataset' `
  --train-ratio 0.9 `
  --overwrite
```

Write `data.yaml`:

```powershell
python 'C:\Users\1\.agents\skills\maixcam-yolo-export\scripts\write_data_yaml.py' `
  --dataset-root 'E:\my_export_project\yolo_dataset' `
  --classes-file 'E:\my_dataset\classes.txt'
```

## 4. Train

Use YOLO11 for the current MaixCAM sign workflow:

```powershell
python 'C:\Users\1\.agents\skills\maixcam-yolo-export\scripts\train_yolo.py' `
  --model 'E:\models\yolo11n.pt' `
  --data 'E:\my_export_project\yolo_dataset\data.yaml' `
  --epochs 150 `
  --imgsz 320 `
  --batch 16 `
  --workers 0 `
  --device 0 `
  --project 'E:\my_export_project\runs\train' `
  --name 'my_yolo11_320' `
  --save-dir-file 'E:\my_export_project\train_output_dir.txt' `
  --val-project 'E:\my_export_project\validation' `
  --val-name 'best_pt' `
  --fliplr 0.0 `
  --close-mosaic 10
```

If CUDA is unavailable, set `--device cpu` and reduce batch size.

When executing training through Codex shell tools, do not use the default timeout. The local training launch path is already validated, so for a real foreground training run use `timeout_ms=28800000` by default, even if the expected runtime is only 1-2 hours. Use `43200000` or higher for CPU training, very large datasets, or 150+ epoch jobs with uncertain speed. Do not start a real training job with a short one-hour or two-hour timeout just to test startup. If the runtime is still uncertain, launch training as a background process with stdout/stderr redirected outside the intended Ultralytics run directory, then poll process status plus `results.csv` and `weights/best.pt`.

Do not pre-create the exact `--project\--name` output directory for logs before running training. If the directory exists, Ultralytics will auto-increment the run name, for example from `my_yolo11_320` to `my_yolo11_3202`. Keep logs outside the intended run directory, or read the actual output path from `Training outputs:` or the generated `args.yaml`.

## 5. Validate Before Conversion

At minimum, inspect the bundled validation metrics and validation images under the training run directory. For extra manual checks, run prediction with `best.pt` on a few images that resemble the real MaixCAM scene.

Do not convert a model that fails obvious class order, left/right, or confidence checks.

## 6. Export ONNX

Use this skill's ONNX helper when `best.onnx` is missing:

```powershell
python 'C:\Users\1\.agents\skills\maixcam-yolo-export\scripts\export_yolo_onnx.py' `
  --model 'E:\my_export_project\runs\train\my_yolo11_320\weights\best.pt' `
  --imgsz 320 `
  --opset 19 `
  --simplify
```

Expected output:

```text
best.onnx
```

Keep the ONNX input static. The local WSL converter rejects dynamic input sizes. Keep ONNX opset at 19 because the installed converter environment uses `onnxruntime 1.16.x`; Ultralytics may otherwise export opset 20, which fails during `model_transform.py` with a misleading `UnboundLocalError: local variable 'session' referenced before assignment`.

Preflight the exported ONNX from WSL before running the full converter:

```powershell
python 'C:\Users\1\.agents\skills\maixcam-yolo-export\scripts\preflight_onnx_wsl.py' `
  --onnx 'E:\my_export_project\runs\train\my_yolo11_320\weights\best.onnx'
```

If this preflight reports opset 20 or `ONNXRuntimeError` about unsupported opsets, re-export with `--opset 19` before conversion.

## 7. Prepare Calibration Images

Use representative images from the same camera angle and lighting:

```powershell
python 'C:\Users\1\.agents\skills\maixcam-yolo-export\scripts\prepare_calib_images.py' `
  --dataset-root 'E:\my_export_project\yolo_dataset' `
  --output 'E:\my_export_project\runs\train\my_yolo11_320\calib200' `
  --count 200 `
  --overwrite
```

If there are fewer than 200 usable images, record the smaller count in the final notes.

Do not treat a 1-epoch or otherwise obviously undertrained checkpoint as a reliable MaixCAM conversion smoke test. The TPU-MLIR `model_deploy.py` compare step may fail on poor checkpoints even when the pipeline wiring is correct.

## 8. Convert In WSL

Create a project-local MaixCAM / MaixCAM-Pro conversion script:

```powershell
python 'C:\Users\1\.agents\skills\maixcam-yolo-export\scripts\write_maixcam_convert_sh.py' `
  --onnx 'E:\my_export_project\runs\train\my_yolo11_320\weights\best.onnx' `
  --outdir 'E:\my_export_project\runs\train\my_yolo11_320\maixcam_export' `
  --model-name 'my_yolo11_320_maixcam' `
  --model-type yolo11 `
  --calib-dir 'E:\my_export_project\runs\train\my_yolo11_320\calib200' `
  --labels-file 'E:\my_dataset\classes.txt' `
  --output 'E:\my_export_project\runs\train\my_yolo11_320\convert_with_wsl.sh'
```

Run it:

```powershell
wsl.exe -d Ubuntu-22.04 -- bash -lc "bash '/mnt/e/my_export_project/runs/train/my_yolo11_320/convert_with_wsl.sh'"
```

Run the first conversion in the foreground with `timeout_ms=28800000` so the real TPU-MLIR error is visible and long calibration/compilation does not get cut off. Avoid relying on `Start-Process wsl.exe` for first-pass conversion debugging; it may exit quickly with only WSL warning text in redirected logs.

## 9. Check Artifacts

```powershell
python 'C:\Users\1\.agents\skills\maixcam-yolo-export\scripts\check_maixcam_artifacts.py' `
  --export-dir 'E:\my_export_project\runs\train\my_yolo11_320\maixcam_export' `
  --model-name 'my_yolo11_320_maixcam' `
  --model-type yolo11 `
  --labels-file 'E:\my_dataset\classes.txt'
```

The check must pass before deploying to the MaixCAM app.

## 10. Convert For MaixCAM2

MaixCAM2 uses Pulsar2 and produces AXModel files, not CVIModel files.

Use the bundled wrapper after `best.onnx` and `calib200` exist:

```powershell
python 'C:\Users\1\.agents\skills\maixcam-yolo-export\scripts\run_maixcam2_axmodel_export.py' `
  --onnx 'E:\my_export_project\runs\train\my_yolo11_320\weights\best.onnx' `
  --export-dir 'E:\my_export_project\runs\train\my_yolo11_320\maixcam2_export' `
  --model-name 'my_yolo11_320_maixcam2' `
  --model-type yolo11 `
  --calib-dir 'E:\my_export_project\runs\train\my_yolo11_320\calib200' `
  --labels-file 'E:\my_export_project\dataset_prepared\classes.txt' `
  --calib-count 200 `
  --overwrite
```

Expected output:

```text
maixcam2_export\out\target_yolo.mud
maixcam2_export\out\my_yolo11_320_maixcam2_npu.axmodel
maixcam2_export\out\my_yolo11_320_maixcam2_vnpu.axmodel
maixcam2_export\out\my_yolo11_320_maixcam2.labels.txt
```

If the wrapper cannot infer YOLO head outputs, inspect the ONNX:

```powershell
python 'C:\Users\1\.agents\skills\maixcam-yolo-export\scripts\inspect_onnx_graph.py' `
  'E:\my_export_project\runs\train\my_yolo11_320\weights\best.onnx'
```

Then rerun with explicit comma-separated tensors:

```powershell
python 'C:\Users\1\.agents\skills\maixcam-yolo-export\scripts\run_maixcam2_axmodel_export.py' `
  --onnx 'E:\my_export_project\runs\train\my_yolo11_320\weights\best.onnx' `
  --export-dir 'E:\my_export_project\runs\train\my_yolo11_320\maixcam2_export' `
  --model-name 'my_yolo11_320_maixcam2' `
  --model-type yolo11 `
  --calib-dir 'E:\my_export_project\runs\train\my_yolo11_320\calib200' `
  --labels-file 'E:\my_export_project\dataset_prepared\classes.txt' `
  --output-names '/model.23/Concat_output_0,/model.23/Concat_1_output_0,/model.23/Concat_2_output_0' `
  --overwrite
```
