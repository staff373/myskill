# Protocol Compatibility

Read this reference when telemetry work touches serial/Bluetooth commands, status lines, stream controls, field order, framing, or board-to-board messages.

## Inventory First

Confirm the executed path before proposing syntax:

- Command parser and accepted case/spacing.
- Query, start/stop, parameter, and stream-control grammar.
- Response prefixes, module tags, error lines, and unknown-command behavior.
- Line ending, encoding, maximum input/output length, and transport owner.
- Key/value, CSV, fixed-position, binary, checksum, escaping, and sequence rules.
- Producer periods/jitter versus consumer stale and online timeouts.
- Sequence lifecycle for commands, requests, streams, frames, and telemetry events.
- Whether debug text shares the machine-consumed link.
- Existing PC, MCU, GUI, logger, or test consumers.

Capture representative existing request/response transcripts when compatibility matters.

## Preserve Local Grammar

Do not introduce a universal telemetry command family. Extend the active style:

| Existing style | Compatible extension behavior |
|---|---|
| Module text commands such as `MODULE?` and `MODULE STREAM ON/OFF` | Reuse the module token, query marker, response prefix, and `key=value` spelling |
| Short monitor commands such as `GSTAT`, `TMON <ms>`, and `TMOFF` | Reuse the short command family and telemetry line prefix |
| Sequenced directional CSV | Preserve direction header, sequence matching, field order, CRLF, and debug-line separation |
| General text console such as `STATUS`, `GET`, `SET`, and per-module queries | Add adjacent commands only when needed; preserve `OK/ERR` and line framing |

These are observed protocol families, not templates to impose on another project.

## Extension Rules

- Keep all current control, query, tuning, and stop commands valid.
- Preserve exact line endings and response prefixes.
- For stable key/value responses, append fields unless all consumers are known to be order-independent.
- Do not emit two aliases for one value.
- Reuse the same field spelling between snapshots and streams.
- Keep enum and boolean encoding unchanged.
- Preserve sequence domains. Do not reuse a camera-frame sequence as a state-transition sequence unless its scope is unambiguous.
- Do not let a "last command" sequence silently replace a long-lived stream sequence.
- Keep debug text separately prefixed or on a separate UART when the parser relies on that boundary.
- Preserve checksum and escaping coverage when payload length changes.
- For positional CSV or binary frames, add a new message type/version unless verified consumers tolerate an appended field.
- Reject a field addition when it would silently truncate a fixed response buffer.

## Stream Controls

- Default continuous debug streams to off unless the current contract says otherwise.
- Keep the requested period bounded by safe minimum and maximum values.
- Prefer query snapshots for low-frequency inspection and lifecycle events for sparse transitions.
- Track `sent` and `drop` only when those counters answer a real delivery question.
- Avoid queuing unbounded telemetry when the receiver is absent or slow.
- Drain buffered output from normal polling/task context, not ISR/HAL callbacks.
- For blocking writers, define the maximum lines/bytes drained per poll and measure the resulting control-loop delay.
- Define whether `sent` counts queue acceptance, writer handoff, or confirmed hardware completion.
- If `EXIT`/`ENTER` edges are paired, queue/drop them as one transition or otherwise prove that an orphan edge cannot be emitted.

Estimate asynchronous serial load as:

```text
bits_per_second ~= bytes_per_line * lines_per_second * 10
```

Include command responses, event bursts, and framing. Leave explicit headroom for control traffic and field debugging rather than targeting the full nominal baud rate.

## Compatibility Verification

Before declaring success:

1. Replay or smoke the existing command transcript.
2. Confirm old commands, errors, and line endings remain unchanged.
3. Confirm the new mode defaults and rate limits.
4. Verify parser behavior with maximum-length lines and partial input.
5. Verify producer cadence against stale/online timeouts, including channels updated by different frame types.
6. Verify command, stream, frame, and event sequence lifecycles do not overwrite each other.
7. Verify stale, invalid, disconnect, and recovery behavior.
8. Verify state lifecycle order, pairing, queue/drop atomicity, and `sent` semantics where used.
9. Check buffer truncation, queue overflow, drop counters, serial load, and blocking writer delay.

Do not claim board-to-board compatibility from formatter inspection alone when another firmware or PC application consumes the frame.
