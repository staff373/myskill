# State-Machine Implementation Patterns

Use these patterns only when implementation detail is needed. Adapt names and APIs to the current project.

## Contents

- [Compact C Module](#compact-c-module)
- [Event And RTOS Boundary](#event-and-rtos-boundary)
- [Line And Lap Progress](#line-and-lap-progress)
- [Turn Controller](#turn-controller)
- [Calibration Or Action Sequence](#calibration-or-action-sequence)
- [Lifecycle Capture](#lifecycle-capture)

## Compact C Module

```c
typedef enum
{
    XXX_STATE_IDLE = 0,
    XXX_STATE_RUNNING,
    XXX_STATE_FINISHED,
    XXX_STATE_ERROR
} Xxx_State_t;

typedef struct
{
    Xxx_State_t state;
    uint32_t state_ms;
    uint32_t sequence;
    uint8_t stop_reason;
} Xxx_Snapshot_t;

static Xxx_State_t g_state = XXX_STATE_IDLE;
static uint32_t g_state_enter_ms;
static uint32_t g_sequence;

static void Xxx_EnterState(Xxx_State_t next, uint32_t now_ms)
{
    if (next == g_state)
    {
        return;
    }
    /* Capture required exit context before changing state. */
    g_state = next;
    g_state_enter_ms = now_ms;
    g_sequence++;
    /* Establish new-state targets before capturing enter context. */
}

static uint32_t Xxx_StateElapsedMs(uint32_t now_ms)
{
    return (uint32_t)(now_ms - g_state_enter_ms);
}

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
        else if (Xxx_StateElapsedMs(now_ms) >= XXX_TIMEOUT_MS)
        {
            Xxx_ApplySafeOutput();
            Xxx_EnterState(XXX_STATE_ERROR, now_ms);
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

Keep state code short, extract state-specific helpers when needed, and isolate pure guards/transforms for host testing.

## Event And RTOS Boundary

- Queue ordered discrete events; do not queue sampled values that are better represented by a latest snapshot.
- Include event type, producer timestamp, sequence, and only required payload.
- Define whether queue full rejects newest, drops oldest, coalesces, or forces safe action.
- Use a one-element overwrite mailbox for the latest motion target.
- Keep the state module unaware of queue handles; let the owner task translate queue/snapshot data into calls.

## Line And Lap Progress

- Count completed corners after a completed turn, not while sensors still see the corner.
- Prefer a stable boundary such as `TURNING -> RECOVER_LINE`.
- Count four valid completed corners per lap only when the project map defines a square track.
- Expose state, corner/lap progress, target, elapsed time, sensor summary, and recent stop/error reason only when useful.

## Turn Controller

- Reject invalid direction or unavailable/stale IMU before starting.
- Accumulate angle using fresh samples and a wrap-safe representation.
- Stop on target, timeout, cancellation, or IMU loss through the motion owner.
- Expose active/profile, target, progress, current yaw/rate, timeout, and completion reason as required.

## Calibration Or Action Sequence

- Model meaningful physical phases as states.
- Put a timeout on each hardware wait.
- Separate command acceptance from sequence completion.
- Expose current phase, progress, dependency validity, and last failure reason.

## Lifecycle Capture

Logical transition context may use:

```text
EXIT  seq=<n> state=<current> next=<next> reason=<cause> state_ms=<dwell> <exit_context>
ENTER seq=<n> state=<next> from=<current> <enter_context>
```

Adapt this to the existing protocol. Queue/drop a paired transition atomically when orphan edges would be misleading.
