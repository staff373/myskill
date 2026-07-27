# Local Toolchain

## Contents

- [Windows YOLO Project](#windows-yolo-project)
- [WSL MaixCAM Converter](#wsl-maixcam-converter)
- [Known Good Example](#known-good-example)

## Windows YOLO Project

Root:

```text
E:\School competition\assets\yolo
```

Key scripts:

```text
scripts\(1)_create_empty_labels.py
scripts\(2)_split_yolo_dataset.py
scripts\(3)_write_data_yaml.py
scripts\(4)_train_yolo.py
scripts\(5)_predict_yolo.py
scripts\(6)_export_openvino_xml.py
scripts\(7)_convert_kmodel.py
```

Use `(4)_train_yolo.py` for training. The OpenVINO and KModel scripts are not the normal MaixCAM `.cvimodel + .mud` path.

Recommended environment:

```powershell
conda activate yolov11
Set-Location 'E:\School competition\assets\yolo'
```

## WSL MaixCAM Converter

Example converted project:

```text
E:\competition_version1\competition\signs_320_e150_gpu_nomosaic
```

Converter source:

```text
E:\competition_version1\competition\signs_320_e150_gpu_nomosaic\wsl_maixcam_yolo_converter
```

Installed WSL command:

```bash
maixcam-yolo-convert --help
```

Run WSL commands through:

```powershell
wsl.exe -d Ubuntu-22.04 -- bash -lc "maixcam-yolo-convert --help"
```

The converter uses TPU-MLIR tools from its WSL environment and accepts:

```bash
maixcam-yolo-convert \
  --onnx /path/to/best.onnx \
  --outdir /path/to/maixcam_export \
  --model-name my_yolo11_320_maixcam \
  --model-type yolo11 \
  --calib-dir /path/to/calib200 \
  --labels-file /path/to/labels.txt \
  --test-input /path/to/calib200/0001.jpg
```

Windows `E:\...` paths become `/mnt/e/...` in WSL. Quote paths because `E:\School competition\...` contains a space.

Before conversion, verify the ONNX in the same WSL virtual environment used by TPU-MLIR:

```powershell
wsl.exe -d Ubuntu-22.04 -- bash -lc "source /root/.venvs/maixcam-tpu-mlir/bin/activate && python -c `"import onnx, onnxruntime as ort; p='/mnt/e/path/to/best.onnx'; print([(o.domain or 'ai.onnx', o.version) for o in onnx.load(p).opset_import]); s=ort.InferenceSession(p, providers=['CPUExecutionProvider']); print([i.name for i in s.get_inputs()], [o.name for o in s.get_outputs()])`""
```

The current converter environment supports ONNX opset 19 reliably. If Ultralytics exports opset 20, `model_transform.py` can fail later with `UnboundLocalError: local variable 'session' referenced before assignment`; fix it by re-exporting the ONNX with `--opset 19`.

## Known Good Example

Project:

```text
E:\competition_version1\competition\signs_320_e150_gpu_nomosaic
```

Important files:

```text
best.pt
best.onnx
calib200\
signs_labels.txt
convert_signs_with_wsl.sh
maixcam_export\signs_yolo11_320_maixcam_int8.cvimodel
maixcam_export\signs_yolo11_320_maixcam_int8.mud
maixcam_export\signs_yolo11_320_maixcam.labels.txt
```

Current example conversion command:

```bash
maixcam-yolo-convert \
  --onnx "${ROOT_DIR}/best.onnx" \
  --outdir "${ROOT_DIR}/maixcam_export" \
  --model-name "signs_yolo11_320_maixcam" \
  --model-type yolo11 \
  --calib-dir "${ROOT_DIR}/calib200" \
  --labels-file "${ROOT_DIR}/signs_labels.txt" \
  --test-input "${ROOT_DIR}/calib200/0001.jpg"
```
