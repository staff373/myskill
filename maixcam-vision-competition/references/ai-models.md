# AI Model Runtime Patterns

Use this reference for MaixPy runtime inference with installed `.mud` models. Treat dataset training and MaixCAM conversion as a separate workflow using an explicitly available export toolchain or skill; do not duplicate it here.

## Contents

- [Official API Rule](#official-api-rule)
- [YOLO Detection Skeleton](#yolo-detection-skeleton)
- [MCU Result Mapping](#mcu-result-mapping)
- [Classifier Pattern](#classifier-pattern)
- [OCR / Pose / Segmentation](#ocr--pose--segmentation)
- [Threshold Discipline](#threshold-discipline)

## Official API Rule

Prefer `maix.nn` model classes documented by the installed MaixPy version. If `YOLOv8`, `YOLO11`, `Classifier`, OCR, or pose signatures are uncertain, check official docs or local examples before coding.

## YOLO Detection Skeleton

```python
from maix import app, camera, display, image, nn, time

detector = nn.YOLOv8(model="/root/models/yolov8n.mud", dual_buff=True)
cam = camera.Camera(detector.input_width(), detector.input_height(), detector.input_format())
disp = display.Display()

frame_id = 0

while not app.need_exit():
    t0 = time.ticks_ms()
    img = cam.read()
    frame_id += 1

    objs = detector.detect(img, conf_th=0.5, iou_th=0.45)
    best = None
    for obj in objs:
        if best is None or obj.score > best.score:
            best = obj
        label = detector.labels[obj.class_id] if hasattr(detector, "labels") else str(obj.class_id)
        img.draw_rect(obj.x, obj.y, obj.w, obj.h, color=image.COLOR_RED)
        img.draw_string(obj.x, obj.y, f"{label}:{obj.score:.2f}", color=image.COLOR_RED)

    latency_ms = time.ticks_ms() - t0
    img.draw_string(2, 2, f"id={frame_id} n={len(objs)} lat={latency_ms}ms", color=image.COLOR_GREEN)
    disp.show(img)
```

For YOLO11, use the documented class for the board firmware:

```python
detector = nn.YOLO11(model="/root/models/yolo11n.mud", dual_buff=True)
```

## MCU Result Mapping

Convert model outputs to a small stable result before sending:

```python
def best_detection_result(detector, objs, frame_id, latency_ms, min_conf=0.5):
    if not objs:
        return {
            "valid": 0,
            "frame_id": frame_id,
            "latency_ms": latency_ms,
            "class_id": -1,
            "confidence": 0.0,
            "cx": -1,
            "cy": -1,
            "w": 0,
            "h": 0,
        }

    best = max(objs, key=lambda obj: obj.score)
    return {
        "valid": 1 if best.score >= min_conf else 0,
        "frame_id": frame_id,
        "latency_ms": latency_ms,
        "class_id": int(best.class_id),
        "confidence": float(best.score),
        "cx": int(best.x + best.w / 2),
        "cy": int(best.y + best.h / 2),
        "w": int(best.w),
        "h": int(best.h),
    }
```

## Classifier Pattern

Use classification only when location is not needed:

```python
from maix import nn

classifier = nn.Classifier(model="/root/models/mobilenetv2.mud", dual_buff=True)
cam = camera.Camera(classifier.input_width(), classifier.input_height(), classifier.input_format())

result = classifier.classify(img)
```

Check the exact return object fields in official docs or local examples before relying on names.

## OCR / Pose / Segmentation

Use these only when the score item needs them. They add latency, postprocessing, and field verification burden.

- OCR: useful for text/number reading; verify font, blur, angle, and distance.
- Pose: useful for keypoints; usually too heavy for simple robot target detection.
- Segmentation: useful when mask area/shape is needed; verify latency before integration.

## Threshold Discipline

- Start with conservative `conf_th`, then tune from recorded target frames.
- Do not hide low confidence by always sending the best class as valid.
- Send invalid results explicitly when confidence is below threshold or inference fails.
