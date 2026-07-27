---
name: maixcam-vision-competition
description: Build, review, or debug MaixCAM, MaixCAM-Pro, or MaixCAM2 MaixPy contest runtimes using official APIs and fast on-board feedback. Use for camera/display loops, traditional vision, OpenCV, YOLO runtime inference, color/line/shape/QR/target detection, overlays, UART communication with an MCU, camera-to-MCU protocols, freshness, and MaixCAM-side status/state flows. Do not use for dataset training or model conversion; use maixcam-yolo-export.
---

# MaixCAM Vision Competition

Produce short, runnable, observable MaixPy behavior that can be tuned under contest lighting and latency constraints.

## Coordination

- Use `embedded-competition-reviewer` only when vision may be the wrong scoring path.
- Use `embedded-competition-map` when board, UART, protocol, or MCU integration ownership is unclear.
- Use `embedded-competition-rtos` only when the MCU Comm-to-Mission task handoff must be designed or changed.
- Use `embedded-state-machine` for meaningful camera/MCU behavior states.
- Use `embedded-telemetry` when stable fields, validity/freshness, rate, or wire compatibility changes.
- Use `maixcam-yolo-export` for training/export/conversion; this skill owns runtime deployment and behavior.

## Hard Rules

- Verify uncertain APIs, signatures, devices, pins, model classes, and return fields against official Sipeed/MaixPy documentation or the installed board API.
- Derive board type, model path, label order, UART device/pins/baud, image size, and protocol fields from the project; ask only when they change implementation.
- Keep runtime constants easy to tune and avoid generic frameworks or unnecessary abstraction.
- Every active loop must have an exit condition, bounded work, stale-result behavior, and the task-relevant subset of FPS/latency/valid/result/frame/error observation.
- Reuse existing field spellings, units, enum/boolean style, tuple/axis representation, framing, and invalid/stale semantics.
- Keep motion/action decisions in the MCU control/Mission owner unless the project explicitly assigns them to MaixCAM.
- Avoid blocking reads, long sleeps, and processing that hides stale detections.

## MCU RTOS Boundary

MaixCAM does not depend on MCU task topology. Let the MCU communication owner parse bytes/frames, then publish either ordered events or a versioned latest result to Mission. Define sequence, producer time, freshness, queue/full or overwrite behavior, session/restart handling, and disconnect safety. UART callbacks and CommTask must not mutate mission/control state directly.

## Edit And Preview Boundary

For discussion, diagnosis, review, or protocol design, stay read-only. Edit files only when the latest request explicitly asks to implement or modify them; acknowledgements such as `继续`, `可以`, or `按建议来` are not code authorization.

Create/update `docs/state_machines.html` only when explicitly requested. Keep it text-first, mark `preview/authorized/implemented/unknown`, and treat preview as no source-edit authorization.

## References

Load only the reference matching the task:

- Board choice, official app skeleton, camera/display loop: `references/device-and-app.md`
- Traditional vision and OpenCV: `references/image-processing-opencv.md`
- Field debugging, protocol, and MCU integration: `references/contest-integration.md`
- UART/GPIO/I2C/SPI/PWM/ADC: `references/peripherals.md`
- YOLO/classification/OCR/pose runtime: `references/ai-models.md`

## Workflow

1. Confirm board, target, output consumer, and existing model only when not already source-backed.
2. Recover resolution/format/ROI, lighting, target features/classes, required FPS/latency, thresholds, model path, and MCU protocol.
3. Choose the smallest viable path: MaixPy primitives, OpenCV, model inference, or a justified mix.
4. Define output fields, units, confidence/validity, frame/session sequence, refresh, stale timeout, and failure behavior before coding.
5. For MCU RTOS integration, define Comm ownership and the bounded Mission-facing event/snapshot contract.
6. Implement with official APIs, short helpers, tunable constants, and useful overlay/status.
7. Verify PC images/replay when practical, then board display, serial protocol, and robot behavior under latency, lighting, blur, disconnect, and invalid-result conditions.

## PROJECT.md Backfill

Before finishing authorized implementation, update only affected map facts when the active board, model/input contract, UART/pins/baud, MCU protocol, MaixCAM/Comm/Mission ownership, stale/disconnect behavior, deployment path, or verification method changed. Leave the map unchanged for threshold tuning, overlay-only edits, local image-processing refactors, or experimental model results that are not deployed. Use a full map only when broader project facts are missing or stale.

## Output

Report board, chosen vision path, official APIs, runtime inputs, output protocol/freshness, expected FPS/latency risk, implementation boundary, and the minimum PC/board/serial/robot verification. List only missing facts that change the solution.
