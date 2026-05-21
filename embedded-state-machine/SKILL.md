---
name: embedded-state-machine
description: Design, implement, review, or refactor lightweight embedded C state machines for STM32 HAL, MCU, robot car, line-following, motor-control, sensor, UART, IMU, camera, contest firmware, and application-layer modules such as app_track, app_turn, app_task, app_runner, calibration flows, startup self-tests, recovery flows, and serial command driven workflows. Use when the task involves states, flags, transitions, timeouts, laps, corners, sequences, start/stop behavior, or making firmware logic observable and testable without scattering business logic into main.c, BSP, ISR, or HAL callbacks.
---

# Embedded State Machine

Use this skill to make embedded application logic explicit, observable, and testable without introducing a heavy state machine framework.

## Design Intent

Use a lightweight C pattern for contest firmware where a full framework would be too heavy, but loose flags would make behavior hard to debug.

The goal is to help the agent write state machines that are clear enough for field debugging: one owner module, explicit states, explicit transitions, non-blocking timing, serial status visibility, and narrow verification.

This is not a generic framework skill. Do not introduce QP, UML generators, RTOS actors, event buses, or code generation unless the existing project already uses them or the user explicitly asks.

## Coordination

If `PROJECT.md` exists, read it before designing the state machine.

If `embedded-competition-map` is also relevant, use it first to decide the integration point. Use this skill after the target owner module is known.

Default ownership:

- Application state machines belong in `app_*` modules.
- BSP modules own hardware primitives, not contest behavior.
- `main.c` should call `Xxx_Init()` and `Xxx_Poll()` only.
- HAL callbacks and ISRs should collect bytes, timestamps, or hardware events, then defer decisions to `Poll()`.
- Bluetooth or serial command modules should call public APIs; they should not mutate private state variables.

## Challenge User Proposal

When the user proposes a state-machine design or implementation location, evaluate it before accepting it.

Challenge the proposal if it would:

- Scatter flags instead of using explicit states.
- Count progress on noisy raw detection edges instead of stable transition boundaries.
- Put ownership in the wrong module.
- Hide state, progress, or stop reason from serial status.
- Block inside `Poll()` or a HAL callback.
- Make verification harder than the current structure.

Provide the smallest safer alternative and explain the reason. Do not implement the user's proposed shape just because it is possible.

## Pre-Edit Gate

Before editing a nontrivial state machine, produce a short design and wait for explicit code-edit confirmation unless the latest user message already clearly approved implementation.

Do not treat ambiguous follow-ups as permission to edit code.

Phrases such as `按建议来`, `继续`, `可以`, `照这个方向`, `下一步`, `looks good`, or `OK` mean the user accepts the direction, but they do not authorize code edits by themselves.

Only edit code after the latest user message explicitly authorizes implementation or file changes, for example:

- `确认开始改代码`
- `开始实现`
- `修改代码`
- `按这个方案实现`
- `apply the patch`
- `edit the code`
- `implement this in <specific files/modules>`

If intent is unclear, stay in design mode and ask for explicit confirmation before editing code.

The design must include:

- State list.
- Event or condition list.
- Transition table.
- Entry, polling, and exit actions when they matter.
- Owner module and public APIs.
- Status fields exposed for debugging.
- Verification method.

Keep the design compact. Do not turn it into a PRD.

Transition table format:

```text
From | Condition/Event | To | Action | Verification clue
```

## C Module Shape

Prefer this public interface for an application-layer state machine:

```c
void Xxx_Init(void);
void Xxx_Poll(void);

uint8_t Xxx_Start(void);
void Xxx_Stop(void);

Xxx_State_t Xxx_GetState(void);
const char *Xxx_GetStateName(void);

void Xxx_FormatStatus(char *buffer, size_t buffer_size, const char *prefix);
```

Add parameter APIs only when field tuning is needed:

```c
uint8_t Xxx_SetParam(const char *name, float value);
uint8_t Xxx_GetParam(const char *name, float *value);
```

Use a typed enum for states:

```c
typedef enum
{
    XXX_STATE_IDLE = 0,
    XXX_STATE_RUNNING,
    XXX_STATE_FINISHED,
    XXX_STATE_ERROR
} Xxx_State_t;
```

Keep state changes centralized:

```c
static Xxx_State_t g_state = XXX_STATE_IDLE;
static uint32_t g_state_enter_ms = 0U;

static void Xxx_EnterState(Xxx_State_t next)
{
    g_state = next;
    g_state_enter_ms = HAL_GetTick();
}

static uint32_t Xxx_StateElapsedMs(void)
{
    return (uint32_t)(HAL_GetTick() - g_state_enter_ms);
}
```

## Poll Pattern

`Xxx_Poll()` should be the only place that advances normal runtime behavior.

Use:

```c
void Xxx_Poll(void)
{
    switch (g_state)
    {
    case XXX_STATE_IDLE:
        break;

    case XXX_STATE_RUNNING:
        Xxx_RunControl();
        if (Xxx_IsComplete() != 0U)
        {
            Xxx_EnterState(XXX_STATE_FINISHED);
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

Rules:

- Do not scatter `g_state = ...`; use `Xxx_EnterState()`.
- Do not block with `HAL_Delay()` inside a state machine.
- Use unsigned tick differences for timeouts.
- Put counters on stable transition boundaries, not raw detection edges.
- Keep hardware output calls behind existing app or BSP APIs.
- Keep per-state code short; extract helper functions when logic grows.
- Return quickly from `Poll()`.

## Contest Patterns

For line-following and lap counting:

- Count completed corners after a completed turn, not while the sensor still sees the corner.
- Prefer a boundary such as `TURNING -> RECOVER_LINE`.
- Count 4 valid completed corners as 1 lap for a square track.
- Expose `state`, `corner_count`, `laps_done`, `target_laps`, `elapsed_ms`, and recent error or timeout status.

For turn controllers:

- `Turn_Start(direction)` should reject invalid direction or missing IMU when yaw is required.
- `Turn_Poll()` should stop on target angle or timeout.
- `Turn_Stop()` should leave outputs safe through the motion module.
- Expose `active`, `dir`, `progress`, `target`, `yaw`, `gyro`, and timeout flag.

For calibration or action sequences:

- Model each physical phase as a state.
- Use timeouts for every phase that waits on hardware.
- Separate "command accepted" from "sequence finished".
- Expose the current phase and last failure reason.

## Serial Observability

Every nontrivial state machine should provide a compact status string.

Prefer:

```text
OK TRACK state=LINE_FOLLOW laps=1/5 corners=5 elapsed=4230 sensor=0x04 err=0
```

Status should answer:

- What state is active?
- What progress has been made?
- What target remains?
- Which sensor or dependency is blocking progress?
- Was the last stop normal, timeout, user stop, or error?

Do not make serial commands own the state machine. Commands call APIs such as `Start`, `Stop`, `SetParam`, and `FormatStatus`.

## Verification

Choose the narrowest useful feedback loop:

- Build check for integration and compile-time correctness.
- Host-side test for pure logic, command parsing, counters, state transitions, and parameter clamping.
- Serial smoke check for `START`, `STOP`, `STATUS`, `GET`, and `SET`.
- On-board check for motors, sensors, encoders, IMU, camera, PWM, DMA, and timing behavior.

When host-side testing is practical, isolate pure logic into helpers that do not require HAL handles. Do not force a large test framework into a contest project; a small test file or replay harness is enough.

Do not claim hardware verification unless it was run. Give the exact on-board check the user should perform.

## Anti-Patterns

Avoid:

- Many flags replacing a state enum.
- Business logic in `main.c`.
- Business logic in HAL callbacks or IRQ handlers.
- Serial command handlers directly changing private state.
- BSP depending on contest state.
- Blocking delays inside workflow states.
- State changes spread across many functions without a single entry helper.
- Counters incrementing on noisy raw detection instead of stable transitions.
- A new framework or generic engine for a single small state machine.
- Status output that hides the current state and progress.

## Output Style

For nontrivial designs, do not put a large transition table only in the CLI response.
Prefer a two-level output:

- Keep the CLI response compact: owner module, state list, diagram/document path, status fields, verification, and the explicit code-edit confirmation gate when planning.
- Put the full transition table in a Markdown artifact such as `docs/<module>_state_machine.md` when the workspace has a suitable docs area, or propose that path if no file edit is authorized.
- Include a `mermaid` `stateDiagram-v2` in that Markdown artifact when the state graph has more than three states or when the transitions are hard to scan as text.
- Prefer Markdown tables for state-machine output because users need to scan them quickly in the CLI.
- When explaining state meanings, use columns: `状态 | 含义`.
- When explaining transitions, use columns: `当前状态 | 条件 / 事件 | 下一个状态 | 动作 | 观察点`.
- Keep the Markdown transition table as the source of detail. Use a fenced plain-text transition table only when Markdown rendering is unavailable or the user explicitly asks for plain text.
- Do not replace the required planning content with only a diagram. The diagram is for readability; the table remains the reviewable contract.
- The user must always be able to see the complete transition table in the current answer or in a created/referenced artifact. Do not provide only a summary such as "key transitions" without also giving the complete table location or content.
- If code/file edits are not authorized, do not create the Markdown artifact. Instead, show the complete transition table inline and propose the artifact path for the next edit-confirmed step.
- If file edits are authorized and an artifact is created, the CLI response must include the artifact path and a short note that the complete transition table is inside it.

Compact CLI planning shape:

```text
Owner module: ...
States: ...
Diagram/doc: docs/<module>_state_machine.md (complete transition table inside)
Status fields: ...
Verification: ...
Awaiting explicit code-edit confirmation, for example: `确认开始改代码`.
```

Markdown artifact shape:

````markdown
```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> RUNNING: START accepted
    RUNNING --> FINISHED: complete
    RUNNING --> ERROR: timeout
```

| 当前状态 | 条件 / 事件 | 下一个状态 | 动作 | 观察点 |
| --- | --- | --- | --- | --- |
| `IDLE` | `START` accepted | `RUNNING` | Reset counters | `STATUS state=RUNNING` |
| `RUNNING` | Complete | `FINISHED` | Stop output | `STATUS state=FINISHED` |
| `RUNNING` | Timeout | `ERROR` | Apply safe output | `err=timeout` |
````

When planning small designs, or when no separate artifact is produced:

```markdown
Owner module: ...
States: ...

| 状态 | 含义 |
| --- | --- |
| `IDLE` | ... |

| 当前状态 | 条件 / 事件 | 下一个状态 | 动作 | 观察点 |
| --- | --- | --- | --- | --- |
| `IDLE` | ... | `RUNNING` | ... | ... |

Public APIs: ...
Status fields: ...
Verification: ...
Awaiting explicit code-edit confirmation, for example: `确认开始改代码`.
```

When implementing:

```text
Implemented: ...
Verified: ...
Hardware check still needed: ...
```
