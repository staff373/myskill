# MCU Tuning Plan

Read this reference when creating `mcu_tuning_plan.yaml`, validating strict fields, or running the bundled generic runner.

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

Keep project facts, immutable wire names, parameter bounds, safety, and persistence permission in YAML. Keep trial decisions with the agent.

Optional strict fields include `strategy`, `operating_points`, `stages`, `steady_when`, `telemetry_control`, `parameter_groups`, and `rollback`.

## Validation And Execution

Use quick validation for ordinary plans:

```powershell
python <skill_dir>\scripts\run_tuning_plan.py <plan> --validate --mode quick
```

Validate or run strict search only when the user requests strict/automatic execution or the trial requires it:

```powershell
python <skill_dir>\scripts\run_tuning_plan.py <plan> --validate --mode strict
python <skill_dir>\scripts\run_tuning_plan.py <plan> --run --mode strict
```

Strict execution may use operating points, stages, hard constraints, steady gates, parameter groups, rollback, and generated metrics such as `<field>_avg` and `<field>_pp`.

## Missing Contract

Stop and route to the owning skill when:

- a firmware field/validity/freshness/stream contract is missing: `embedded-telemetry`;
- an RTOS command only proves queue acceptance or bypasses owner task semantics: `embedded-competition-rtos`;
- a safety limit, persistence target, or operator condition is unknown and changes trial risk.
