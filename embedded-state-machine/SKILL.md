---
name: embedded-state-machine
description: Design, implement, review, or refactor lightweight embedded C state machines for bare-metal or RTOS-first STM32, MSPM0, ESP32, and MCU contest firmware. Use for robot motion, line-following, sensors, UART/Bluetooth commands, IMU/camera flows, startup, calibration, timeouts, laps, start/stop behavior, MissionTask-owned event processing, action completion, and state enter/exit telemetry that must stay observable and host-testable without scattered flags, task-per-state designs, callback business logic, or duplicate peripheral initialization.
---

# Embedded State Machine

Use this skill to keep embedded application behavior explicit, observable, and testable without adding a heavy framework.

## Core Rules

Create or review state machines with:

- One clear owner module.
- One execution owner: one main-loop path or one RTOS task mutates the machine.
- Typed states and centralized transitions.
- Non-blocking timing.
- Public start/stop/status APIs.
- Serial-observable progress and failure reasons.
- The narrowest useful verification loop.

Do not introduce QP, UML generators, generic event buses, task-per-state actors, generic engines, or code generation unless the project already uses them or the user explicitly asks. In an RTOS-first project, use one owner task and bounded queues/snapshots rather than avoiding RTOS integration.

## Coordination

- If `PROJECT.md` exists, read it before designing.
- If `PROJECT.md` links a state-machine overview such as `docs/state_machines.html`, read that overview before opening implementation files.
- If ownership or integration point is unclear, use `embedded-competition-map` first.
- If task topology, owner-task commands, event queues, mailboxes, snapshots, timing priority, or RTOS diagnostics are unclear, use `embedded-competition-rtos` before integrating the machine.
- When adding or changing stable STATUS fields, streams, transition lifecycle events, validity/freshness rules, or wire names, use `embedded-telemetry` after state ownership and transitions are clear.
- Application state machines belong in `app_*` modules by default and remain kernel-independent where practical.
- BSP/driver modules own hardware primitives, not contest behavior.
- In a superloop, `main.c` should call `Xxx_Init()` and `Xxx_Poll(now_ms)` only. In an RTOS project, `main()` starts the runtime and the single owner task calls the state-machine APIs.
- HAL callbacks and ISRs should collect bytes, timestamps, or hardware events, then defer decisions to the owner loop/task.
- Serial/Bluetooth command modules should call public APIs only in the same owner context; otherwise they must enqueue a bounded command/event for the owner task.
- State-machine modules may start/stop hardware through existing app or BSP APIs, but must not own CubeMX-generated clock/GPIO/MSP/NVIC/peripheral initialization.

## Overview Files

Use `PROJECT.md` as a short index and `docs/state_machines.html` as the detailed current overview when the project has more than a tiny state machine.

Before changing a nontrivial state machine:

1. Read `PROJECT.md`, especially `## 状态机总览` if present.
2. If an HTML overview exists, read it before implementation files.
3. Read the owner module header, then only implementation paths needed to confirm current states, APIs, and transition owner.
4. If the overview conflicts with executed code, trust the code for the edit and update the overview after behavior changes.

Update the overview only when the behavioral contract changed:

- States were added, removed, renamed, or repurposed.
- Key transitions, completion boundaries, timeout/error behavior, or stop reasons changed.
- Public start/stop/status/parameter APIs changed.
- STATUS fields needed for field debugging changed.
- Ownership or integration points moved between modules.

Do not update the overview for pure threshold tuning, constant changes, local bug fixes, formatting, or comments that do not change behavior shape.

Keep `PROJECT.md` short:

```text
## 状态机总览
detail: docs/state_machines.html
module: app_track - line-following owner; STATUS exposes state/laps/corners/elapsed/error.
```

## HTML Preview Gate

If the user asks for a state-machine HTML preview, create or update `docs/state_machines.html` as a text-first observation page. Prefer Chinese explanatory text for user-facing descriptions unless the project uses another language.

Do not generate state-transition diagrams, DOT, Graphviz, SVG diagrams, Mermaid, canvas, or arrow-line topology diagrams.

Keep agent reasoning, recommendations, generation notes, self-checks, tutorials, and process text out of the HTML.

Keep HTML previews concise: include only sections needed to observe the current state machine, transitions, guards, events, and immediate inputs. Omit adjacent implementation, validation, project-management, or design material unless the user explicitly asks for it in the HTML.

Mark preview-only parts as `preview`; HTML preview does not authorize code edits.

Use `authorized` only after the user confirms the preview as an implementation basis. Use `implemented` only for source-backed or completed behavior. Use `unknown` for unclear source or permission. After implementation changes state behavior, backfill the HTML status before finishing.

## Design Gate

Before editing a nontrivial state machine, produce a compact design unless the latest user message clearly authorizes implementation and the design is obvious from current project context.

Vague acceptance such as `按建议来`, `继续`, `可以`, `照这个方向`, `下一步`, `OK`, or `looks good` accepts the direction but does not authorize code edits by itself.

Edit code only when the latest user message clearly authorizes implementation, for example `确认开始改代码`, `开始实现`, `修改代码`, `按这个方案实现`, `apply the patch`, `edit the code`, or `implement this in ...`.

For nontrivial designs, include:

- Owner module.
- State list.
- Event/condition list.
- Complete transition coverage.
- Entry, polling, and exit actions when they matter.
- Public APIs.
- STATUS fields exposed for debugging.
- State-specific `ENTER`/`EXIT` context for runtime transitions when lifecycle telemetry is needed.
- Verification method.

## C Module Shape

Prefer this public interface for application-layer state machines:

```c
void Xxx_Init(void);
void Xxx_Poll(uint32_t now_ms);

uint8_t Xxx_Start(uint32_t now_ms);
void Xxx_Stop(uint32_t now_ms);

Xxx_State_t Xxx_GetState(void);
const char *Xxx_GetStateName(void);

void Xxx_FormatStatus(char *buffer, size_t buffer_size, const char *prefix);
```

Add parameter APIs only when field tuning is needed:

```c
uint8_t Xxx_SetParam(const char *name, float value);
uint8_t Xxx_GetParam(const char *name, float *value);
```

Use a typed enum and centralize transitions:

```c
typedef enum
{
    XXX_STATE_IDLE = 0,
    XXX_STATE_RUNNING,
    XXX_STATE_FINISHED,
    XXX_STATE_ERROR
} Xxx_State_t;

static Xxx_State_t g_state = XXX_STATE_IDLE;
static uint32_t g_state_enter_ms = 0U;

static void Xxx_EnterState(Xxx_State_t next, uint32_t now_ms)
{
    g_state = next;
    g_state_enter_ms = now_ms;
}

static uint32_t Xxx_StateElapsedMs(uint32_t now_ms)
{
    return (uint32_t)(now_ms - g_state_enter_ms);
}
```

`Xxx_Poll(now_ms)` should be the normal runtime advancement path:

```c
void Xxx_Poll(uint32_t now_ms)
{
    switch (g_state)
    {
    case XXX_STATE_IDLE:
        break;

    case XXX_STATE_RUNNING:
        Xxx_RunControl();
        if (Xxx_IsComplete() != 0U)
        {
            Xxx_EnterState(XXX_STATE_FINISHED, now_ms);
        }
        break;

    case XXX_STATE_FINISHED:
        Xxx_ApplyStoppedOutput();
        break;

    case XXX_STATE_ERROR:
        Xxx_ApplySafeOutput();
        break;
    }
}
```

Poll rules:

- Do not scatter `g_state = ...`; use `Xxx_EnterState()`.
- Do not block with `HAL_Delay()` inside workflow logic.
- Use unsigned tick differences for timeouts.
- Count progress on stable transition boundaries, not raw detection edges.
- Keep hardware output calls behind existing app or BSP APIs.
- Keep per-state code short; extract helpers when logic grows.
- Return quickly from `Poll()`.
- Let only the declared loop/task owner call mutating APIs.

## RTOS Integration

Keep the state machine explicit and host-testable while its owner task handles scheduling:

- Use one Mission/action owner task to call `HandleEvent()`, `Start/Stop`, and `Poll(now_ms)`.
- Feed ordered discrete inputs through a bounded event queue. Define overflow and emergency-stop precedence.
- Read current sensor/control/link state through versioned immutable snapshots with publish time and validity.
- Publish only the latest motion/action intent through an overwrite mailbox or explicit owner command.
- Keep FreeRTOS queue/task handles out of the pure state-machine module unless the existing project deliberately couples them.
- Separate command queued, command applied, action physically complete, timeout, cancellation, and fault.
- Publish a read-only state-machine snapshot from the owner task; do not let status/Comm tasks inspect partially updated private state.
- Do not hold a mutex across state actions, transport writes, delays, or driver calls.

## Contest Patterns

Line-following and lap counting:

- Count completed corners after a completed turn, not while sensors still see the corner.
- Prefer a boundary such as `TURNING -> RECOVER_LINE`.
- For square tracks, count 4 valid completed corners as 1 lap unless the project map says otherwise.
- Expose `state`, `corner_count`, `laps_done`, `target_laps`, `elapsed_ms`, sensor summary, and recent stop/error reason.

Turn controllers:

- `Turn_Start(direction)` should reject invalid direction or missing IMU when yaw is required.
- `Turn_Poll()` should stop on target angle or timeout.
- `Turn_Stop()` should leave outputs safe through the motion module.
- Expose `active`, `dir`, `progress`, `target`, `yaw`, `gyro`, and timeout flag.

Calibration or action sequences:

- Model each physical phase as a state.
- Put timeouts on every phase that waits on hardware.
- Separate command acceptance from sequence completion.
- Expose current phase and last failure reason.

## Serial Observability

Every nontrivial state machine should provide a compact status string:

```text
OK TRACK state=LINE_FOLLOW laps=1/5 corners=5 elapsed=4230 sensor=0x04 err=0
```

Status should answer:

- What state is active?
- What progress has been made?
- What target remains?
- Which sensor or dependency is blocking progress?
- Was the last stop normal, timeout, user stop, or error?

Commands request APIs such as `Start`, `Stop`, and `SetParam` through the state owner. Snapshot formatting may occur in the owner or from a copied read-only snapshot; commands and transport tasks do not own private state.

Before adding fields, inventory the project's existing module tags, field spellings, abbreviations, units, query/stream grammar, and consumers. Reuse the same name for the same meaning. Do not introduce module-prefixed aliases when the line is already scoped by the module tag, and do not rename legacy fields merely for style.

Use `embedded-telemetry` for the full field and protocol contract. Keep the state-machine-specific rule narrow:

- Add lifecycle telemetry only for useful runtime state changes, not for every variable update.
- Capture compact `EXIT` context before exit actions and compact `ENTER` context after new-state initialization.
- Link paired edges with one transition sequence when the local protocol permits it.
- Include only the state-specific target, dependency, progress, terminal measurement, timeout, or reason needed to judge the transition.
- Do not require old/new pairs for ordinary IMU, sensor, actuator, or link fields.
- Record transition context centrally, then format or transmit it from normal polling/task context when direct output could block.
- Preserve the existing command syntax and response format; do not impose a universal event command or line shape.

## Challenge Bad Shapes

Challenge a proposed design if it would:

- Replace explicit states with many loose flags.
- Count progress on noisy raw sensor edges instead of stable transition boundaries.
- Put ownership in the wrong module.
- Let several tasks mutate the machine or map each state to a task.
- Read mutable state directly across tasks instead of publishing a coherent snapshot.
- Hide state, progress, or stop reason from status output.
- Block inside `Poll()` or a HAL callback.
- Make verification harder than the current structure.

Give the smallest safer alternative and explain why.

## Verification

Choose the narrowest useful feedback loop:

- Build check: integration and compile-time correctness.
- Host-side test: pure logic, command parsing, counters, transitions, parameter clamping.
- Serial smoke check: `START`, `STOP`, `STATUS`, `GET`, `SET`.
- RTOS contract check: event order/overflow, owner-command completion, snapshot coherence/freshness, mailbox overwrite semantics, and emergency-stop precedence.
- On-board check: motors, sensors, encoders, IMU, camera, PWM, DMA, timing behavior.

When host-side testing is practical, isolate pure logic into helpers that do not require HAL handles. Do not force a large test framework into a contest project.

Do not claim hardware verification unless it was run. State the exact on-board check still needed.

## Output

For nontrivial designs, prefer:

- CLI response: owner module, state list, transition coverage, APIs, STATUS fields, verification, and code-edit gate when needed.
- HTML preview when explicitly requested: `docs/state_machines.html` as a text-first observation page.

If source-code edits are not authorized, do not edit firmware/source files. Create the HTML preview only when the user explicitly requested it.

Implementation output:

```text
已实现：...
已验证：...
仍需硬件检查：...
```
