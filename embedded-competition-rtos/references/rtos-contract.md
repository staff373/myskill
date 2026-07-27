# Competition RTOS Contract

Use these records before implementing or approving a contest RTOS runtime. Keep names and units project-local; omit rows that do not apply.

## Task Record

| Field | Required meaning |
|---|---|
| `task` | Stable task identity |
| `purpose` | Contest-relevant responsibility |
| `owned_state` | Mutable subsystems and writable APIs owned by the task |
| `activation` | Periodic deadline, queue, notification, event, or bounded mixed wait |
| `priority` | Numeric/library priority and ordering rationale |
| `period/deadline` | Required cadence and maximum acceptable response time |
| `budget` | Bounded work or measured worst-case execution time |
| `stack` | Initial words and bytes, then measured minimum free/high-water value |
| `inputs` | Queues, notifications, mailboxes, and snapshots consumed |
| `outputs` | Commands, events, mailboxes, and snapshots produced |
| `ready/fault` | Startup-ready condition and latched failure behavior |

## IPC Record

| Field | Required meaning |
|---|---|
| `name/type` | Queue, notification, overwrite mailbox, snapshot, event group, or mutex |
| `producer/consumer` | Exact owners; include ISR when applicable |
| `payload` | Fixed type and size; avoid pointers without lifetime ownership |
| `depth` | Capacity or single-element semantics |
| `timeout` | Maximum producer/consumer blocking time |
| `overflow` | Reject, drop newest, drop oldest, overwrite latest, coalesce, or force safe action |
| `sequence` | Owner, increment boundary, reset, wrap, and duplicate handling |
| `freshness` | Producer cadence, publish timestamp, stale threshold, and invalidation |
| `completion` | Whether success means queued, applied, physically complete, or transmitted |
| `diagnostic` | Drop, timeout, reject, stale, or high-water evidence exposed |

## ISR Record

| Field | Required meaning |
|---|---|
| `irq` | Vector/shared group identity and unique handler owner |
| `hardware_work` | Flags, FIFO/DR read/write, timestamp, edge/sample counter |
| `task_handoff` | Notification, queue, ring buffer, or none |
| `priority` | Hardware/library priority and `FromISR()` legality |
| `bounded_cost` | Maximum bytes/samples/events handled per entry |
| `overflow` | Hardware and software overflow behavior and counter |

## Memory Record

Record these values from a clean active-target build:

- Device Flash and SRAM capacities.
- Linked Flash and SRAM used/free values.
- `.data`, `.bss`, reserved main/ISR stack, and heap/pool reservations.
- Every task stack in words and bytes.
- TCB, queue, semaphore, event, mailbox, and protocol-buffer allocations.
- Initial headroom target and measured on-board stack high-water values.
- Whether dynamic allocation is disabled; if enabled, exact pool/heap bound and failure path.

Do not estimate final RTOS usage by adding two unrelated project map totals. Rebuild the actual integrated target.

## Runtime Diagnostic Record

Select only the fields needed to prove the contest runtime:

- runtime ready mask and latched fault;
- per-task priority, state, CPU share, stack free/high-water, last-run age, run count, and deadline misses;
- queue depth/high-water when available, overflow/drop, owner busy/timeout, stale snapshot, and rejected command;
- whether ISR time is included in CPU measurements;
- diagnostic window and snapshot age.

Use `embedded-telemetry` for final names, units, validity, rate, and protocol placement.

## Acceptance Gates

1. Every actuator, state machine, parameter set, peripheral, IRQ, and RTOS object has one owner.
2. Control and safety paths do not wait on optional communication, vision, display, or logging.
3. Every task and ISR has bounded work; every wait and retry has a defined timeout or blocking contract.
4. Queue/mailbox/notification loss semantics match the physical meaning of the data.
5. Manual/emergency stop preempts ordinary work and leaves outputs safe.
6. Clean build and map prove the active target, static objects, memory budget, and kernel exception ownership.
7. Host tests prove pure logic and IPC payload semantics where practical.
8. On-board stress proves stack, deadline, overflow, disconnect, recovery, and safe-stop behavior.
