---
name: embedded-competition-rtos
description: Design, build, review, or repair the RTOS runtime architecture of embedded competition firmware. Use when a new STM32, MSPM0, or ESP32 FreeRTOS/CMSIS-RTOS baseline needs task topology, unique-writer ownership, priorities/deadlines, static IPC, ISR-to-task handoff, memory/stack budgeting, scheduler startup/fault handling, or RTOS diagnostics; also use when those existing contracts must change or are failing. Do not use for ordinary Mission states, telemetry fields, module logic, or tuning when the established RTOS topology remains valid.
---

# Embedded Competition RTOS

Build the smallest RTOS runtime that improves contest reliability, iteration speed, and field diagnosis without turning the firmware into a framework project.

## Core Job

Do these jobs in order:

1. Recover the contest acceptance path, hardware ownership, and timing requirements.
2. Partition the minimum task set by real-time class and unique writer.
3. Define every cross-task command, event, mailbox, snapshot, and ISR handoff.
4. Budget static memory, stack, CPU time, and serial load before implementation.
5. Implement bounded startup, scheduling, fault, and safe-stop behavior.
6. Expose only the RTOS diagnostics needed for field verification.
7. Prove the build, ownership, timing, and worst-case on-board behavior.

## RTOS-First Contest Default

- For a capable target and a new contest project, start from an RTOS runtime unless the user explicitly forbids it or measured memory/timing constraints make it unsuitable.
- Do not make `bare metal or RTOS?` a routine design question when the project goal is already RTOS-first.
- Treat RTOS as the execution architecture, not the scoring feature. Keep the shortest working scoring path and a safe fallback.
- Use the fewest tasks that create real ownership or timing separation. Do not create a task for every module, peripheral, state, or command.
- Keep sub-millisecond sampling, commutation, capture, and DMA service in timer/peripheral hardware and short ISRs when task latency is unsuitable.
- Prefer static allocation and bounded work. Contest firmware must not depend on an unbounded heap, queue, wait, parser, logger, or retry loop.
- Do not copy one reference task count into every project. Derive the topology from this project's timing domains and owners.

## Coordination

- Use `embedded-competition-reviewer` first when the scoring target, hardware feasibility, or next proof is unclear. A capable greenfield project may still keep RTOS as its baseline.
- Read the current `PROJECT.md` first. Use `embedded-competition-map` only when target, generated-code boundary, peripheral/IRQ ownership, build path, modules, or verification facts are missing or stale.
- This skill owns task topology, task priorities, RTOS object ownership, ISR handoff, static runtime allocation, scheduler startup, and RTOS health.
- Use `embedded-state-machine` for Mission or action behavior after its owner task and event/output contracts are established here.
- Use `embedded-telemetry` for stable field names, validity, freshness, stream/event shape, and wire compatibility. This skill decides which RTOS health facts are required, not their project-local wire spelling.
- Use `agent-mcu-tuner` only after owner-task command completion and telemetry freshness are observable.
- Use `maixcam-vision-competition` for MaixCAM behavior and protocol meaning. Route MCU-side vision input through the communication owner and a bounded Mission-facing contract.
- If the request is discussion, review, or architecture comparison, stay read-only. If the user clearly asks to build or implement the RTOS project, proceed after the runtime contract is complete.

## Narrow Read Order

Read only the active project paths:

1. `PROJECT.md`, contest requirements, and current acceptance checks.
2. Build/generator entrypoints: `*.ioc`, `*.syscfg`, `CMakeLists.txt`, `FreeRTOSConfig.h`, `app_freertos.*`, CMSIS-RTOS files, linker command files, and map/link reports.
3. `main()` and scheduler startup.
4. Application, control, sensor, communication, UI/diagnostic, and state-machine public headers.
5. UART, DMA, timer, GPIO, encoder, and sensor ISR/callback dispatch.
6. Existing queues, notifications, event groups, semaphores, mailboxes, shared globals, snapshots, and command routes.
7. Build, host-test, serial-smoke, and hardware verification paths.

Read `references/rtos-contract.md` whenever designing, implementing, or reviewing the RTOS runtime contract.

## Task Topology

Partition by deadline and unique writer, not directory count.

Common roles are:

- `ControlTask`: highest application priority for bounded control/action advancement and actuator-owner commands.
- `SensorTask`: periodic or interrupt-woken acquisition, filtering, and sensor snapshots.
- `CommTask`: bounded parsing, protocol/link service, and command routing; never owns control state.
- `MissionTask`: contest state machine, event consumption, and latest motion/action intent.
- `UiDiagTask`: low-priority display, LEDs, diagnostics, and rate-limited debug output.

Merge roles when their timing and ownership are compatible. Split a role only when measured blocking, deadline, or ownership requirements justify it.

For every task:

- Define owner data and writable APIs.
- Define activation: periodic deadline, queue, notification, or bounded mixed wait.
- Define priority from deadline and safety consequence.
- Define period/deadline and bounded work per activation.
- Define stack in words and bytes; never leave the unit implicit.
- Define initialization dependency, ready state, and failure behavior.
- Prohibit unconditional busy loops and indefinite waits on optional devices.

## Cross-Task Contract

Use the narrowest primitive that matches the data semantics:

- Command queue: request another owner to mutate its state.
- Event queue: preserve discrete events that must be processed in order.
- Single-element overwrite mailbox: publish only the latest target or intent.
- Versioned read-only snapshot: share current status without cross-task writes.
- Task notification: wake or coalesce work when payload history is unnecessary.
- Mutex: protect a truly shared resource that cannot have one owner; do not use a mutex to avoid choosing ownership.

For every boundary, define producer, consumer, payload, depth, timeout, overflow/drop policy, sequence lifecycle, freshness, and whether success means queued, applied, completed, or transmitted.

Do not let tasks call another owner's writable API directly. Keep manual/emergency stop bounded and higher precedence than ordinary queued work.

## ISR And Kernel Ownership

- Keep ISR work to hardware service, timestamp/byte/sample capture, counters, and bounded task wakeup.
- Call `...FromISR()` only after verifying the IRQ priority is legal for the active FreeRTOS port and configuration.
- Define exactly one owner for every IRQ handler and shared interrupt group.
- Let the RTOS port own `SysTick`, `PendSV`, and `SVC` when required. Do not retain a second bare-metal timebase handler.
- Move parsing, formatting, floating-point control, state transitions, retries, and blocking I/O into task context.
- Define whether notification coalescing is acceptable; use a queue/counter when every occurrence matters.

## Memory And Timing Budget

- Read the current linker/map report before choosing the topology.
- Default tasks, queues, semaphores, and buffers to static allocation.
- Budget kernel objects, Idle/Timer tasks when enabled, all task stacks, queues, protocol buffers, driver buffers, and diagnostic storage.
- Keep stack estimates separate from measured high-water marks. Require on-board high-water evidence before reducing initial stacks or declaring headroom sufficient.
- Measure or bound blocking driver calls, critical-section duration, queue copy cost, formatter cost, and worst-case work per task activation.
- Keep control deadline misses, queue drops, and task starvation observable.
- Set project-specific Flash/RAM/headroom limits. Do not impose a universal percentage without the target and contest load.

## State Machine Integration

- Keep state-machine logic as a pure application module where practical.
- Let one owner task call `HandleEvent()` and `Poll(now_ms)`; do not make each state an RTOS task.
- Feed sensor/link data through immutable snapshots or explicit events.
- Publish motion/action intent through an owner command or latest-value mailbox.
- Separate command acceptance, owner application, physical completion, timeout, and cancellation.
- Preserve centralized transitions and state lifecycle capture from `embedded-state-machine`.

## RTOS Observability

Require the smallest useful subset of:

- scheduler/runtime state, ready mask, and latched fault;
- per-task priority, state, CPU share, stack high-water/free words, last-run age, and deadline misses;
- queue/mailbox overflow, drops, stale snapshots, owner timeouts, and rejected commands;
- ISR or link overflow when it explains missed work.

Keep continuous diagnostics off or rate-limited unless the project requires them. Use `embedded-telemetry` to preserve command and field naming conventions.

## Implementation Boundaries

- Keep generated peripheral initialization with CubeMX, SysConfig, or the active generator.
- Keep scheduler/runtime ownership in a small RTOS layer such as `rtos/app_freertos.*`, contracts, diagnostics, and hooks.
- Keep reusable drivers and application modules independent of FreeRTOS where practical; adapt them at the task boundary.
- Do not duplicate HAL/DriverLib handles, IRQ handlers, scheduler exceptions, or peripheral initialization.
- Do not hide task ownership behind generic service locators, event buses, or RTOS wrapper frameworks.

## PROJECT.md Backfill

Before finishing authorized implementation, compare the runtime diff with the current `PROJECT.md`. Incrementally update only changed task ownership/topology, priorities or activation contracts, IPC/ISR ownership, allocation mode, startup/fault behavior, linked resource facts, diagnostics, build, or verification paths. Do not rerun a full map when other facts remain valid; use `embedded-competition-map` only if the map is missing, stale beyond the change, or contradictory.

## Verification

Use this order:

1. Contract check: every writable subsystem, task, IPC object, IRQ, and kernel exception has one owner.
2. Static check: no task-per-module/state, unbounded wait, dynamic allocation without budget, or cross-owner writable call.
3. Clean build: no errors/warnings; active target contains the intended kernel objects and runtime sources.
4. Map/link check: Flash/RAM usage, stack reservations, selected backends, and `SysTick/PendSV/SVC` ownership are correct.
5. Host test: pure state machines, protocols, queue payload semantics, sequence wrap, timeout, and drop policy.
6. Serial smoke: legacy commands still work; RTOS ready/fault/task diagnostics are bounded and compatible.
7. On-board stress: worst communication/vision/UI load while control runs; measure stack high-water, task age, deadline misses, queue drops, safe stop, disconnect, and recovery.

Do not claim timing, stack, or hardware verification from a successful build alone.

## Output

For design/review, report contest timing/safety, task ownership/priorities, IPC/ISR, static memory/stacks, startup/fault/safe-stop, diagnostics, boundaries, and verification. For implementation, report changed runtime objects/adapters, preserved peripheral/protocol/state-machine behavior, completed build/map/host/serial checks, and exact remaining stack/deadline/overflow/disconnect/safe-stop hardware evidence.
