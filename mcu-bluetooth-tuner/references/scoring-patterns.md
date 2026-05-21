# MCU 调参评分模式

在用户提供遥测字段和目标但没有明确评分公式时，参考这些模式。只使用用户实际提供的字段；如果需要派生字段，必须标注假设。

## 评分原则

- 默认让分数越低越好，便于比较 baseline 与 trial。
- 评分必须绑定用户目标，避免固定通用公式。
- 每个惩罚项都要有可解释的遥测来源。
- 缺包、畸形包、断连、执行器饱和、越界值应作为硬失败或高权重惩罚。
- 平局区间要明确，例如改善小于 3% 视为无显著变化。

## 常见目标

### 跟踪误差

适用目标: 循迹、云台锁定、速度/角度闭环、目标跟随。

可用指标:

- `mean_abs_error`: 平均绝对误差。
- `rms_error`: 均方根误差。
- `peak_error`: 最大瞬时误差。
- `steady_error`: 稳态窗口平均误差。

示例:

```text
score = 0.5 * rms_error + 0.3 * mean_abs_error + 0.2 * peak_error
```

### 超调与稳定时间

适用目标: 减少 overshoot、缩短 settling time、避免来回摆动。

可用指标:

- `overshoot_abs` 或 `overshoot_pct`。
- `settling_time_ms`。
- `zero_crossings` 或误差符号翻转次数。

示例:

```text
score = 0.45 * overshoot_pct + 0.35 * settling_time_ms_norm + 0.20 * zero_crossings_norm
```

### 振动与执行平滑度

适用目标: 减少舵机抖动、电机震荡、控制输出突变。

可用指标:

- 控制输出标准差。
- 控制输出一阶差分平均值。
- 高频抖动计数。
- 执行器饱和比例。

示例:

```text
score = 0.4 * error_rms + 0.3 * output_delta_mean + 0.3 * saturation_ratio
```

### 锁定稳定性

适用目标: 视觉目标锁定、姿态保持、线/点保持。

可用指标:

- 目标丢失次数。
- 锁定窗口内误差方差。
- 越界时间比例。
- 重新捕获时间。

示例:

```text
score = 0.45 * lost_count + 0.30 * error_variance + 0.25 * reacquire_time_norm
```

### 通信健康

适用目标: 蓝牙串口调参链路稳定。

可用指标:

- `packet_loss_ratio`。
- 畸形遥测帧数量。
- `OK` 超时次数。
- 断连次数。

建议: 通信异常通常不要只作为普通分数项；将其列为试验失败和回滚触发条件。

## 改善判定

示例规则:

```text
improvement = (baseline_score - trial_score) / baseline_score
accept if improvement >= 0.05 and no safety guard fired
hold if -0.03 < improvement < 0.05
rollback if improvement <= -0.03 or any hard-failure condition occurs
```

当 `baseline_score` 可能为 0 时，改用绝对阈值或给分母加最小保护值，并在协议中说明。
