# Runtime Contract

## Existing Runtime

The current MaixCAM application is:

```text
E:\competition_version1\competition\stm32F407VET6\modular\vision_maixcam
```

The runtime currently hardcodes:

```text
YOLO_MODEL_FILENAME = "signs_yolo11_320_maixcam_int8.mud"
YOLO_LABELS_FILENAME = "signs_yolo11_320_maixcam.labels.txt"
detector = nn.YOLO11(model=model_path, dual_buff=YOLO_DUAL_BUFF)
```

If using a different model base name, either:

- generate with `--model-name signs_yolo11_320_maixcam`, or
- update the runtime filenames deliberately, then test on device.

## Files To Deploy

For the existing app layout, put these under:

```text
E:\competition_version1\competition\stm32F407VET6\modular\vision_maixcam\models
```

Required files:

```text
<model_name>_int8.mud
<model_name>_int8.cvimodel
<model_name>.labels.txt
```

The `.mud` file must reference the `.cvimodel` by filename:

```ini
[basic]
type = cvimodel
model = <model_name>_int8.cvimodel

[extra]
model_type = yolo11
input_type = rgb
mean = 0,0,0
scale = 0.00392156862745098,0.00392156862745098,0.00392156862745098
labels = class_a, class_b
```

## MaixCAM2 Runtime Files

For MaixCAM2, deploy the AXModel descriptor and both model variants together:

```text
target_yolo.mud
<model_name>_npu.axmodel
<model_name>_vnpu.axmodel
<model_name>.labels.txt
```

The `.mud` file must reference AXModel files by filename:

```ini
[basic]
type = axmodel
model_npu = <model_name>_npu.axmodel
model_vnpu = <model_name>_vnpu.axmodel

[extra]
model_type = yolo11
type=detector
input_type = rgb
labels = class_a,class_b
```

For the current MaixCAM2 single vision module, keep all runtime files in the same uploaded MaixPy project folder as `target_yolo_uart.py`, unless the runtime model path constants are edited deliberately.

## Label Order

Changing label order changes the meaning of class IDs. For the current sign code, labels are mapped by name first:

```text
straight -> 1
left -> 2
right -> 3
uturn -> 4
park -> 5
```

For new classes, confirm the runtime knows how to turn labels into the downstream UART meaning. A correct model can still behave wrong if the firmware-side sign IDs are not updated.

## Device Smoke Test

After copying the files, run the MaixCAM app and confirm the boot log prints:

```text
vision_maixcam model: <resolved mud path>
vision_maixcam labels: <resolved labels path>
vision_maixcam camera: <width> <height>
```

Then verify one real frame detection and class ID before tuning thresholds.
