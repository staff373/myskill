# Image Processing And OpenCV Patterns

Use this reference for deterministic competition vision tasks such as road signs, color blocks, line following, target positioning, rings, bullseyes, rectangles, obstacles, QR/barcodes, and OpenCV pipelines.

## Choose Traditional Vision When

- The target is color/shape/line/QR-like and controlled by contest rules.
- You need fast, explainable behavior with limited data.
- Lighting can be calibrated or thresholds can be tuned on site.

Use YOLO/model inference when target variation makes thresholds fragile. Do not pick YOLO only because it is more impressive.

## MaixPy Image API Areas

Prefer official MaixPy image APIs for:

- drawing overlays: rectangles, lines, circles, strings
- color processing and thresholding
- blob/color tracking
- line and edge detection
- basic shapes
- QR codes and barcodes
- image transformations and ROI cropping

Verify exact function names and argument order from official docs before writing nontrivial code.

## Common Contest Targets

- Road signs/color blocks: start with ROI + color threshold/blob area; move to YOLO only if viewpoint/background makes thresholds unreliable.
- Line following: lock resolution and ROI first; output line center/error/angle and lost-line state.
- Target positioning: output `cx/cy` and optionally normalized error from image center.
- Rings/bullseyes/rectangles: use threshold + contour/shape checks; report center, size, and confidence-like score if useful.
- Obstacles: report nearest/largest valid blob or box; include invalid state when no obstacle is detected.

## Color Blob Result Contract

For blob/color targets, report center, area, and threshold identity:

```python
def blob_to_result(blob, frame_id, latency_ms):
    return {
        "valid": 1,
        "frame_id": frame_id,
        "latency_ms": latency_ms,
        "cx": int(blob.x() + blob.w() / 2),
        "cy": int(blob.y() + blob.h() / 2),
        "w": int(blob.w()),
        "h": int(blob.h()),
        "area": int(blob.pixels()) if hasattr(blob, "pixels") else int(blob.w() * blob.h()),
    }
```

For contest code, simple multi-frame confirmation is usually enough. Do not build a large filter unless field evidence requires it.

## QR / Barcode Discipline

- Prefer built-in QR/barcode APIs when available.
- Send decoded payload separately from confidence/valid state.
- Add timeout and invalid result behavior; do not block robot state waiting forever.

## OpenCV Bridge

Use OpenCV when the pipeline needs functions not covered cleanly by MaixPy image APIs.

```python
from maix import app, camera, display, image
import cv2

cam = camera.Camera(320, 240, image.Format.FMT_BGR888)
disp = display.Display()

while not app.need_exit():
    img = cam.read()
    np_img = image.image2cv(img, ensure_bgr=True, copy=False)

    gray = cv2.cvtColor(np_img, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 100, 200)

    show = image.cv2image(edges, bgr=True, copy=False)
    disp.show(show)
```

Check whether OpenCV is installed/enabled on the target firmware before depending on it.

Use OpenCV as a tool for clarity and field debugging, not as an excuse to build a complex offline pipeline that cannot meet board FPS.

## PC-To-Board Porting Rule

When porting OpenCV code from PC:

- Lock input resolution and color format first.
- Replace file/image input with `camera.Camera(...)`.
- Keep ROI coordinates in one config block.
- Print or display intermediate images during tuning.
- Measure board latency; a PC-fast pipeline may be unusable on MaixCAM.
