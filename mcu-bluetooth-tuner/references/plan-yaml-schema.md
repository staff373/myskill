# Executor YAML 调参计划结构

当前置条件已满足时，除中文调参协议外，还要生成一个 executor 可读取的 YAML。默认在回复中用 fenced `yaml` 代码块输出；只有用户明确要求保存文件时，才写入 `mcu_tuning_plan.yaml`。

## 目录

- `1. 生成规则`: YAML 生成边界和禁止项。
- `2. 顶层结构`: 必须包含的顶层 key。
- `3. 字段说明`: 每个 section 的字段含义。
- `4. 最小示例`: 一个完整但简化的 YAML 示例。

## 1. 生成规则

- 只写已确认事实或用户明确豁免的事实。
- 不写猜测值、候选值或注释里的未确认协议。
- 如果 executor 必填字段缺失，先追问，不输出“看起来可执行”的半成品 YAML。
- 保持 key 稳定，便于后续 executor skill 解析。
- 数字使用数字类型，布尔使用 `true` / `false`，未知且已豁免的非关键字段用 `null`。
- 字符串中的转义字符保持明确，例如 `"\r\n"`。

## 2. 顶层结构

必须包含这些顶层 key：

```yaml
schema_version: 1
plan_name: ""
source:
  project_path: ""
  generated_from: []
  confirmed_by_user: []
transport: {}
commands: {}
parameters: []
telemetry: {}
scoring: {}
step_policy: {}
rollback: {}
stop_conditions: {}
recording: {}
```

## 3. 字段说明

`source` 记录证据来源：

- `project_path`: 工程路径或 `null`。
- `generated_from`: 关键源码、配置或用户输入来源。
- `confirmed_by_user`: 用户明确确认过的事实。

`transport` 描述串口连接：

- `port_source`: `yaml` / `ui_required`。默认推荐 `ui_required`，表示真实运行串口由控制台 UI 选择。
- `port`: PC 端串口，例如 `COM8`。当 `port_source: ui_required` 时可省略。
- `baudrate`: 波特率。
- `data_bits`: 通常为 `8`。
- `parity`: `none` / `even` / `odd`。
- `stop_bits`: 通常为 `1`。
- `line_ending`: 例如 `"\r\n"`。
- `read_timeout_ms`: 读超时。
- `write_timeout_ms`: 写超时。

`commands` 描述命令模板和返回匹配：

- `set`: 例如 `"SET {key} {value}"`。
- `status`: 状态读取命令。
- `telemetry_on`: 开启遥测命令。
- `telemetry_off`: 关闭遥测命令。
- `start`: 启动控制或调参模式命令，可为 `null`。
- `stop`: 停止控制或调参模式命令。
- `ok_pattern`: 成功返回匹配。
- `error_patterns`: 失败返回匹配列表。
- `readback_required`: 是否必须读回确认。

`parameters` 是允许调节的参数列表。每项包含：

- `key`: 串口命令使用的参数名。
- `meaning`: 参数含义。
- `current`: 当前值或基线值。
- `min`: 最小允许值。
- `max`: 最大允许值。
- `initial_step`: 初始试探步长。
- `max_delta_per_round`: 单轮最大变化量。
- `runtime_safe`: 是否允许运行时修改。
- `role`: `primary` / `secondary` / `observe-only` / `unsafe`。
- `group`: 参数组，例如 `x_axis`、`y_axis`、`kp_kd_pair`。
- `readback_key`: 状态返回里的字段名。
- `telemetry_effect_fields`: 用于观察该参数影响的遥测字段。

`telemetry` 描述遥测解析：

- `format`: `csv` / `json` / `binary` / `line_regex`。
- `prefix`: 例如 `DAT`，没有则为 `null`。
- `delimiter`: CSV 分隔符。
- `sample_period_ms`: 采样周期。
- `fields`: 字段列表，每项包含 `name`、`unit`、`type`、`scale`、`role`。
- `malformed_policy`: 畸形帧处理策略。

`scoring` 描述评分：

- `lower_is_better`: 是否分数越低越好。
- `baseline_window_ms`: 基线窗口。
- `trial_window_ms`: 单轮试验窗口。
- `metrics`: 使用的指标列表。
- `formula`: 可解释的评分公式。
- `accept_if_improvement_gte`: 接受阈值。
- `rollback_if_degradation_gte`: 回滚阈值。
- `hard_failures`: 硬失败条件列表。

`step_policy` 描述试参策略：

- `mode`: 默认 `one_parameter_at_a_time`。
- `parameter_order`: 参数顺序。
- `shrink_on_failure`: 失败后步长缩放系数。
- `expand_on_success`: 成功后是否放大步长，通常为 `false`。
- `max_rounds`: 最大轮数。
- `cooldown_ms`: 每轮冷却时间。

`rollback` 描述恢复策略：

- `baseline_source`: 基线来源。
- `restore_target`: `last_stable` / `baseline`。
- `command_template`: 回滚命令模板。
- `confirm_with`: 读回确认命令。
- `on_failure`: 回滚触发条件列表。

`stop_conditions` 描述停止条件：

- `success`: 成功停止条件。
- `repeated_degradation`: 连续退化停止条件。
- `communication_failure`: 通信失败停止条件。
- `unsafe_behavior`: 不安全行为停止条件。
- `manual_stop`: 用户手动停止方式。

`recording` 描述记录格式：

- `per_round_fields`: 每轮记录字段。
- `save_recommended`: 是否建议 executor 保存日志。

## 4. 最小示例

```yaml
schema_version: 1
plan_name: "gimbal_pid_bluetooth_tuning"
source:
  project_path: "E:\\project"
  generated_from:
    - "Core/Src/usart.c"
    - "User/control/pid.c"
  confirmed_by_user:
    - "Runtime serial port is selected in the tuning console UI"
transport:
  port_source: "ui_required"
  baudrate: 115200
  data_bits: 8
  parity: "none"
  stop_bits: 1
  line_ending: "\r\n"
  read_timeout_ms: 1000
  write_timeout_ms: 1000
commands:
  set: "SET {key} {value}"
  status: "STATUS"
  telemetry_on: "START"
  telemetry_off: "STOP"
  start: null
  stop: "STOP"
  ok_pattern: "OK"
  error_patterns: ["ERR", "FAIL"]
  readback_required: true
parameters:
  - key: "kp_x"
    meaning: "X axis proportional gain"
    current: 350
    min: 100
    max: 600
    initial_step: 20
    max_delta_per_round: 30
    runtime_safe: true
    role: "primary"
    group: "x_axis"
    readback_key: "kp_x"
    telemetry_effect_fields: ["error_x", "pwm_x"]
telemetry:
  format: "csv"
  prefix: null
  delimiter: ","
  sample_period_ms: 50
  fields:
    - name: "timestamp"
      unit: "ms"
      type: "int"
      scale: 1
      role: "time"
    - name: "error_x"
      unit: "px"
      type: "float"
      scale: 1
      role: "error"
  malformed_policy: "mark_trial_failed"
scoring:
  lower_is_better: true
  baseline_window_ms: 10000
  trial_window_ms: 8000
  metrics: ["rms(error_x)", "mean_abs(delta(pwm_x))"]
  formula: "0.7 * rms(error_x) + 0.3 * mean_abs(delta(pwm_x))"
  accept_if_improvement_gte: 0.05
  rollback_if_degradation_gte: 0.03
  hard_failures: ["ok_timeout", "malformed_telemetry", "unsafe_limit"]
step_policy:
  mode: "one_parameter_at_a_time"
  parameter_order: ["kp_x"]
  shrink_on_failure: 0.5
  expand_on_success: false
  max_rounds: 12
  cooldown_ms: 1000
rollback:
  baseline_source: "STATUS"
  restore_target: "last_stable"
  command_template: "SET {key} {value}"
  confirm_with: "STATUS"
  on_failure: ["score_degraded", "hard_failure", "user_stop"]
stop_conditions:
  success: "score improves >= 10% after accepted trials"
  repeated_degradation: "3 consecutive failed trials"
  communication_failure: "OK timeout or telemetry loss"
  unsafe_behavior: "unsafe limit or actuator saturation"
  manual_stop: "user interrupt triggers STOP then rollback if needed"
recording:
  per_round_fields:
    - "before_params"
    - "trial_params"
    - "telemetry_summary"
    - "score_before"
    - "score_after"
    - "decision"
    - "rollback_performed"
  save_recommended: true
```
