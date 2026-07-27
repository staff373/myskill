---
name: agent-mcu-tuner
description: Prepare and run agent-owned MCU runtime parameter tuning from a project mcu_tuning_plan.yaml, defaulting to fast quick-mode serial/Bluetooth-serial trials. Use for bare-metal or RTOS-first MCU, STM32, MSPM0, ESP32, PID/control-loop, COM-port, confirmed telemetry, owner-task command completion, YAML tuning context, rollback, or build/flash-assisted tuning where the agent should act directly instead of using a GUI executor. Use only when firmware command and telemetry contracts already exist or are confirmed; use embedded-telemetry for producer fields and embedded-competition-rtos for task/IPC ownership.
---

# Agent MCU Tuner

Use `mcu_tuning_plan.yaml` as a tuning context, not a cage. Keep project facts, command syntax, parameter names, and safety limits in YAML; keep live engineering judgment with the agent.

## Coordination

- Preserve the project's exact command syntax and telemetry field names in YAML and serial traffic.
- Use `embedded-telemetry` when a required signal, validity rule, freshness rule, stream control, or firmware emitter is missing or ambiguous.
- Use `embedded-competition-rtos` when a command crosses task ownership and its queue/application/completion semantics, scheduler load, or diagnostic path is missing or ambiguous.
- Do not invent an alias, rename a wire field, or add firmware telemetry as a side effect of tuning.
- After producer telemetry is implemented and verified, return here for runtime trials.

## Modes

- `quick` is the default. Use it for most contest-floor tuning: read context once, connect, sample, adjust, observe, and iterate.
- `strict` is opt-in. Use it only for final verification, automatic search, multi-operating-point runs, long runs, or when the user explicitly asks for strict execution.
- `bootstrap` is for missing YAML. Draft the smallest useful YAML and ask only for fields that block safe connection or safe tuning.

## Quick Flow

1. Locate `mcu_tuning_plan.yaml`.
2. Read it once per tuning turn and summarize an in-memory active tuning context.
3. Do not re-read or re-validate between individual trials unless the YAML/source changed, firmware was flashed, the user changed requirements, or serial/device state became ambiguous.
4. If YAML is incomplete, ask only for missing connection/protocol/safety facts. If the firmware does not expose a required field, stop and hand off to `embedded-telemetry` instead of inventing it in YAML. If an RTOS command only proves queue acceptance, require an owner-applied version/response before scoring the trial.
5. Prefer direct agent control of the serial port in quick mode. A short project-local pyserial loop is acceptable when it is faster than forcing the generic runner.
6. Record the best current values, rejected trials, observed telemetry ranges, rollbacks, source/default writes, flashes, and unverified items in the final response.

## Quick YAML

```yaml
version: 1
mode: quick
transport:
  type: serial
  port:
  baud:
  line_ending: "\r\n"
protocol:
  commands:
    set:
    telemetry:
    get:
    start:
    stop:
    clear_fault:
  telemetry:
    format: key_value
    required_fields: []
parameters:
  - name:
    min:
    max:
    step:
    initial:
    risk: low
goals:
  prefer: []
  avoid: []
  notes: []
safety:
  forbidden_parameters: []
  abort_if: []
  operator_checks: []
persistence:
  write_back_defaults: false
  default_files: []
```

Optional strict fields remain valid: `strategy`, `operating_points`, `stages`, `steady_when`, `telemetry_control`, `parameter_groups`, and `rollback`.

## Strict Runner

Validate only when useful:

```powershell
python <skill_dir>\scripts\run_tuning_plan.py <plan> --validate --mode quick
python <skill_dir>\scripts\run_tuning_plan.py <plan> --validate --mode strict
```

Run automatic search only when strict execution is appropriate:

```powershell
python <skill_dir>\scripts\run_tuning_plan.py <plan> --run --mode strict
```

## Rules

- Do not open a GUI or helper console. The agent owns the port directly.
- Do not open a port already owned by another process; ask the user to release it.
- Treat project-confirmed wire names as immutable during a tuning run. Keep the same field name in YAML parsing, scoring, logs, and summaries.
- In RTOS firmware, do not treat parser success or queue acceptance as parameter application. Wait for the correlated owner response, applied sequence/version, or fresh owner snapshot defined by the project.
- Start the measurement window only after affected producer snapshots are newer than the applied command and required control/sensor tasks have resumed their normal cadence.
- Keep RTOS diagnostic/telemetry load stable across compared trials. Reject a result when queue drops, owner timeouts, task deadline misses, stale data, or stream overhead invalidate the measurement.
- Route tuning commands through the existing owner task. Do not bypass queues or write another task's private parameters directly for speed.
- Do not tune `safety.forbidden_parameters`.
- Treat protection, fault, hard-limit, erase, and flash-related settings as high risk unless YAML and the latest user request allow them.
- Do not widen protection limits, disable faults, erase memory, or flash firmware unless explicitly allowed.
- Keep filtered/average metrics separate from raw/peak/operator-measured metrics; do not accept a trial that only hides peaks behind averaging.
- In quick mode, use YAML goals as guidance and YAML safety as hard boundary.
- In strict mode, treat declared constraints as hard constraints and do rollback verification when configured.
- Source edits, builds, flashes, and write-back defaults are agent actions controlled by YAML plus the latest user request.

## Script Contract

`scripts/run_tuning_plan.py` supports quick validation and strict automatic runtime search. Strict search supports `key_value`, `csv`, `json`, and `regex` telemetry, generated summary fields such as `<field>_avg`, `<field>_pp`, command hooks, steady gates, parameter groups, operating points, stages, and rollback verification.
