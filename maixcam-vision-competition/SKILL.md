---
name: maixcam-vision-competition
description: Build and review MaixCAM / MaixCAM-Pro / MaixCAM2 MaixPy applications in a competition style, using official APIs and fast on-board feedback. Use for any MaixCAM or MaixPy development task, especially official API templates, color/line/shape/QR/target detection, OpenCV-assisted field debugging, UART communication with STM32, YOLO runtime inference, camera-to-MCU protocols, and MaixCAM-side status/state flows.
---

# MaixCAM Vision Competition

Use this skill for MaixCAM-side MaixPy work, especially competition vision. The default output should be short, runnable, observable, and easy to tune on the field. Prefer official API patterns and board-visible feedback over heavy architecture.

This skill complements:

- `embedded-competition-reviewer`: challenge weak contest direction when the MaixCAM work may be a distraction.
- `embedded-competition-map`: record hardware, model, UART, and integration boundaries.
- `embedded-competition-rtos`: define the MCU communication owner, bounded vision-to-Mission handoff, snapshot/event freshness, and overflow behavior in RTOS-first firmware.
- `embedded-state-machine`: consume vision results or design small MaixCAM command/status states.
- `embedded-telemetry`: preserve stable field names, validity/freshness, output modes, and the existing MCU-facing protocol.

## Non-Negotiable Rules

- Prefer MaixPy official APIs and Sipeed documentation first. If an API is uncertain, verify against official docs before writing code; do not invent helper APIs.
- Treat all examples as patterns, not API authority. For function signatures, device IDs, pins, model classes, return fields, and peripheral behavior, verify Sipeed MaixPy official docs or the installed board API before coding.
- Ask whether the current board is MaixCAM-Pro or MaixCAM2 before choosing models, pins, UART device names, or performance expectations, unless the project already makes it clear.
- Do not guess model paths, label order, UART pins, serial baud rate, image size, or protocol fields. Derive them from the project or ask only if they change the implementation.
- Every runtime vision loop must expose the task-relevant subset of field-visible observability such as `fps`, `latency_ms`, `valid`, `class/id`, `confidence`, target position/angle, `frame_id`, and `error/stop_reason`. Do not add unused fields for completeness.
- Before adding a stable field, reuse the project's existing spelling, abbreviation, unit convention, and tuple/axis representation. Keep one name for one meaning across overlay, status, stream, and MCU output.
- Every MCU-facing output must define its project-specific protocol fields, units, valid/invalid semantics, refresh rate, and stale behavior. Use `embedded-telemetry` when designing or changing that contract; do not require one fixed protocol format for all projects.
- Keep control decisions in the control owner. MaixCAM usually detects, displays status, sends results, and receives simple commands; STM32/app state machines usually decide motion and actions.
- For an RTOS-first MCU, MaixCAM remains unaware of task topology. Let the MCU CommTask own byte/frame parsing, then publish a bounded event or versioned read-only result to MissionTask; do not let UART callbacks or CommTask mutate the mission/control state directly.
- Define whether vision delivery preserves every event or only the latest result. Include queue/full or overwrite behavior, frame sequence, producer timestamp, stale threshold, and restart/session handling in the MCU integration contract.
- Keep code competition-style: direct, small, easy to edit, with tunable constants near the top, clear overlay/status output, and minimal abstraction. Avoid enterprise-style frameworks, generic engines, and over-defensive plumbing.
- When the user asks for code examples but has not authorized file edits, provide runnable MaixPy snippets inline and the minimum field checks; do not write files.
- When the user clearly authorizes implementation, provide a concrete patch or edit files directly, then report the minimum field checks.
- Avoid blocking serial reads, long sleeps, or heavy processing that hides stale detections. Track freshness with timestamp or `frame_id`, but do not overbuild reliability beyond what the contest needs.
- Treat custom YOLO training/export/conversion as a separate workflow. Use an explicitly available export toolchain or skill when requested; this skill owns MaixCAM runtime, official API use, visual logic, field debugging, and communication.

## Code-Edit Gate

If the request is discussion, diagnosis, review, feasibility, API selection, protocol design, or tradeoff analysis, stay read-only. Provide options, pros/cons, field-test path, and risks; do not edit files.

Never treat vague approval as permission to edit code. These phrases accept the direction but do not authorize file edits by themselves:

- `按建议来`
- `继续`
- `可以`
- `照这个方向`
- `下一步`
- `OK`
- `looks good`

Only edit code when the latest user message clearly authorizes implementation, for example:

- `确认开始改代码`
- `开始实现`
- `修改代码`
- `按这个方案实现`
- `apply the patch`
- `edit the code`
- `implement this in ...`
- `写入这个 main.py`

When unclear, stay in plan/design mode and ask for explicit code-edit confirmation.

## State-Flow HTML Preview

MaixCAM protocol/state-flow previews may be written to `docs/state_machines.html` when the user asks for an HTML preview. Do not generate state-transition diagrams. Mark parts as `preview`, `authorized`, `implemented`, or `unknown`; HTML preview does not authorize code edits. After MaixCAM or MCU implementation changes the flow, backfill the HTML status before finishing.

## Read References As Needed

- Official API entry points, board choice, app skeleton, camera/display loop: `references/device-and-app.md`
- Traditional vision, common contest targets, and OpenCV bridge: `references/image-processing-opencv.md`
- Field debugging, protocol, validation, and STM32 integration: `references/contest-integration.md`
- UART/GPIO/I2C/SPI/PWM/ADC patterns: `references/peripherals.md`
- YOLO/classification/OCR/pose runtime templates: `references/ai-models.md`

Load only the reference that matches the current task.

## Workflow

1. Ask only the decisive setup questions: board, target, output consumer, and whether a model already exists. Default question: `这次用 MaixCAM-Pro 还是 MaixCAM2？`
2. Identify camera resolution, lighting, target features/classes, required FPS/latency, and whether results go to STM32.
3. Choose the practical contest path:
   - Traditional MaixPy image API for color blobs, line following, rings, bullseyes, rectangles, obstacles, QR/barcodes, and simple target positioning.
   - OpenCV when MaixPy built-ins are insufficient, when field debugging needs intermediate images, or when a PC-tested pipeline should be ported.
   - MaixPy `nn` model APIs for detection/classification/segmentation/pose/OCR when target variability needs a model.
4. Give a compact tradeoff before implementation when the path is not obvious: fastest path, risk, expected FPS/latency, and field-test method.
5. Define the runtime contract before coding:
   - Input: resolution, format, ROI, model path, thresholds.
   - Output: existing field vocabulary first, then only required project-specific fields, units, confidence/valid semantics, stale/invalid behavior.
   - Timing: target FPS, max acceptable latency, timeout.
   - MCU RTOS handoff when applicable: Comm owner, Mission-facing event/snapshot, freshness, sequence, overflow, and safe behavior on disconnect.
6. Implement MaixCAM runtime code using official MaixPy APIs, short helpers, and field-tunable constants.
7. Verify in layers:
   - PC replay or still-image test for image logic when practical.
   - MaixCAM display overlay for visual sanity.
   - Serial smoke test for MCU-facing protocol.
   - On-robot check for latency, lighting, motion blur, and failure behavior.

## Output Contract

This contract is for the chat response. Do not write these headings, tradeoffs, field checks, or reasoning into source files, project docs, or generated artifacts unless the user explicitly requests that artifact content.

For nontrivial MaixCAM work, first ask at most 4 decisive questions. Then include:

```text
结论：继续 / 改方向 / 暂停确认
视觉方案：传统视觉 / OpenCV / YOLO / 分类 / OCR / 混合
目标板卡：MaixCAM-Pro / MaixCAM2 / 待确认
官方 API：将使用的 MaixPy 模块和关键调用
输出协议：本项目字段、单位、有效/无效语义、刷新频率、超时
竞赛实现：短路径代码、可调参数、overlay/status、避免重抽象
观测字段：fps、latency_ms、valid、confidence、frame_id、error
最小验证：PC replay / 板端显示 / 串口 smoke / 上车检查
需要确认：只列会改变方案的缺失事实
```

## Runtime Skeleton Requirements

Runtime loops should follow this shape:

```python
from maix import app, camera, display, image, time

frame_id = 0
while not app.need_exit():
    t0 = time.ticks_ms()
    img = cam.read()
    frame_id += 1

    # detect/process using official MaixPy APIs
    result = process_frame(img, frame_id)

    latency_ms = time.ticks_ms() - t0
    # update display overlay and/or send MCU protocol
    render_overlay(img, result, latency_ms)
    disp.show(img)
```

Do not leave a detection loop without an exit condition, observability, or stale-result behavior.
