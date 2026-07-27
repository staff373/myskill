# Device And App Patterns

Use this reference when creating or reviewing MaixCAM app skeletons, camera/display loops, official API entry points, or board-specific choices.

## Contents

- [Official Sources To Prefer](#official-sources-to-prefer)
- [Board Choice](#board-choice)
- [Device Detection](#device-detection)
- [Competition Camera And Display Loop](#competition-camera-and-display-loop)
- [App Layout](#app-layout)
- [Model Path Discipline](#model-path-discipline)
- [Timing Discipline](#timing-discipline)
- [Competition Code Style](#competition-code-style)

## Official Sources To Prefer

- MaixPy API index: https://wiki.sipeed.com/maixpy/api/index.html
- MaixPy GitHub: https://github.com/sipeed/MaixPy
- MaixPy examples: https://github.com/sipeed/MaixPy/tree/main/examples
- MaixHub: https://maixhub.com

If a function signature is uncertain, verify the exact installed API or official docs before coding.

## Board Choice

The user mainly uses MaixCAM-Pro and MaixCAM2. Ask which one is active unless the project already states it.

| Item | MaixCAM-Pro | MaixCAM2 |
| --- | --- | --- |
| Class | Linux RISC-V edge AI camera | A53 dual-core edge AI camera |
| Memory | smaller, keep models/input modest | larger, can run heavier models |
| NPU | lower budget | higher budget |
| LLM/VLM | normally not the contest baseline | possible, but usually too risky for robot control |

Competition default: use the smallest resolution/model/pipeline that meets scoring reliability and field FPS.

## Device Detection

Use MaixPy system APIs when board-specific behavior matters:

```python
from maix import sys

device_id = sys.device_id()

if device_id == "maixcam2":
    model_path = "/root/models/yolo11s.mud"
else:
    model_path = "/root/models/yolov8n.mud"
```

If exact `device_id()` values are uncertain on the user's firmware, print them once and use the observed value. Do not block a contest script on a perfect device abstraction.

## Competition Camera And Display Loop

```python
from maix import app, camera, display, image, time

cam = camera.Camera(320, 240, image.Format.FMT_RGB888)
disp = display.Display()

frame_id = 0
last_fps_ms = time.ticks_ms()
fps = 0.0

while not app.need_exit():
    t0 = time.ticks_ms()
    img = cam.read()
    frame_id += 1

    latency_ms = time.ticks_ms() - t0
    now = time.ticks_ms()
    dt = now - last_fps_ms
    if dt > 0:
        fps = 1000.0 / dt
    last_fps_ms = now

    img.draw_string(2, 2, f"id={frame_id} fps={fps:.1f} lat={latency_ms}ms", color=image.COLOR_GREEN)
    disp.show(img)
```

## App Layout

Use the normal MaixPy app layout when creating a deployable app:

```text
my_app/
├── app.yaml
├── main.py
└── icon.png
```

Do not overbuild a package structure for a contest script unless it is already a maintained app. A single `main.py` with clear constants is often the right contest shape.

## Model Path Discipline

- Use `/root/models/...` only when the model actually exists there or is a documented preinstalled model.
- For custom contest models, prefer project-specific names that include task, input size, and quantization target.
- Keep labels beside the model or record the exact label order in the project map.

## Timing Discipline

- Measure per-frame latency around capture + preprocess + inference + postprocess.
- Report FPS as a moving estimate, not a one-time print.
- If the MCU consumes results, include `frame_id` or timestamp so stale detections can be rejected.

## Competition Code Style

- Put tunable constants near the top: resolution, thresholds, ROI, model path, UART baud.
- Keep helpers short and local to the file unless reuse is already real.
- Prefer visible overlay and concise serial status over hidden internal state.
- Avoid broad classes/frameworks for one contest script.
