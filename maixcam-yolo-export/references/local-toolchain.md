# Local Toolchain

## Training Runtime

The skill now bundles its own dataset prep, `data.yaml`, training wrapper, WSL preflight, and orchestration scripts under:

```text
C:\Users\1\.agents\skills\maixcam-yolo-export\scripts
```

What remains external is the runtime that executes Ultralytics:

```text
Python with ultralytics + torch
```

Recommended environment:

```powershell
conda activate yolov11
```

Preferred execution model:

- Pass `--train-python <python.exe>` explicitly when the path is stable.
- Otherwise let `scripts\run_maixcam_yolo_export.py` resolve `--conda-env yolov11`.
- Keep the bootstrap model path explicit when running offline, for example a local `yolo11n.pt`.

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

Run WSL commands through bundled Python wrappers or through:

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

Before conversion, verify the ONNX in the same WSL virtual environment used by TPU-MLIR. Prefer:

```powershell
python 'C:\Users\1\.agents\skills\maixcam-yolo-export\scripts\preflight_onnx_wsl.py' `
  --onnx 'E:\path\to\best.onnx'
```

Fallback one-liner:

```powershell
wsl.exe -d Ubuntu-22.04 -- bash -lc "source /root/.venvs/maixcam-tpu-mlir/bin/activate && python -c `"import onnx, onnxruntime as ort; p='/mnt/e/path/to/best.onnx'; print([(o.domain or 'ai.onnx', o.version) for o in onnx.load(p).opset_import]); s=ort.InferenceSession(p, providers=['CPUExecutionProvider']); print([i.name for i in s.get_inputs()], [o.name for o in s.get_outputs()])`""
```

The current converter environment supports ONNX opset 19 reliably. If Ultralytics exports opset 20, `model_transform.py` can fail later with `UnboundLocalError: local variable 'session' referenced before assignment`; fix it by re-exporting the ONNX with `--opset 19`.

## WSL MaixCAM2 Pulsar2 Converter

MaixCAM2 uses AXModel artifacts instead of CVIModel artifacts.

Default WSL runtime:

```text
Ubuntu-22.04
```

Default Pulsar2 binary:

```bash
/opt/ax_pulsar2_6.0_lite_package/bin/pulsar2
```

Default hardware target:

```text
AX620E
```

Use the bundled wrapper from Windows:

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

Expected MaixCAM2 runtime files are written under `maixcam2_export\out`:

```text
target_yolo.mud
my_yolo11_320_maixcam2_npu.axmodel
my_yolo11_320_maixcam2_vnpu.axmodel
my_yolo11_320_maixcam2.labels.txt
```

For YOLO11, the wrapper normally infers the three YOLO head outputs from the last three ONNX `Concat` tensors. If that fails, inspect first:

```powershell
python 'C:\Users\1\.agents\skills\maixcam-yolo-export\scripts\inspect_onnx_graph.py' `
  'E:\my_export_project\runs\train\my_yolo11_320\weights\best.onnx'
```

Then pass explicit output tensors through `--output-names` on `run_maixcam2_axmodel_export.py` or `--maixcam2-output-names` on the end-to-end script.

## Orchestration Contract

Use Python subprocess list arguments for Windows and WSL launches. Do not compose PowerShell strings that embed paths with spaces and nested quotes when a bundled Python wrapper can issue the call directly.

Keep MaixCAM export model names and work directories reasonably short. The TPU-MLIR workspace expands the path depth and can fail late if the projected workspace path becomes too long.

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

MaixCAM2 example output shape:

```text
maixcam2_export\out\target_yolo.mud
maixcam2_export\out\signs_yolo11_320_maixcam2_npu.axmodel
maixcam2_export\out\signs_yolo11_320_maixcam2_vnpu.axmodel
maixcam2_export\out\signs_yolo11_320_maixcam2.labels.txt
maixcam2_export\logs\build_npu.log
maixcam2_export\logs\build_vnpu.log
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
