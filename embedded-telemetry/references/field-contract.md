# Field Contract

Read this reference when adding, renaming, or reusing stable telemetry fields.

## Contents

- [Naming Decision](#naming-decision)
- [Semantic Vocabulary](#semantic-vocabulary)
- [Contract Fields](#contract-fields)
- [State Lifecycle Context](#state-lifecycle-context)
- [Field Admission Check](#field-admission-check)

## Naming Decision

Before choosing a name:

1. Search active formatters, parsers, structs, protocol docs, and consumers.
2. Group current names by owner and meaning.
3. Reuse the established name when the meaning matches.
4. Reject a proposed alias when only spelling, unit notation, or output mode differs.
5. Create one new name only when the meaning is genuinely new.

Use `(owner, name)` as the design identity. If a line is already scoped by `TRACK`, `IMU`, `VISION`, or another module tag, prefer `state`, `valid`, or `age` over repeating `track_state`, `vision_valid`, or `imu_age` unless the project already uses prefixed keys.

Keep the same name in query, stream, event, logs, tests, and consumer configuration. Do not emit old and new aliases together unless an explicitly approved migration requires it.

Preserve local conventions:

- Command and parameter token case.
- `snake_case`, compact abbreviations, or positional field style.
- Unit suffix practice.
- Boolean values such as `0/1` versus named enums.
- Coordinate tuples versus separate axis fields.
- Counter names such as `rx`, `ok`, `bad`, and `drop`.

Do not rename legacy fields solely to add unit suffixes. Record the unit in the contract. For a new measurement, follow the dominant local convention and avoid creating both suffixed and unsuffixed forms.

## Semantic Vocabulary

These are semantic distinctions, not mandatory wire spellings:

| Concept | Meaning |
|---|---|
| `state` | Primary runtime state |
| `phase` | Substage inside a state or controller |
| `mode` | Selected operating strategy or task mode |
| `valid` | Current sample/result is usable |
| `online` | Producer/link is currently alive |
| `age` / `age_ms` | Time since the accepted update, using the project's established spelling |
| `seq` | Locally scoped sample, frame, command, or event sequence |
| `reason` | Cause of a nonterminal transition when the project has no established equivalent |
| `stop` | Terminal completion/stop reason |
| `err` | Fault/error code or category |
| `state_ms` | Time spent in the current/exited state |
| `elapsed` / `elapsed_ms` | Overall operation time, using the established spelling |

Do not use `phase` as a synonym for `state`, `err` as a synonym for `stop`, or `valid` as a synonym for `online`.

For composite producers, scope `valid`, age, and sequence to the data they actually prove. An angle-frame age must not imply that an independently updated gyro field is fresh. Add per-channel freshness only when the consumer needs it or field evidence shows the combined health signal is misleading.

Document every sequence domain: what increments it, which messages share it, when it resets, how it wraps, and how consumers match it. Do not reuse a "last command" sequence as a continuous stream sequence unless that lifecycle is explicitly valid.

## Contract Fields

The contract describes fields for engineers and tools. It is not transmitted with every sample.

| Property | Requirement | Meaning |
|---|---|---|
| `name` | Required | Exact stable wire/schema key or positional schema name |
| `owner/source` | Required | Module that owns meaning and the concrete producer/API |
| `meaning` | Required | One unambiguous sentence; include polarity or reference frame when relevant |
| `type` | Required | Wire/logical type, signedness, width, enum, tuple, or string constraints |
| `unit` | Required | Physical unit, count, enum, boolean, raw code, or `N/A` |
| `scale` | Conditional | Fixed-point, packed, normalized, or raw-to-physical conversion |
| `valid_when` | Required for dynamic data | Conditions under which the value may be consumed; otherwise `N/A` |
| `stale_after_ms` | Conditional | Maximum acceptable age for asynchronous sensor/link data |
| `update_condition/rate` | Required | Event boundary, producer update, query snapshot, or bounded sample rate |
| `output_mode` | Required | Snapshot, lifecycle event, periodic stream, fault/health event, or board frame |
| `consumer` | Required | Human, MCU module, PC parser, tuner, logger, or safety logic |
| `safety_relevance` | Required | `none`, `diagnostic`, `control`, or `safety` |

Use `N/A` rather than inventing freshness or scale for static configuration, state enums, and monotonic counters.

For asynchronous data, verify that `stale_after_ms` is compatible with the producer's nominal period, worst expected jitter, recovery behavior, and any deliberately faster control-validity timeout. Do not infer the timeout from a convenient round number.

## State Lifecycle Context

Old/new context applies only to useful state-machine transitions, not to every telemetry field.

Use one logical transition sequence and two compact edges when the project can support them:

| Edge | Core context | State-specific context |
|---|---|---|
| `EXIT` | sequence, current state, next state, reason, dwell time | final progress, terminal measurement, timeout, stop/fault cause, last output |
| `ENTER` | same sequence, new state, previous state | selected target, dependency validity, initial measurement, configured limit |

Typical context is two to six state-specific values. Do not copy the complete status line into both edges.

Capture `EXIT` before exit actions overwrite context. Capture `ENTER` after the new state initializes its targets and starting values. A hard reset or crash may prevent a paired edge; represent that through the project's reset/fault mechanism instead of fabricating a transition.

## Field Admission Check

Admit a new stable field only when all answers are concrete:

- What field-debugging or verification question does it answer?
- Which owner can produce it without violating module boundaries?
- Which consumer will read it?
- When is it valid or stale?
- Why can no existing field answer the same question?
- Which output mode and rate are sufficient?

Reject fields added only for completeness, speculative future use, or another spelling of existing data.
