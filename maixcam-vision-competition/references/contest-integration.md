# Contest Integration Contract

Use this reference when MaixCAM vision feeds STM32, a small MaixCAM-side command/status state, or a contest scoring behavior.

## Competition Style

The goal is not enterprise-grade robustness. The goal is a short path to field evidence:

- code that runs on the board today
- constants that can be tuned quickly
- display overlay that shows what the camera believes
- serial/status output that explains enough to debug
- no heavy framework unless the project already has one

## Minimum Vision Contract

Record or derive these facts before integration:

```text
board:
model_path:
labels/order:
input_size:
camera_mount:
lighting assumptions:
uart_device/pins/baud:
consumer:
valid condition:
stale timeout_ms:
fallback behavior:
```

If these facts are unknown and affect behavior, ask. If they are non-blocking, choose a visible field-test default and say it.

## Output Fields

A stable result should include the fields required by the task. Common fields:

- `frame_id`
- `valid`
- `class_id` or `target_type`
- `confidence`
- `cx`, `cy` in image pixels when location matters
- `w`, `h` or area when target size matters
- `angle` when orientation matters
- `latency_ms`
- `error` or invalid reason when practical

Avoid sending only human strings such as `found red` when STM32 must parse the result. Debug strings are fine if machine-readable lines are separate or prefixed.

## Freshness And Timeout

STM32/control logic should reject stale vision results:

```text
if now_ms - last_vision_rx_ms > VISION_STALE_TIMEOUT_MS:
    vision_valid = 0
    stop_reason = VISION_TIMEOUT
```

MaixCAM should continue sending invalid frames when no target is found so the MCU can distinguish "camera alive but no target" from "camera dead".

## Status Output

During field testing, expose:

```text
OK VISION mode=YOLO fps=18.4 lat=42 valid=1 cls=2 conf=0.83 cx=151 cy=96 frame=1203 err=0
```

If using the same UART for MCU protocol and debug output, prefix lines so the MCU parser can ignore debug lines safely.

## Verification Ladder

Use the narrowest useful proof. Do not turn every contest script into a test platform:

1. Still images: verify class/position on representative positive and negative frames.
2. Recorded video or PC replay: check motion blur, lighting, and false positives.
3. MaixCAM display overlay: confirm ROI, boxes, labels, confidence, and latency.
4. Serial smoke: confirm STM32 receives valid and invalid frames.
5. On-robot low speed: confirm stale timeout and fallback behavior.
6. Full run: collect enough failure reasons to decide the next change, not a long log nobody will inspect.

## Fallbacks

Every contest vision feature needs one:

- Use deterministic sensor baseline if vision is unstable.
- Treat vision as confirmation rather than sole trigger.
- Reduce resolution/model size to hit latency.
- Use fixed ROI or color threshold when YOLO is overkill.
- Stop safely on stale camera/serial timeout.

## Handoff To Other Skills

- Need to decide if vision is worth doing: `embedded-competition-reviewer`.
- Need to record project hardware/protocol boundaries: `embedded-competition-map`.
- Need start/stop/wait/detect/action states: `embedded-state-machine`.
- Need train/export/custom model artifacts: use an explicitly available export toolchain or skill as a separate workflow.
