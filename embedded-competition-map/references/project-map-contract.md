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
