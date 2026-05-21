# 单次 MCU 蓝牙调参协议模板

起草调参协议时使用此模板。字段保持简洁，并清楚标注假设。

## 1. 环境

- MCU / 板卡:
- 蓝牙 / 串口链路:
- 运行状态:
- 协议事实:
- 假设:

## 2. 调参目标

- 主要目标:
- 次要目标:
- 失败信号:
- 成功条件:

## 3. 可调参数

| key | 角色 | 范围 | 初始步长 | 每轮最大变化量 | 运行时类别 |
| --- | --- | --- | --- | --- | --- |
|  | primary / secondary / observe-only / unsafe |  |  |  |  |

## 4. 遥测映射

| field | 含义 | 评分用途 | 不安全阈值 |
| --- | --- | --- | --- |
|  |  |  |  |

## 5. 评分规则

定义与用户目标匹配的评分规则。包括:

- 基线指标:
- 试验指标:
- 改善公式:
- 惩罚项:
- 平局判定:

## 6. 试验节奏

- 基线窗口:
- 试验窗口:
- 冷却时间:
- 最大轮数:
- 改参策略:
- 步长收缩策略:

## 7. 回滚规则

- 快照来源:
- 回滚触发条件:
- 回滚命令策略:
- 确认规则:

## 8. 停止条件

- 达成成功条件时停止:
- 连续退化时停止:
- 通信失败时停止:
- 出现不安全遥测时停止:
- 用户命令停止:

## 9. 每轮记录

每轮记录:

- before_params
- trial_params
- changed_keys
- telemetry_summary
- score_before
- score_after
- decision
- rollback_performed
- notes

## 10. Executor YAML

按 `references/plan-yaml-schema.md` 输出 `mcu_tuning_plan.yaml` 的 fenced `yaml` 代码块。

## 11. 确认请求

进入实时执行前，请用户确认或修订协议和 YAML 计划。
