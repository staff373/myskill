---
name: embedded-competition-map
description: Map an embedded contest project or reusable firmware template when current facts and ownership are not already established. Use when onboarding a contest requirement, creating or refreshing PROJECT.md, resolving unclear module/peripheral/IRQ/task/protocol ownership, identifying generated versus user code, or choosing an unknown integration point. Supports STM32/CubeMX, MSPM0/SysConfig, FreeRTOS/CMSIS-RTOS, MaixCAM links, motors, sensors, UART, DMA, PWM, encoders, IMU, and vision. Do not use for routine implementation or RTOS/state/field work when the current map remains valid.
---

# Embedded Competition Map

Keep one current, lightweight engineering map so contest changes enter the correct owner without duplicating hardware, protocol, or runtime responsibilities.

## Core Job

1. Read the active project narrowly.
2. Recover the contest objective, acceptance boundary, hardware, and executed runtime.
3. Record current ownership and safe integration points in `PROJECT.md` when appropriate.
4. Hand behavior, RTOS, telemetry, vision, or tuning work to the owning skill.

This is not a PRD, history log, issue tracker, or architecture essay.

## Coordination

- Use `embedded-competition-reviewer` first only when the goal, value, feasibility, or next proof is uncertain.
- Use `embedded-competition-rtos` after mapping when task topology, priorities, IPC, ISR handoff, stack/memory, or scheduler health must be designed or changed.
- Use `embedded-state-machine` after the owner module/task and integration point are known.
- Use `embedded-telemetry` after the data owner, formatter/transport owner, command grammar, and consumer are known.
- Use `maixcam-vision-competition` for camera-side behavior after board, protocol, and MCU ownership are mapped.
- Do not invoke downstream skills merely because their domains exist in the project.

## Edit Boundary

For discussion, diagnosis, review, or mapping, stay read-only. Edit project files only when the latest request explicitly asks to implement, modify, or update them; acknowledgements such as `继续`, `可以`, or `按建议来` do not authorize code edits. A requested `PROJECT.md` map update is limited to that map unless implementation is also explicit.

## Narrow Read Order

Read only active paths and stop when ownership and integration are clear:

1. `PROJECT.md`, then concise root README/task notes.
2. The user-pointed contest PDF/image/document; extract scoring, acceptance, time, stop, and disabled-feature boundaries.
3. Build/generator entrypoints: `CMakeLists.txt`, presets, `*.ioc`, `*.syscfg`, IDE projects, Makefiles, linker files, flash tasks, and active map/link output.
4. Runtime entrypoint: `main`, scheduler startup, init order, superloop/task order, and callback dispatch.
5. Public headers for active `application`, `app_*`, `modular`, `bsp_*`, `driver`, `protocol`, and vision-link modules.
6. Only relevant implementations, formatters, transport writers, and status APIs.
7. Matching user-owned IRQ/callback paths for UART, DMA, timers, GPIO, encoders, and sensors.
8. Build, host-test, replay, serial-smoke, flash, and on-board verification clues.

Do not scan backups, generated build trees, vendor trees, old archives, or broad personal directories unless the executed path points there.

## Ownership Map

Record source-backed facts:

- Board/MCU, active peripherals, pins, handles, generated owners, IRQ groups, and disabled/conflicting hardware.
- Reusable module owner, project/application owner, protocol owner, and public interfaces.
- Init order, poll/task order, callback/ISR dispatch, and safe-stop path.
- Existing command grammar, field vocabulary, stream controls, framing, consumers, and transport owner when observability is relevant.
- Build target, source list owner, linker/map evidence, flash method, and narrowest verification path.

Assign one owner per peripheral, IRQ, mutable subsystem, state machine, formatter, and transport. Trust executed code and active build output over stale documentation.

## RTOS Mapping

When RTOS is active or requested, record facts for `embedded-competition-rtos`:

- Kernel/port/config owner, tick source/rate, allocation mode, hooks, and scheduler startup.
- Task name, writable ownership, priority, activation, period/deadline, initial stack with explicit unit, and ready/fault behavior.
- Queue, notification, mailbox, snapshot, event, semaphore, and mutex producer/consumer ownership.
- Shared mutable state, critical sections, owner-command routes, and versioned read-only snapshots.
- IRQ priority, `...FromISR()` use, and `SysTick/PendSV/SVC` ownership.
- Linked Flash/RAM plus runtime stack, task-age, CPU, deadline, and drop evidence.

Do not invent or normalize task count, priority, stack, or IPC policy here.

## Goal And Contest Triage

Derive known facts from the requirement and project. Ask only questions that change scoring behavior, hardware enablement, state transitions, safety/stop behavior, protocol compatibility, resource architecture, or verification. Use a conservative assumption for non-blocking gaps and state it.

Before recommending structural work, state:

- Score/reliability/debugging impact.
- Fastest field proof.
- Main implementation/timing/hardware risk.
- Simplest fallback.
- Unsafe or rejected integration point and why.

Challenge work that adds architecture without improving scoring, reliability, tuning speed, or verification confidence.

## PROJECT.md Contract

Read `references/project-map-contract.md` when creating or materially updating `PROJECT.md`.

Keep the map current and under 200 lines when practical. Record facts valid now, replace stale facts, and keep plans, rejected options, reasoning, progress logs, chat summaries, and long TODOs out. Use detailed state-machine or protocol documents only as indexed sources, not duplicated content.

Update the map when ownership, hardware, active modules, runtime topology, protocols, build/flash path, or verification facts change. Do not churn it for threshold tuning or local code changes that preserve those contracts.

## Mapping Closure

- Use this skill for a full map when onboarding, facts are missing/stale, or ownership/integration is unclear.
- After authorized implementation, the active implementation skill must compare the diff with `PROJECT.md` and incrementally update only affected hardware, ownership, active-module, runtime/task, stable protocol, build, or verification facts.
- Incremental backfill does not require loading or rerunning this full mapping skill when the remaining map is valid.
- If the implementation exposes broader stale or contradictory map facts, stop the backfill and use this skill for a focused remap.
- Leave `PROJECT.md` unchanged for tuning trials, rejected values, local fixes, comments, formatting, or internal refactors that preserve mapped contracts.

## Peripheral And Generator Gate

- Treat active CubeMX/SysConfig/generated peripheral files as the initialization source of truth.
- Keep application behavior, protection, formatting, and protocols outside generated ownership.
- Do not duplicate handles, MSP/init functions, IRQ handlers, clock setup, or full peripheral initialization.
- Check exactly one owner before changing ADC, TIM/HRTIM, UART, GPIO, DMA, NVIC, RCC, or shared IRQ groups.
- If required generated files are missing, stop instead of hand-writing replacements.

Read `references/cubemx-workflow.md` only when STM32 CubeMX owns a touched peripheral or the `.ioc` must change.

## Verification

Choose the narrowest useful proof:

- Build/map: ownership, source inclusion, memory, kernel symbols, and generated boundaries.
- Host test/replay: pure logic, state machines, parsers, protocols, PID, and transforms.
- Serial smoke: command, telemetry, and transport paths.
- On-board: motors, sensors, timers, PWM, DMA, encoders, IMU, camera, disconnect, safety, and timing.
- RTOS: stack high-water, task age/load, deadline misses, queue drops, ISR handoff, and worst-load control timing.

Do not claim hardware evidence that was not run.

## Output

Report the current objective, acceptance boundary, hardware/module/runtime ownership, integration point, unresolved blocking facts, verification path, and fallback. For implementation, add what changed, what was preserved, what was verified, and the exact remaining hardware checks.
