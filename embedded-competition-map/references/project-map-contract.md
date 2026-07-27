# PROJECT.md Contract

Use `PROJECT.md` as the current engineering map, not a history log.

## Rules

- Record only facts valid now and replace stale facts.
- Prefer current executed code and active build output when documents conflict.
- Keep the file under 200 lines when practical; target 80-120 for ordinary projects.
- Use `TBD` only for uncertainty that affects integration or verification.
- Exclude chat summaries, agent reasoning, progress logs, diaries, rejected options, long TODOs, and speculative plans.
- Index detailed state-machine, protocol, hardware, or verification documents instead of duplicating them.
- Update only when objective, ownership, hardware, active modules, runtime, protocol, build, or verification facts change.

## Full Map And Incremental Backfill

- Perform a full map for project/template onboarding, missing or stale facts, ownership conflicts, or an unknown integration point.
- After implementation, compare the actual diff and executed path with the current map.
- If mapped facts changed, replace only the affected bullets. Do not append a change history or rerun a full map solely for backfill.
- If unrelated map sections are stale or contradictory, stop incremental editing and perform a focused remap.
- State-machine detail belongs in its indexed detail file; keep only owner, behavior summary, public observation, and link facts in `PROJECT.md`.

## Tuning Placement

- Keep trial values, rejected candidates, observed ranges, and rollback history in `mcu_tuning_plan.yaml`, a requested tuning result artifact, or the final chat report.
- Write an approved persistent default to the owning source/config file after authorization and verification.
- Do not update `PROJECT.md` for ordinary PID, threshold, delay, scale, or calibration trials.
- Update one existing map fact only when the final source-backed value is itself a contest-critical integration, safety, or verification baseline that future work must know. Replace the old value; never append trial history.

## Compact Shape

```md
# 项目地图

## 目标与验收
- 当前比赛目标、评分/验收边界和明确非目标。

## 硬件与所有权
- MCU/board、传感器、执行器、camera/vision、通信链路。
- UART/TIM/PWM/DMA/GPIO/ADC/encoder/IRQ owner。
- Generated 与 user-code 边界；禁用模块和引脚冲突。

## 代码地图
- Generated/vendor、modular/BSP、application、protocol、vision。
- 上层应使用的主要 public interfaces。

## 运行路径
- Init 和 scheduler/superloop 顺序。
- Task/poll 周期、IPC 摘要和 callback/ISR dispatch。

## 状态机与协议索引
- Owner、用途、关键状态/字段和详细文档链接。

## 接入规则
- 新行为应进入和禁止进入的位置。
- 唯一写入者、跨任务和硬件访问规则。

## 验证
- Clean build、host/replay、serial、flash 和 on-board checks。

## 护栏
- Fragile timing/hardware assumptions 和禁止重复的所有权。
```

Do not add optional sections unsupported by the project.

## Structural Recommendation

When a plan is required, keep it in chat unless the user requests a plan artifact. Include:

- recommended integration point;
- score/reliability/debugging impact;
- pros and costs/risks;
- fastest field test;
- fallback;
- rejected integration point and reason;
- verification and remaining hardware evidence.
