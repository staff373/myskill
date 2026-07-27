---
name: embedded-state-machine
description: Design, implement, review, or refactor explicit embedded C state machines for bare-metal or RTOS-first contest firmware. Use when behavior has named states/phases, guarded transitions, ordered events, action completion, timeouts, retries, start/stop/fault paths, MissionTask ownership, or state transition telemetry. Supports STM32, MSPM0, ESP32, robot motion, line-following, sensors, IMU/camera flows, and calibration sequences. Do not use for simple parameter changes, ordinary sensor fields, RTOS task-topology design, or logic without meaningful state transitions.
---

# Embedded State Machine

Keep contest behavior explicit, observable, host-testable, and independent of hardware initialization or scheduler mechanics.

## Core Contract

- One owner module and one execution owner mutate the machine.
- Use typed states and one centralized transition path.
- Advance with non-blocking time and bounded work.
- Expose start/stop/status plus only necessary parameter APIs.
- Define complete normal, timeout, cancellation, user-stop, and fault coverage.
- Keep hardware access behind existing application/BSP public APIs.
- Keep callbacks/ISRs to capture and wakeup; defer decisions to the owner loop/task.
- Do not create task-per-state actors, generic event buses, code generators, or state-engine frameworks unless already required by the project.

## Coordination

- Read `PROJECT.md` and its state-machine detail link first when present.
- Use `embedded-competition-map` when owner module, hardware boundary, protocol owner, or integration point is unclear.
- Use `embedded-competition-rtos` when owner task, event queue, mailbox, snapshot, priority, or RTOS completion semantics are unclear.
- Use `embedded-telemetry` only when stable status fields, lifecycle events, freshness, or wire output must be added or changed.
- Do not invoke RTOS or telemetry skills merely because the project has tasks or existing status output.

## Edit And Preview Boundary

For discussion, review, or design, stay read-only. Edit source only when the latest request explicitly asks to implement or modify it; acknowledgements such as `继续`, `可以`, or `按建议来` are not code authorization.

Read `references/html-preview.md` only when a detailed state overview exists or the user explicitly requests an HTML preview. Preview artifacts do not authorize source edits.

## Design Workflow

Before changing a nontrivial machine:

1. Confirm owner module/task, inputs, outputs, time source, and safe-stop API.
2. List states and define what each state owns or commands.
3. List ordered events, sampled conditions, guards, timeouts, and cancellation sources.
4. Cover every state/event combination that can alter behavior, including invalid and stale dependencies.
5. Define entry, polling, exit, completion, timeout, and fault actions where they matter.
6. Define public APIs and the read-only status snapshot.
7. Select only the lifecycle context needed to prove runtime transitions.
8. Choose host, build, serial, and on-board verification.

For implementation patterns and compact C examples, read `references/implementation-patterns.md`.

## Execution Contract

Prefer a kernel-independent application interface:

```c
void Xxx_Init(void);
void Xxx_Poll(uint32_t now_ms);
uint8_t Xxx_Start(uint32_t now_ms);
void Xxx_Stop(uint32_t now_ms);
void Xxx_GetSnapshot(Xxx_Snapshot_t *snapshot);
```

Add `HandleEvent()` only when ordered discrete events exist. Pass monotonic `now_ms` or use the project's explicit time provider; do not hard-code a HAL tick into pure logic.

Rules:

- Never scatter direct state assignments; use the centralized transition helper.
- Capture exit context before exit actions destroy it and enter context after new-state targets are established.
- Use unsigned elapsed-time arithmetic for wrap-safe timeouts.
- Count progress at stable transition boundaries, not noisy raw edges.
- Return quickly and never use blocking delays inside workflow logic.
- Separate command acceptance, owner application, physical completion, timeout, cancellation, and fault.
- Apply safe output immediately on stop/fault through the owning control API.

## RTOS Integration

- Let one Mission/action owner task call mutating APIs and `Poll(now_ms)`.
- Feed ordered events through a bounded queue with defined overflow and emergency-stop precedence.
- Read sensor/control/link state through coherent versioned snapshots with publish time and validity.
- Publish the latest motion/action intent through an overwrite mailbox or explicit owner command.
- Keep FreeRTOS handles out of the pure state-machine module where practical.
- Publish one coherent read-only machine snapshot; status/Comm tasks must not inspect partially updated private state.
- Do not hold a mutex across state actions, delays, formatting, transport, or driver calls.

## Contest Behavior Rules

- Put a timeout on every phase waiting for hardware, motion, communication, calibration, or a sensor boundary.
- Reject invalid start conditions before commanding outputs.
- Preserve the original state and a distinct stop/fault reason when entering a terminal safe state.
- Do not interpret missing/stale communication as a positive physical event.
- Keep one physical action owner; Mission requests motion but does not write PWM, GPIO, UART, or timer registers.
- For reusable line, turn, lap, and calibration patterns, read `references/implementation-patterns.md`.

## Observability

A nontrivial machine snapshot should answer:

- active state and state age;
- progress and remaining target;
- dependency validity/freshness that blocks progress;
- last event/transition cause;
- normal completion, timeout, user-stop, cancellation, or fault reason.

Use lifecycle output only for real runtime transitions. Ordinary IMU, sensor, actuator, and link fields do not need old/new pairs. Centralize transition capture, pair useful `EXIT/ENTER` context with one sequence when the local protocol permits it, and drain from a non-blocking owner/transport context. Use `embedded-telemetry` for final names and wire compatibility.

## Reject These Shapes

- Loose flags replacing explicit states.
- Multiple tasks or modules mutating one machine.
- One RTOS task per state.
- Progress counted from noisy raw detection rather than a stable completion boundary.
- Mutable cross-task reads instead of a coherent snapshot.
- State changes inside ISR, HAL callback, parser, generated code, or BSP.
- Hidden stop reason, timeout, dependency freshness, or completion status.

## PROJECT.md Backfill

Before finishing authorized implementation, update only affected map facts when state-machine owner/task, public API, main behavior summary, detail-document index, runtime integration, stable observation boundary, or verification path changed. Put detailed states/transitions in the indexed state-machine document, not `PROJECT.md`. Leave the map unchanged for threshold/delay tuning, internal helper changes, or bug fixes that preserve the public behavior shape. A full remap is unnecessary unless broader map facts are stale or conflicting.

## Verification

- Host: transition table, event order, timeout wrap, counters, parameter bounds, stop/fault, and pure logic.
- RTOS contract: owner command completion, event overflow, snapshot coherence/freshness, mailbox overwrite, and emergency-stop precedence.
- Build: integration, generated ownership, warnings, and active source list.
- Serial: start/stop/status/get/set and lifecycle order where used.
- On-board: actual motors, sensors, IMU/camera, timing, disconnect, timeout, and safe outputs.

Do not claim hardware verification unless it was run.

## Output

For design/review, report owner, states, events/guards, complete transitions, actions/timeouts, APIs/snapshot, necessary lifecycle context, and verification. For implementation, report changed behavior, preserved ownership/protocol, completed checks, and exact remaining hardware evidence.
