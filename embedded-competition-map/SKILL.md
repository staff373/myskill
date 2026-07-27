---
name: embedded-competition-map
description: Map and protect lightweight contest embedded projects before structural or code changes. Use for STM32/CubeMX, MSPM0/SysConfig, FreeRTOS/CMSIS-RTOS, K230, MaixCAM, MCU robots, motor/PID control, UART/Bluetooth, telemetry/status ownership, tasks, queues, timers, DMA, PWM, encoders, IMU/camera, PROJECT.md maintenance, peripheral and IRQ ownership decisions, and choosing safe firmware or RTOS integration points.
---

# Embedded Competition Map

Use this skill to keep a contest embedded project understandable without creating a heavy process.

## Core Job

Do four things, in this order:

1. Read the project narrowly.
2. Clarify the current contest goal and acceptance boundary.
3. Maintain one short `PROJECT.md` current-project map when appropriate.
4. Choose safe integration points before code changes.

This is not a PRD, ADR, issue tracker, project diary, or full architecture document. Keep it light and current.

## Coordination

- If a state machine is involved, use this skill first to decide ownership and integration point, then use `embedded-state-machine`.
- If telemetry, STATUS fields, streams, or transition events are involved, use this skill first to identify the data owner, formatter/transport owner, current command grammar, and generated/user-code boundary, then use `embedded-telemetry` for the field contract.
- If a new project is RTOS-first or the task/IPC runtime needs construction or repair, use this skill to recover hardware, generated-code, module, IRQ, and build ownership, then use `embedded-competition-rtos` to design the runtime contract.
- This skill records executed task, IPC, and scheduler ownership when already present. It does not invent task counts, priorities, stack sizes, or queue semantics; those belong to `embedded-competition-rtos`.
- If `PROJECT.md` exists, read it before opening implementation files.
- If the request is only discussion, diagnosis, or review, stay read-only unless the user explicitly asks to update the map.
- If the user explicitly asks to implement or edit files in the latest message, you may proceed after the map and integration point are clear. Do not require a second confirmation solely because this skill is active.

## Code-Edit Gate

Never treat vague approval as permission to edit code. These phrases accept the direction but do not authorize file edits by themselves:

- `按建议来`
- `继续`
- `可以`
- `照这个方向`
- `下一步`
- `OK`
- `looks good`

Only edit code when the latest user message clearly authorizes implementation, for example:

- `确认开始改代码`
- `开始实现`
- `修改代码`
- `按这个方案实现`
- `apply the patch`
- `edit the code`
- `implement this in ...`

When unclear, stay in map-and-plan mode and ask for explicit code-edit confirmation.

## State-Machine HTML Status

If `docs/state_machines.html` is used as a text-first state preview, keep detailed authorization status there, not in `PROJECT.md`: `preview`, `authorized`, `implemented`, or `unknown`. HTML preview does not authorize code edits. After implementation changes state behavior, backfill the HTML status before finishing.

## Narrow Read Order

Read only enough to map the current project. Do not scan broad personal directories, generated vendor code, backups, or old zip projects unless a current entrypoint references them.

1. `PROJECT.md`
   - Read first if present.
   - Create or update only when the user asked for a map, the current directory is clearly the intended embedded project root, or implementation planning needs missing current facts.
   - Do not create it for read-only discussion, diagnosis, or review.

2. Root notes
   - Read concise `README*`, contest notes, or task docs.
   - Do not absorb long status logs wholesale.

3. Contest requirements
   - Read only the user-pointed PDF, image, markdown, or note.
   - Extract current target, constraints, scoring/acceptance, disabled hardware/modules, and verification clues.

4. Build and generator entrypoints
   - Inspect `CMakeLists.txt`, `CMakePresets.json`, `*.ioc`, `*.syscfg`, `*.uvprojx`, `.project`, `.cproject`, Makefiles, linker command files, flash scripts, and VSCode tasks.
   - Use these to identify the active target and generated/user source boundaries.

5. Runtime entrypoints
   - Inspect `Core/Src/main.c`, `main.cpp`, `App_Init`, `App_RunOnce`, loop functions, `FreeRTOSConfig.h`, `app_freertos.*`, CMSIS-RTOS startup, task creation, and scheduler paths.
   - Identify init order, poll/task order, scheduler startup, and callback dispatch.

6. User-owned modules
   - List directories such as `app_*`, `bsp_*`, `driver_*`, `module_*`, `User`, `Src`, `Inc`, `vision_*`, and `protocol_*`.
   - Prefer headers first. Open implementations only when relevant.
   - When observability is in scope, identify existing public status APIs, formatters, stream controls, transport writers, and stable field vocabulary without designing new fields here.

7. Interrupt and callback paths
   - Use focused searches for `IRQHandler`, `Callback`, `HAL_UART`, `HAL_TIM`, `ReceiveToIdle`, `DMA`, `EXTI`, `RxCplt`, and `ErrorCallback`.
   - Read only matching user-code callbacks and immediate dispatch targets.

8. Verification clues
   - Look for build, flash, smoke, serial, test, verify, replay, fixture, and calibration scripts.
   - For RTOS projects, locate map/link reports, runtime diagnostics, stack high-water checks, deadline/overrun counters, queue drops, and scheduler exception ownership checks.

## RTOS Mapping Boundary

When an RTOS runtime exists or is the requested baseline, record only source-backed facts needed by `embedded-competition-rtos`:

- Kernel and port version, configuration owner, tick source/rate, allocation mode, enabled hooks, and timer/Idle task behavior.
- Task name, owner responsibility, priority, activation, period/deadline, initial stack with explicit unit, and ready/fault behavior.
- Queue, notification, mailbox, snapshot, event group, semaphore, and mutex producer/consumer ownership.
- Cross-task writable calls, shared mutable globals, critical sections, and versioned read-only snapshots.
- IRQ owner, priority, `...FromISR()` use, and `SysTick/PendSV/SVC` ownership.
- Linked Flash/RAM, reserved stacks/heaps/pools, runtime high-water/CPU/task-age evidence, and unresolved hardware checks.

Do not normalize a working RTOS project into a fixed five-task model. Hand the facts and contest timing requirements to `embedded-competition-rtos` for design decisions.

## Goal Clarification

Goal clarification is mandatory; asking the user questions is conditional.

Do not ask for facts already clear from `PROJECT.md`, source, docs, or the request. State the derived fact and continue.

Ask only blocking questions that would change architecture, hardware enable/disable behavior, acceptance criteria, state transitions, stop/safety behavior, parameter ranges, persistence, or verification. Ask at most 5 questions. For each question, include a recommended answer and why it affects integration or verification.

If a gap is non-blocking, state a default assumption and proceed.

Useful question priorities:

1. Active contest item and explicit out-of-scope items.
2. Acceptance criteria: laps, direction, tolerance, stop condition, scoring, time limit.
3. Hardware state: sensors, motors, camera/vision, IMU, UARTs, power domains.
4. Control ownership: which `app_*` module owns behavior and where business logic must not go.
5. Tunable parameters: names, valid ranges, runtime-only versus Flash-persistent.
6. Failure behavior: line loss, timeout, false corner, serial error, sensor noise, completed-run state.
7. Feedback loop: build, PC replay/test, serial smoke check, or on-board hardware check.

Example:

```text
Question: When should the lap counter increment?
Recommended: Increment after a completed turn, when `Track_Poll` observes `TURNING -> RECOVER_LINE`; count 4 valid corners as 1 lap.
Reason: Counting in `CORNER_DETECT` can double-count while sensors keep seeing the same corner.
```

## Contest Triage

Prefer contest progress over architectural neatness when they conflict, but do not break hardware ownership or make field debugging impossible.

Before recommending a plan, classify the change:

- Score impact: what score item, pass condition, run reliability, or tuning speed this improves.
- Time to field-test: the fastest path from code change to on-board evidence.
- Fallback: the simplest acceptable behavior if time, hardware, or sensor stability is worse than expected.

Challenge changes that are elegant but do not help the next contest run. If a quick contest workaround is acceptable, say what engineering debt it creates and how to contain it.

## PROJECT.md Contract

Treat `PROJECT.md` as the current engineering map, not a history log.

Rules:

- Record only facts valid now.
- Replace stale facts instead of appending history.
- Do not record chat summaries, agent reasoning, progress logs, diaries, rejected options, or long TODO lists.
- Keep recommended plans, pros/cons, rejected options, tradeoff discussion, and verification reasoning in the chat response unless the user explicitly asks for a plan document. Do not copy them into `PROJECT.md`.
- Keep it under 200 lines; target 80-120 lines.
- Use `TBD` only for uncertainty that affects integration or verification.
- If code and documentation conflict, trust current code after checking the executed path.

Write only facts that help future engineering:

- Current contest objective and acceptance boundary.
- Hardware/module enable and disable boundaries.
- Peripheral ownership and generated/user-code ownership.
- State-machine overview index when state machines are part of the contest behavior; put detailed preview/authorization status in `docs/state_machines.html` when more than a tiny state machine is involved.
- Integration rules.
- Verification commands or smoke checks.
- Guardrails that prevent wrong edits.

Use this shape unless the existing `PROJECT.md` is already concise and better:

```md
# 项目地图

## 目标
- 当前比赛目标。
- 明确非目标，如果能防止错误实现。

## 硬件
- MCU/board。
- 关键传感器、执行器、camera/vision 模块、通信链路。
- 关键 UART/TIM/PWM/DMA/GPIO/ADC/encoder 归属。
- 外设初始化所有权：CubeMX/generated 或 user module，禁止双所有权。

## 代码地图
- generated/vendor code。
- user app、BSP/driver、algorithm、protocol、vision code。
- agent 应使用的主要 public interfaces。

## 运行路径
- Init order。
- Main loop/task order；RTOS 项目记录 scheduler、任务所有权、周期/触发和 IPC 摘要。
- 重要 callback/interrupt dispatch。

## 状态机总览
- 详表：`docs/state_machines.html`（如状态机不止一个或需要完整转移关系）。
- 每个状态机一行摘要：owner module、用途、关键 STATUS/overlay/serial 字段。
- 极小项目可以直接在这里写紧凑状态列表；否则不要把转移表塞进 `PROJECT.md`。

## 接入规则
- 新行为应该接入哪里。
- 新行为不应该接入哪里。
- 分层规则。

## 验证
- 最小 build command。
- flash/run method。
- Serial 或 on-board smoke checks。
- PC-side tests 或 replay checks。

## 护栏
- 不要随意重写的部分。
- 已知 fragile assumptions、timing constraints、hardware dependencies、field-test requirements。
```

## Integration Plan Contract

Every plan must include:

```text
Recommended plan
Score impact
Pros
Cons / risks
When to choose it
Field-test path
Fallback
Rejected or risky integration point
Why it is rejected or risky
Verification method
```

This contract is for the chat response, not `PROJECT.md`, code comments, or generated docs unless the user explicitly asks for a plan artifact.

Offer one recommended plan by default, but always state its pros and cons. Add at most one viable alternative when the tradeoff is materially different. Do not list many options by default.

Do not present the recommended plan as cost-free. Even the best plan must include tradeoffs such as implementation cost, verification burden, hardware risk, timing risk, maintainability cost, or field-debug impact.

When an alternative plan is included, give the same tradeoff treatment: pros, cons/risks, and when to choose it. Do not only explain why it is worse.

If a plan does not clearly improve score, reliability, field-tuning speed, or verification confidence, say so and recommend postponing it.

Challenge methods that would:

- Put contest behavior into generated sections.
- Bypass existing app/BSP/protocol interfaces.
- Do parsing, control decisions, or blocking work in ISR/HAL callbacks.
- Let multiple tasks write the same subsystem or use a mutex to hide missing ownership.
- Add one task per module/state, unbounded task work, or dynamic RTOS allocation without a resource and failure contract.
- Add shallow pass-through modules.
- Duplicate hardware/peripheral ownership.
- Make verification harder than the current structure.

## CubeMX Peripheral Ownership Gate

Use this gate when a change touches ADC, TIM/HRTIM, UART, GPIO, DMA, NVIC, RCC, MSP, IRQ handlers, or switches between CubeMX-generated and hand-written HAL initialization.

For STM32 CubeMX projects, treat `*.ioc`, generated `Core/Src/*`, generated `Core/Inc/*`, and `cmake/stm32cubemx/*` as the source of truth for peripheral initialization.

Before editing affected paths:

1. Check for generated files such as `adc.c/h`, `tim.c/h`, `hrtim.c/h`, `usart.c/h`, `gpio.c/h`, `dma.c/h`, and `stm32xx_it.c`.
2. Assign exactly one owner per peripheral:
   - Generated owner: generated init, handles, MSP, IRQ handlers.
   - Application owner: business state, control, protection, formatting, public APIs.
   - Protocol owner: command parsing and calls to public APIs, not duplicate UART init.
3. If generated files exist or the user says CubeMX generated the code, do not create duplicate HAL handles, MSP init functions, IRQ handlers, or full peripheral init functions in user modules.
4. User modules may use generated handles such as `hadc1`, `htimx`, `hhrtim1`, and `huartx`; include generated headers and do not redefine handles.
5. Keep `MX_*_Init()` calls in `main.c` or the existing generated initialization path.
6. If a required generated file is missing, stop and tell the user to regenerate CubeMX code before implementation.

Forbidden in app/BSP/user modules when CubeMX owns the peripheral:

- `ADC_HandleTypeDef g_hadc*`
- `TIM_HandleTypeDef g_htim*`
- `HRTIM_HandleTypeDef g_hhrtim*`
- `UART_HandleTypeDef g_huart*`
- `HAL_*_MspInit`
- `HAL_*_MspPostInit`
- duplicate `USARTx_IRQHandler`, `TIMx_IRQHandler`, `DMAx_IRQHandler`
- full replacement init functions such as `Buck_ADC_Init()`, `Console_UART_Init()`, or `Motor_TIM_Init()`

Focused searches:

```powershell
rg -n "HandleTypeDef|HAL_.*MspInit|MspPostInit|IRQHandler|MX_.*_Init" Core/Src Core/Inc
rg -n "ADC_HandleTypeDef|TIM_HandleTypeDef|HRTIM_HandleTypeDef|UART_HandleTypeDef" Core/Src Core/Inc
```

## CubeMX IOC Workflow

When the user wants peripheral configuration changed through CubeMX:

1. Read the current `.ioc`, relevant generated headers/sources, and runtime entrypoint.
2. Edit `.ioc` only for narrow, reviewable changes with a clear existing key/value pattern.
3. For clock tree changes, complex HRTIM/DMA/ADC trigger chains, or pin conflicts, prefer CubeMX-recognized keys from the current project or local STM32Cube examples before editing. Use focused searches such as:

```powershell
rg -n "ExternalTrigConv=.*HRTIM|HAL_HRTIM_ADCTriggerConfig|HRTIM1\.ADCTrigger" "$env:USERPROFILE\STM32Cube\Repository" -g "*.ioc" -g "*.c" -g "*.h"
```

4. After editing `.ioc`, run CubeMX generation yourself when CubeMX is installed locally. Do not ask the user to regenerate only because the file was changed.
5. Locate CubeMX in this order:
   - `$env:STM32CubeMX_PATH`
   - known local install paths such as `E:\stm32cubemx\stm32cubemx`
   - project or machine documentation
6. Generate through CubeMX CLI with a temporary script:

```text
config load "<absolute\path\project.ioc>"
project generate
exit
```

```powershell
& "$env:STM32CubeMX_PATH\jre\bin\java.exe" -jar "$env:STM32CubeMX_PATH\STM32CubeMX.exe" -q "<absolute\path\script.txt>"
```

7. Delete temporary CubeMX scripts after generation and verification unless the user asked to keep them.
8. Do not manually recreate generated files or patch generated sections outside `USER CODE BEGIN/END` to compensate for missing or rejected generation.
9. If CubeMX CLI removes the expected `.ioc` keys, reports an error, or generated code does not contain the expected peripheral setup, conclude that CubeMX did not accept the configuration. Return to CubeMX GUI or find legal `.ioc` keys; do not hand-patch generated code as a substitute.
10. After generation, inspect the generated files, `MX_*_Init()` calls, interrupt ownership, and build output before continuing application edits. For ADC/HRTIM/DMA changes, specifically check `adc.c/h`, `hrtim.c/h`, `dma.c/h`, `stm32xx_it.c`, `main.c` init order such as `MX_DMA_Init()` before `MX_ADC*_Init()`, and the narrowest project build command.

## Verification

For every planned change, choose the narrowest useful feedback loop:

- Build only: structural or compile-time changes.
- PC-side test/replay: pure logic, parsers, protocols, PID, state machines, calibration transforms.
- Serial smoke check: Bluetooth/UART command paths.
- On-board hardware check: motors, sensors, timers, PWM, DMA, encoders, IMU, camera, timing behavior.
- RTOS check: clean-build map ownership, static object budget, task stack high-water, deadline misses, queue drops, disconnect behavior, and worst-load control timing.

Do not claim verification that was not run. If hardware is required, state the exact on-board check the user should perform.

## Output Style

Keep output short and operational.

Mapping:

```text
PROJECT.md 已更新/保持不变。
当前地图：...
不明确事实：...
下一步：...
```

Planning:

```text
PROJECT.md 已更新/保持不变。
推荐方案：...
得分/比赛影响：...
优点：...
缺点/风险：...
适用条件：...
最快上板验证：...
保底/降级方案：...
不建议的接入点：...
不建议原因：...
备选方案：...（仅当权衡明显不同时）
备选优点：...
备选缺点/风险：...
备选适用条件：...
验证：...
等待明确代码编辑确认。（仅当当前消息未授权编辑代码）
```

Implementation:

```text
已实现：...
已验证：...
仍需硬件检查：...
```
