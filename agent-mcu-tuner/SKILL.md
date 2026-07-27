---
name: agent-mcu-tuner
description: Run agent-owned live MCU parameter trials from a project mcu_tuning_plan.yaml over serial or Bluetooth serial. Use when the user explicitly wants on-board PID/control/motion/sensor tuning, trial comparison, rollback, or confirmed parameter write-back on bare-metal or RTOS-first STM32, MSPM0, or ESP32 firmware. Require existing command, telemetry, freshness, owner-application, and safety contracts. Do not use merely to design a controller, add telemetry, or change RTOS ownership.
---

# Agent MCU Tuner

Use `mcu_tuning_plan.yaml` as the project/safety contract while the agent owns live engineering judgment and the serial port.

## Coordination

- Preserve exact project command syntax, field names, units, line endings, and response semantics.
- Use `embedded-telemetry` when a required signal, validity/freshness rule, stream control, or producer field is missing.
- Use `embedded-competition-rtos` when cross-task queue/application/completion semantics or scheduler diagnostics are missing.
- Do not invent firmware aliases or fields during tuning.

## Modes

- `quick`: default contest-floor loop for direct sampling, adjustment, observation, and rollback.
- `strict`: opt-in for automatic search, final verification, multiple operating points, long runs, or hard declared constraints.
- `bootstrap`: draft the smallest missing YAML and ask only for connection/protocol/safety facts that block a safe trial.

Read `references/tuning-plan.md` only for YAML bootstrap, strict execution, or the generic runner command contract.

## Quick Flow

1. Locate and read `mcu_tuning_plan.yaml` once per tuning turn.
2. Confirm port/baud/framing, set/get/start/stop commands, required telemetry, parameter bounds, abort rules, and persistence permission.
3. Connect directly; do not open a GUI or a port already owned by another process.
4. Establish a baseline and confirm fresh producer data.
5. Change one justified parameter/group within bounds, wait for actual owner application, then start the measurement window.
6. Compare raw/peak/operator evidence as well as filtered averages; reject invalid or unsafe trials.
7. Roll back rejected/unsafe trials and preserve the best verified values.
8. Report best values, rejected trials, observed ranges, rollback, source/default writes, flashes, and unverified hardware items.

Re-read/revalidate YAML only when the plan/source changed, firmware was flashed, requirements changed, or device/serial state became ambiguous.

## Safety And RTOS Rules

- Never tune forbidden/protection/fault/erase/flash settings unless the plan and latest request explicitly allow it.
- Do not widen limits, disable faults, erase memory, flash firmware, or persist defaults by inference.
- In quick mode, treat goals as guidance and safety as hard boundaries; in strict mode, enforce declared constraints and rollback verification.
- Do not treat parser success or queue acceptance as parameter application. Wait for correlated owner response, applied sequence/version, or a newer owner snapshot.
- Start scoring only after affected snapshots are newer than the applied command and control/sensor cadence is normal.
- Keep diagnostic/stream load consistent between trials. Reject results with stale data, queue drops, owner timeout, deadline misses, disconnect, or changed sampling conditions.
- Route writes through the existing owner task/API; never modify another task's private parameters for speed.
- Keep source edits, builds, flashes, and persistence within YAML plus the latest explicit user authorization.

## Persistence And PROJECT.md

- Keep trials, rejected values, observed ranges, and rollback history in `mcu_tuning_plan.yaml`, a requested result artifact, or the final report; do not append them to `PROJECT.md`.
- Write an approved persistent value to the owning source/config file only when authorized and verified.
- Leave `PROJECT.md` unchanged for ordinary PID, threshold, delay, scale, and calibration tuning.
- Replace one existing map fact only when the final source-backed value is a contest-critical integration, safety, or verification baseline that future work must know. Never record intermediate values or tuning history there.

## Runtime Tool

`scripts/run_tuning_plan.py` validates quick/strict plans and supports strict runtime search for `key_value`, `csv`, `json`, and `regex` telemetry, generated metrics, command hooks, steady gates, parameter groups, operating points, stages, and rollback verification.
