---
name: embedded-telemetry
description: Design, implement, review, or refactor lightweight task-safe embedded telemetry and serial/Bluetooth observability for bare-metal or RTOS-first STM32, MSPM0, ESP32, MaixCAM, MCU robots, state machines, IMUs, sensors, actuators, vision, control loops, communication links, and RTOS health. Use when adding or changing STATUS/query fields, transition events, periodic streams, task/queue diagnostics, command completion, snapshots, valid/stale semantics, names, units, scales, or producer-side instrumentation while preserving the project's command syntax and wire protocol. Do not use for live tuning when suitable telemetry already exists; use agent-mcu-tuner.
---

# Embedded Telemetry

Keep contest firmware observable without creating a new protocol, a field-name dialect, or a high-rate logging subsystem.

## Core Job

Do these jobs in order:

1. Recover the project's current command, response, and field vocabulary.
2. Identify the exact field-debugging question and consumer.
3. Choose the smallest useful snapshot, lifecycle event, stream, or fault output.
4. Define field semantics before editing emitters.
5. Integrate through the existing owner and transport boundaries.
6. Prove compatibility, timing, and field usefulness.

Do not add telemetry merely because a value exists in memory. Every stable field must answer a concrete debugging, verification, tuning, or safety question.

## Coordination

- Read `PROJECT.md` first when present.
- Use `embedded-competition-map` first when the active project, UART owner, protocol owner, module owner, or generated/user-code boundary is unclear.
- Use `embedded-competition-rtos` first when task ownership, cross-task IPC, snapshot publication, owner-command completion, queue/drop behavior, or required RTOS health facts are unclear.
- Use `embedded-state-machine` for state design and transition coverage; use this skill for the state machine's field contract and lifecycle output.
- Use `maixcam-vision-competition` for vision-domain meaning and board APIs; use this skill for stable telemetry naming, freshness, output mode, and protocol compatibility.
- Use `agent-mcu-tuner` only after the required producer fields and command syntax are confirmed. Do not let tuning invent firmware fields.

## Required Recon

Read narrowly. Inspect the active command parser, status formatters, stream controls, transport writer, line ending, buffer limits, and direct consumers. Search for project-local patterns such as:

```text
FormatStatus  STATUS  STREAM  TRACE  TMON  TMOFF
snprintf      printf  Transmit  WriteLine  Send
valid         online  age     stale       seq
```

Before proposing a field, record:

- Existing module tags and command grammar.
- Existing field spellings, abbreviations, units, enum style, and boolean encoding.
- Query, stream, event, debug, and board-to-board output formats.
- Fixed field order, sequence, checksum, line ending, and parser constraints.
- Producer cadence/jitter versus consumer stale/online timeouts, including channels updated by different frame types.
- Sequence ownership, reset/wrap behavior, and whether command, stream, frame, and event sequences are distinct.
- Current formatter/transport owner and ISR/callback boundaries.
- In RTOS projects, producer task, snapshot owner, formatter task, transport task, IPC path, and whether the observed value is coherent across fields.

Trust the executed parser and formatter over stale documentation. Treat examples, backups, generated output, and unused code as candidates only.

## Field Naming Gate

Read `references/field-contract.md` whenever stable fields are added, renamed, or reused.

Apply these rules before implementation:

- Identify a field by `(owner, name)`; do not encode the owner twice when the module tag already scopes the line.
- Reuse the exact existing name for the same meaning across query, stream, and event output.
- Reject synonyms. Do not add `data_age`, `sample_age_ms`, or `fresh_ms` when the project already uses one field for that meaning.
- Keep `state`, `phase`, and `mode` distinct. Keep transition cause, terminal stop reason, and fault code distinct.
- Preserve project-local case, abbreviations, unit suffix practice, enum tokens, boolean encoding, and coordinate packing.
- Do not bulk-rename legacy fields for style. Document a legacy unit or scale instead.
- Add a new name only when no current field represents the required meaning.
- Extend stable key/value output at the end unless the existing parser explicitly allows reordering.
- Treat positional CSV/binary schemas as protocols, not text formatting; preserve their field order and framing.

If naming remains ambiguous, present the current names, the semantic collision, and one recommended canonical choice before editing.

## Output Modes

Choose only the modes needed by the task:

- **Snapshot/query**: current state, health, progress, dependencies, and last reason. Prefer this default for low-bandwidth field debugging.
- **State lifecycle event**: compact state-machine `EXIT` and `ENTER` context at real runtime transitions.
- **Periodic stream**: time-series values needed for control, sensor, or tuning analysis. Keep it opt-in and rate-limited.
- **Fault/health event**: sparse communication faults, timeouts, overflows, drops, invalidation, or recovery.
- **RTOS health snapshot**: bounded ready/fault, task age/stack/deadline, and queue/drop evidence needed to prove the contest runtime.

Do not turn every snapshot field into a stream and do not turn every variable update into an event.

## State Lifecycle Telemetry

Apply lifecycle telemetry only to nontrivial runtime state transitions. Ordinary IMU, sensor, actuator, and link fields do not require old/new pairs.

For each useful transition, capture a compact pair with one transition sequence:

```text
EXIT  seq=<n> state=<current> next=<next> reason=<cause> state_ms=<dwell> <exit_context>
ENTER seq=<n> state=<next> from=<current> <enter_context>
```

This is a logical contract, not a required wire format. Adapt it to the project's existing `OK/ERR key=value`, `TM ...`, sequenced CSV, or other established protocol.

Rules:

- Emit only when the state actually changes; ignore same-state assignments unless the project defines a meaningful re-entry.
- Capture exit context before exit actions destroy it.
- Capture enter context after the new state's initial values and targets are established.
- Use the same `seq` for the paired edges when the local protocol permits it.
- Select a few state-specific values: target, dependency status, progress, terminal measurement, timeout, stop/fault cause, or output command.
- Do not dump the entire module status on every transition.
- Keep the transition owner centralized. Do not scatter transition telemetry beside arbitrary state assignments.
- Record a compact event structure at the transition boundary and format/drain it later when direct output could block control.
- Count queue overflow or dropped events when buffering is needed.
- Define whether the queue stores a whole transition or individual edges. Never emit an orphan edge after dropping its paired edge.
- Define whether `sent` means accepted by the existing writer, queued, or confirmed by hardware; do not leave the counter ambiguous.

## Field Contract

Define stable fields with the schema in `references/field-contract.md`. The schema is design metadata, not a requirement to transmit metadata with every sample.

At minimum, settle the field name, owner/source, meaning, type, unit, validity, update condition/rate, output mode, consumer, and safety relevance. Define scale and staleness only where applicable.

Do not require a project manifest for a small field set. Produce a compact contract in chat or the user-requested design artifact. Add a project-local catalog only when the project already uses one, the user asks for one, or the field set is large enough to prevent repeated rediscovery.

## RTOS Telemetry Contract

Apply these rules only when an RTOS runtime is active:

- Name the data owner separately from the formatter and transport owners. Do not make CommTask the semantic owner merely because it prints the field.
- Publish coherent read-only snapshots with a version/sequence and publish time when several fields must describe one owner state.
- Define the snapshot copy mechanism and critical-section bound; do not expose partially updated structs across tasks.
- Keep producer cadence separate from query or stream cadence. Compute freshness from the producer publish/sample time.
- For commands, distinguish parser acceptance, queue acceptance, owner application, physical completion, timeout/cancellation, and transport completion. Expose only the stages needed by the consumer.
- For latest-value mailboxes, document overwrite semantics. For ordered queues, document depth, full policy, drop counter, and whether emergency events can displace ordinary events.
- Treat notification coalescing as loss of multiplicity unless a separate counter or queue preserves occurrences.
- Select RTOS health fields from the actual debugging question: ready/fault, priority/state, CPU share, stack free/high-water with explicit unit, last-run age, deadline misses, queue drops, owner busy/timeout, or stale snapshot.
- Keep RTOS diagnostics query-based or rate-limited by default. Do not stream every task field during control trials.

## Implementation Boundaries

- Keep domain meaning and source data with the owner module.
- Reuse existing public snapshot/status APIs and transport writers. In RTOS projects, copy owner-published snapshots rather than reading mutable private state from another task.
- Let the command router use documented public command/query boundaries; do not let it mutate private module state.
- When the router is not the state owner, enqueue a bounded command and correlate the owner result; do not call writable APIs across task ownership.
- Keep byte collection and timestamps in ISR/HAL callbacks. Do not parse, format, allocate, or block there.
- Use fixed-size buffers/queues appropriate to the project. Expose drop/overflow counts when loss matters.
- Default continuous telemetry to off unless the current project explicitly requires an always-on link.
- Preserve control-loop cadence; telemetry must not become the control loop.
- For a blocking writer, bound lines drained per poll/task run and verify worst-case control-loop jitter.
- Keep formatting and blocking transport outside high-priority control/sensor tasks. Bound message copies and drain work per activation.
- Keep debug text separate from machine-consumed board-to-board frames when the current protocol separates them.

## Protocol Compatibility Gate

Read `references/protocol-compatibility.md` whenever commands, response lines, stream controls, field order, framing, or a board-to-board protocol may change.

Never impose universal `TM_ON`, `TM_OFF`, `DAT`, JSON, CSV, or binary commands. Add controls using the active project's grammar. Preserve existing commands, response prefixes, line endings, sequence semantics, and unknown-command behavior.

When a consumer is positional or externally maintained, require a versioned/new message type or verified append compatibility before adding fields.

## Verification

Use the narrowest useful loop, then broaden with risk:

1. Static check: every new field has one meaning, owner, type, unit, validity rule, and consumer.
2. Naming check: no synonym, duplicate owner prefix, unit collision, or query/stream spelling drift.
3. Host test: formatter truncation, parser compatibility, producer-cadence/stale boundaries, snapshot coherence/version wrap, command completion, sequence lifecycle, transition pairing, mailbox/queue loss semantics, rate limiting, and drop counting.
4. Build check: active target compiles without generated-code ownership changes.
5. Serial smoke: old commands still work; new output is off by default where required; line endings and prefixes are unchanged.
6. On-board check: normal, timeout, user-stop, invalid/stale, disconnect/recovery, and overflow paths relevant to the task.
7. Bandwidth/timing check: calculate approximate serial load, queue copy/formatting cost, blocking time, and per-poll/task drain cost; confirm they leave control/debug headroom and do not create deadline misses.

Do not claim hardware verification unless it was run. State the exact remaining on-board checks.

## Output

For design or review, report:

```text
Existing protocol and naming vocabulary
Debugging question and consumer
Field contract
Output mode and rate
State lifecycle context, when applicable
Owner and integration point
Compatibility constraints
Verification and remaining hardware check
```

For implementation, keep the final response compact:

```text
Implemented: ...
Preserved: commands/field names/protocol ...
Verified: ...
Still needs hardware: ...
```
