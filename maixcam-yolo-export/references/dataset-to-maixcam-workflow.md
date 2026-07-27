# Dataset To MaixCAM Workflow

## Contents

- [1. Dataset Shape](#1-dataset-shape)
- [2. Prepare Dataset](#2-prepare-dataset)
- [3. Train](#3-train)
- [4. Validate Before Conversion](#4-validate-before-conversion)
- [5. Export ONNX](#5-export-onnx)
- [6. Prepare Calibration Images](#6-prepare-calibration-images)
- [7. Convert In WSL](#7-convert-in-wsl)
- [8. Check Artifacts](#8-check-artifacts)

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

## 2. Prepare Dataset

From the YOLO project root:

```powershell
python 'scripts/(1)_create_empty_labels.py' `
  --images 'E:\School competition\assets\yolo\datasets\images' `
  --labels 'E:\School competition\assets\yolo\datasets\labels'
```

```powershell
python 'scripts/(2)_split_yolo_dataset.py' `
  --images 'E:\School competition\assets\yolo\datasets\images' `
  --labels 'E:\School competition\assets\yolo\datasets\labels' `
  --output 'E:\School competition\assets\yolo\datasets\yolo_dataset' `
  --train-ratio 0.9 `
  --overwrite
```

```powershell
python 'scripts/(3)_write_data_yaml.py' `
  --dataset-root 'E:\School competition\assets\yolo\datasets\yolo_dataset' `
  --classes-file 'E:\School competition\assets\yolo\datasets\classes.txt'
```

## 3. Train

Use YOLO11 for the current MaixCAM sign workflow:

```powershell
python 'scripts/(4)_train_yolo.py' `
  --model 'E:\School competition\assets\yolo\yolo11n.pt' `
  --data 'E:\School competition\assets\yolo\datasets\yolo_dataset\data.yaml' `
  --epochs 150 `
  --imgsz 320 `
  --batch 16 `
  --workers 0 `
  --device 0 `
  --project 'E:\School competition\assets\yolo\datasets\runs\train' `
  --name 'my_yolo11_320' `
  --fliplr 0.0 `
  --close-mosaic 10
```

If CUDA is unavailable, set `--device cpu` and reduce batch size.

When executing training through Codex shell tools, do not use the default timeout. The local training launch path is already validated, so for a real foreground training run use `timeout_ms=28800000` by default, even if the expected runtime is only 1-2 hours. Use `43200000` or higher for CPU training, very large datasets, or 150+ epoch jobs with uncertain speed. Do not start a real training job with a short one-hour or two-hour timeout just to test startup. If the runtime is still uncertain, launch training as a background process with stdout/stderr redirected outside the intended Ultralytics run directory, then poll process status plus `results.csv` and `weights/best.pt`.

Do not pre-create the exact `--project\--name` output directory for logs before running training. If the directory exists, Ultralytics will auto-increment the run name, for example from `my_yolo11_320` to `my_yolo11_3202`. Keep logs outside the intended run directory, or read the actual output path from `Training outputs:` or the generated `args.yaml`.

## 4. Validate Before Conversion

Run prediction with `best.pt` on a few images that resemble the real MaixCAM scene:

```powershell
python 'scripts/(5)_predict_yolo.py' `
  --model 'E:\School competition\assets\yolo\datasets\runs\train\my_yolo11_320\weights\best.pt' `
  --source 'E:\School competition\assets\yolo\datasets\demo.jpg' `
  --conf 0.35 `
  --save
```

Do not convert a model that fails obvious class order, left/right, or confidence checks.

## 5. Export ONNX

Use this skill's ONNX helper when `best.onnx` is missing:

```powershell
python 'C:\Users\1\.codex\skills\maixcam-yolo-export\scripts\export_yolo_onnx.py' `
  --model 'E:\School competition\assets\yolo\datasets\runs\train\my_yolo11_320\weights\best.pt' `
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
wsl.exe -d Ubuntu-22.04 -- bash -lc "source /root/.venvs/maixcam-tpu-mlir/bin/activate && python -c `"import onnx, onnxruntime as ort; p='/mnt/e/School competition/assets/yolo/datasets/runs/train/my_yolo11_320/weights/best.onnx'; m=onnx.load(p); print([(o.domain or 'ai.onnx', o.version) for o in m.opset_import]); s=ort.InferenceSession(p, providers=['CPUExecutionProvider']); print([i.name for i in s.get_inputs()], [o.name for o in s.get_outputs()])`""
```

If this preflight reports opset 20 or `ONNXRuntimeError` about unsupported opsets, re-export with `--opset 19` before conversion.

## 6. Prepare Calibration Images

Use representative images from the same camera angle and lighting:

```powershell
python 'C:\Users\1\.codex\skills\maixcam-yolo-export\scripts\prepare_calib_images.py' `
  --dataset-root 'E:\School competition\assets\yolo\datasets\yolo_dataset' `
  --output 'E:\School competition\assets\yolo\datasets\runs\train\my_yolo11_320\calib200' `
  --count 200 `
  --overwrite
```

If there are fewer than 200 usable images, record the smaller count in the final notes.

## 7. Convert In WSL

Create a project-local conversion script:

```powershell
python 'C:\Users\1\.codex\skills\maixcam-yolo-export\scripts\write_maixcam_convert_sh.py' `
  --onnx 'E:\School competition\assets\yolo\datasets\runs\train\my_yolo11_320\weights\best.onnx' `
  --outdir 'E:\School competition\assets\yolo\datasets\runs\train\my_yolo11_320\maixcam_export' `
  --model-name 'my_yolo11_320_maixcam' `
  --model-type yolo11 `
  --calib-dir 'E:\School competition\assets\yolo\datasets\runs\train\my_yolo11_320\calib200' `
  --labels-file 'E:\School competition\assets\yolo\datasets\classes.txt' `
  --output 'E:\School competition\assets\yolo\datasets\runs\train\my_yolo11_320\convert_with_wsl.sh'
```

Run it:

```powershell
wsl.exe -d Ubuntu-22.04 -- bash -lc "bash '/mnt/e/School competition/assets/yolo/datasets/runs/train/my_yolo11_320/convert_with_wsl.sh'"
```

Run the first conversion in the foreground with `timeout_ms=28800000` so the real TPU-MLIR error is visible and long calibration/compilation does not get cut off. Avoid relying on `Start-Process wsl.exe` for first-pass conversion debugging; it may exit quickly with only WSL warning text in redirected logs.

## 8. Check Artifacts

```powershell
python 'C:\Users\1\.codex\skills\maixcam-yolo-export\scripts\check_maixcam_artifacts.py' `
  --export-dir 'E:\School competition\assets\yolo\datasets\runs\train\my_yolo11_320\maixcam_export' `
  --model-name 'my_yolo11_320_maixcam' `
  --model-type yolo11 `
  --labels-file 'E:\School competition\assets\yolo\datasets\classes.txt'
```

The check must pass before deploying to the MaixCAM app.
