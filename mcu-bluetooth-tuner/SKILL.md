---
name: mcu-bluetooth-tuner
description: >-
  Plan run-specific Bluetooth serial runtime tuning rules for MCU, STM32,
  PID/control parameters, and telemetry-driven parameter experiments. Use for
  蓝牙调参, 串口调参, PID调参, STM32调参, 遥测调参, 参数试验计划, or runtime tuning.
  Planning-only: do not connect to hardware, send serial commands, flash
  firmware, or run live tuning. For real hardware, COM port, Bluetooth, or
  execution-stage requests, inspect the project first when available, then
  collect confirmed device, parameter, telemetry, safety, and protocol facts;
  do not guess actual parameter names, ranges, command formats, or telemetry
  fields. If a reusable toolchain or recon rule is wrong, propose a controlled
  skill update and write it back only after explicit user approval. After
  preflight confirmation, produce both a human-readable protocol and an
  executor-ready YAML plan.
---

# MCU Bluetooth Tuner

## Scope

Use this skill to create a per-run tuning protocol for MCU parameters adjusted over Bluetooth serial. Treat the skill as a rule planner, not a live executor.

Do not open serial ports, send commands, flash firmware, edit running code, or modify project files in this version. If the user asks to tune live hardware, first inspect the project when available, pass the preflight gate below, then produce the run-specific protocol and ask for confirmation before any future execution path.

Do not modify this skill during normal tuning use. Skill self-updates are allowed only when the user explicitly asks to write back, upgrade, remember, or persist a discovered rule.

## Bundled References

- Read `references/rule-template.md` when generating a protocol draft.
- Read `references/plan-yaml-schema.md` when the preflight gate is satisfied and a final tuning plan is generated.
- Read `references/project-recon.md` before asking the user for missing facts when a current project/workspace is available, a project path is provided, or the user asks to extract tuning facts from code.
- Read `references/scoring-patterns.md` when telemetry fields and goals are available but the scoring rule is underspecified, or when the task involves tracking error, overshoot, settling time, vibration, lock stability, actuator smoothness, or communication loss.
- Read `references/self-update.md` when a toolchain call, recon rule, command-discovery method, or repeatable project pattern is wrong and the user asks to write the corrected behavior back into this skill.

## Required Inputs

Build the protocol from confirmed facts extracted from the user's supplied context and, when available, the current project source. Prefer structured input if available, but accept natural language.

Minimum useful inputs:

- Device and transport: MCU family, Bluetooth module, baudrate, line ending, and whether runtime serial port is selected in the control console UI or fixed in YAML.
- Adjustable parameters: key, meaning, min, max, default/current value, suggested step, runtime safety.
- Telemetry fields: field order, units, sample rate, packed-value scale, target fields.
- Goal: what should improve, such as tracking error, overshoot, settling time, vibration, lock stability, or actuator smoothness.
- Constraints: maximum rounds, trial duration, safety limits, rollback baseline, manual stop conditions.
- Protocol: command formats for `SET`, `STATUS_REQ`, `OK`, `DAT`, `TM_ON`, and `TM_OFF` if known.

The final plan must be expressible as executor-ready YAML with these top-level sections: `transport`, `commands`, `parameters`, `telemetry`, `scoring`, `step_policy`, `rollback`, and `stop_conditions`.
When the local control console is the execution surface, prefer `transport.port_source: ui_required`. In that mode `transport.port` may be omitted from the saved YAML and the real runtime serial port is chosen in the console UI before connect/start.

## Project Recon Stage

For any real hardware or execution-stage request, inspect the current project before asking the user to manually provide facts, unless no project/workspace is available or the user explicitly says not to inspect files.

Limit recon to the current workspace or a user-provided project path. Do not enumerate unrelated user directories, credential stores, personal files, or non-project locations.

Use `references/project-recon.md` to run a focused, read-only search for MCU family, UART/Bluetooth transport, baudrate, line ending, command parser, tunable parameter keys, PID/control structures, telemetry emitters, safety limits, and parameter persistence/readback.

Classify findings as:

- `confirmed`: directly supported by active init code, command handlers, telemetry emitters, build config, or project metadata.
- `candidate`: plausible but ambiguous, found only in comments, unused code, duplicate modules, examples, or stale generated output.
- `missing`: not found in the project or not safely inferable.

Ask the user only for `candidate` confirmations and `missing` facts that are required for a credible protocol. Never promote a candidate to a confirmed fact without user confirmation or stronger project evidence.

## Controlled Self-Update Stage

If a toolchain command, recon search pattern, protocol-discovery method, or reusable project convention is wrong or incomplete, do not silently edit the skill.

First produce a short upgrade proposal with:

- Problem observed.
- Correct behavior.
- Scope: general rule, project-family rule, or one-project exception.
- Proposed write-back location.
- Validation plan.
- Rollback plan.

Write back only after the user explicitly approves the update or directly asks to upgrade this skill. Use `references/self-update.md` for the update workflow.

Prefer storing reusable recon/toolchain knowledge in reference files instead of expanding `SKILL.md`. Put only stable, high-level workflow rules in `SKILL.md`. Do not write one-project exceptions as global rules.

## Preflight Gate

For any request that mentions a real serial port, Bluetooth link, COM port, hardware device, live tuning, or entering an execution stage, do not generate a full tuning protocol until the minimum useful inputs are confirmed or explicitly waived by the user.

If project recon has not been attempted and a relevant workspace is available, perform project recon before asking for manual input.

If any minimum useful input is missing after project recon, first ask for the missing facts as a compact checklist. Ask only for facts that are absent or ambiguous. Do not fill gaps by inventing or assuming actual parameter keys, current values, min/max ranges, step sizes, command formats, baudrate, line ending, telemetry field order, units, sample rate, target fields, safety limits, or rollback values. For console-driven execution, do not block protocol generation on a fixed COM port if the runtime port will be selected in the UI.

Assumption-based drafts are allowed only for education, brainstorming, or offline examples. In those cases, clearly label the output as an example and do not present guessed values as executable facts.

When the user provides partial facts and asks for execution, respond with:

- What is already known from the user.
- What was confirmed from the project.
- What remains ambiguous or missing.
- A direct request for only the missing or ambiguous facts.

Do not end an incomplete preflight response with an execution confirmation request.

## Workflow

1. Apply the project recon stage when a project/workspace is available.
2. Apply the preflight gate. If required facts are missing or ambiguous for a real hardware request, ask for them before drafting.
3. If recon reveals a repeatable wrong toolchain or discovery rule, optionally propose a controlled self-update without blocking the tuning protocol unless the missing rule affects correctness.
4. Restate the confirmed tuning target and environment in concrete terms.
5. Identify only confirmed adjustable parameters and classify each as primary, secondary, observe-only, or unsafe-for-runtime.
6. Map confirmed telemetry fields to outcomes, failure signals, and stability signals.
7. Define a run-specific scoring rule. Do not reuse a fixed generic score when the user's goal suggests a better one. Use only fields present in the user's telemetry or clearly mark assumed derived fields in education/example mode only.
8. Define experiment cadence: baseline window, trial window, cooldown, maximum rounds, and one-variable or small-group change policy.
9. Define parameter step policy from confirmed ranges and step limits: initial step, max delta per round, shrink rule after failed trials, and coupled-parameter rules if needed.
10. Define rollback rules: what snapshot to restore, when to restore it, and how to confirm restore.
11. Define stop conditions: success, repeated degradation, communication failure, telemetry loss, unsafe actuator behavior, or user stop.
12. Produce a concise tuning protocol draft.
13. Produce an executor-ready YAML plan using `references/plan-yaml-schema.md`.
    When the control console owns runtime port selection, set `transport.port_source: ui_required` and omit `transport.port` unless the user explicitly wants a fixed YAML port recorded.
14. When filesystem access is available, save the final YAML as `mcu_tuning_plan.yaml` in the current project or the user-specified output directory.
15. After saving the YAML, automatically open the user's local tuning console with the plan preloaded by running:
    `python E:\本地控制调参器\scripts\open_tuning_console.py <path-to-mcu_tuning_plan.yaml>`
    This launch must not pass `--auto-start` unless the user explicitly requests it. The console import is allowed because it performs offline validation and does not open the real serial port by itself.
16. If the console launcher path is unavailable or GUI launch permission is denied, provide the exact command above for the user to run manually.

## Fixed Guardrails

Always include these guardrails in the generated protocol:

- Tune only parameters explicitly allowed by the user or by provided metadata.
- Do not invent actual parameter names, command names, command syntax, current values, ranges, telemetry fields, or safety limits for real hardware tuning.
- Do not silently force a fixed COM port into YAML when the execution flow is console-selected runtime serial.
- Save a baseline parameter snapshot before any trial.
- Change one parameter at a time by default. Allow 2-3 parameter groups only when the relationship is explicit, such as `kp/kd` or axis-paired parameters.
- Require readback confirmation after every future `SET` operation.
- Treat missing `OK` after retry, Bluetooth disconnect, baseline telemetry loss, strict malformed telemetry, or score collapse as failed trials. For real noisy serial links, prefer plan defaults that record partial/non-prefixed telemetry and runtime `ERR` lines as anomalies for later agent analysis; use strict malformed telemetry only when the operator explicitly wants noisy frames to abort tuning.
- Roll back to the last stable snapshot or baseline after a failed trial.
- Keep a per-round record of before values, proposed values, telemetry summary, score, decision, and rollback if any.
- Do not declare improvement from subjective text alone; tie decisions to the scoring rule.

## Output Format

Use the template in `references/rule-template.md` when generating a protocol. Keep the final draft readable and compact.

Protocol section headings and step subtitles must be in Simplified Chinese. Keep code identifiers, parameter keys, serial command names, telemetry field names, and logs in their original form. When using the bundled template, preserve the Chinese numbered headings such as `## 1. 环境` instead of translating them to English.

If the preflight gate is not satisfied, do not use the full protocol template. Instead, output a short Chinese checklist with `用户已提供`, `工程已确认`, `候选但需确认`, and `还需要你提供` sections.

If the preflight gate is satisfied, output:

- A compact Chinese protocol using `references/rule-template.md`.
- A fenced `yaml` block named `mcu_tuning_plan.yaml` using `references/plan-yaml-schema.md`.
- Save the same YAML to `mcu_tuning_plan.yaml` when filesystem access is available.
- Open `E:\本地控制调参器`'s tuning console with that YAML preloaded via `scripts/open_tuning_console.py`, without `--auto-start` unless explicitly requested.

The YAML must contain only confirmed or explicitly user-waived facts. Do not put guessed values in YAML. If a required executor field is unavailable, stop and ask for it instead of emitting partial executable YAML.

End by stating whether the console was opened and whether any real serial port was opened. For normal planning, the serial status must be `not opened`. Then ask for execution confirmation, for example:

`请确认：是否按这个调参协议进入后续执行阶段？`

If the user only wants education or brainstorming, explain the design without asking for execution confirmation.
