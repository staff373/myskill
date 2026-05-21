---
name: embedded-competition-map
description: Lightweight current-project map and goal-clarification workflow for competition embedded projects. Use when starting or reviewing an STM32, K230, MaixCAM, MCU, robot car, line-following, motor-control, sensor, UART, timer, DMA, PWM, encoder, PID, or contest firmware project; when reading contest PDFs or requirement docs; when the user wants a new embedded project folder planned; when maintaining PROJECT.md; when deciding where a feature should connect before code edits; or when preventing an agent from changing firmware before understanding the project structure.
---

# Embedded Competition Map

Use this skill to keep a competition embedded project understandable without turning it into a heavy documentation process.

## Design Intent

Use this skill for lightweight contest embedded projects where speed matters, but structural clarity matters more than blind editing.

The goal is to help the agent understand the current project, clarify the contest objective, choose safe integration points, and maintain one compressed `PROJECT.md` so future edits do not make the firmware tangled.

This is not a PRD, ADR, issue-tracking, architecture-governance, or project-history skill. Do not turn it into a heavy process.

The core job is:

```text
Read the project narrowly.
Clarify the current contest goal.
Maintain one short PROJECT.md current-project map.
Plan where changes should connect.
Do not edit code until the user explicitly confirms implementation.
```

## First Principles

- Treat `PROJECT.md` as a current engineering map, not a history log.
- Record only facts that are valid now.
- Replace or delete stale facts instead of appending history.
- Do not record agent reasoning, chat summaries, progress logs, diary entries, or long TODO lists.
- Keep `PROJECT.md` under 200 lines. Target 80-120 lines for normal contest projects.
- Default to read-only for code. The only default write target is `PROJECT.md`.
- Prefer quality and structure protection over speed.
- If code and documentation conflict, trust current code after verifying the executed path.
- Goal clarification is mandatory; asking the user questions is conditional.

## Default Mode

Start in map-and-plan mode.

If the user asks to understand, plan, organize, map, review structure, create a new contest project folder, maintain project context, or decide where a feature belongs:

1. Read the project narrowly.
2. Clarify the current goal from the project map, task docs, source, and user request.
3. Create or update `PROJECT.md`.
4. Give the current map and integration guidance.
5. Do not edit code.

If the user asks to implement or change code:

1. Read `PROJECT.md` first if it exists.
2. Read the narrow project entrypoints.
3. Clarify the current goal and acceptance criteria before choosing integration points.
4. Update `PROJECT.md` if current facts are missing or stale.
5. Propose the integration plan.
6. Stop and ask for confirmation before editing code.

## Code-Edit Confirmation Gate

Do not treat ambiguous follow-ups as permission to edit code.

Phrases such as `按建议来`, `继续`, `可以`, `照这个方向`, `下一步`, `looks good`, or `OK` mean the user accepts the direction, but they do not authorize code edits by themselves.

Only edit code after the latest user message explicitly authorizes implementation or file changes, for example:

- `确认开始改代码`
- `开始实现`
- `修改代码`
- `按这个方案实现`
- `apply the patch`
- `edit the code`
- `implement this in <specific files/modules>`

If intent is unclear, stay in map-and-plan mode and ask for explicit confirmation before editing code. Updating `PROJECT.md` remains the only default write action.

## Narrow Read Order

Read only enough to build or refresh the project map. Do not scan broad personal directories or generated vendor code.

1. `PROJECT.md`
   - Read first if present.
   - If absent, create it only when the current directory is intended to be the embedded project root or the user asks to initialize the map.

2. Root project notes
   - Read concise root `README*` or contest notes.
   - Do not import long `project_status` logs wholesale. Use them only if the user points to them or current code needs clarification.

3. Contest and requirement documents
   - Read the specific PDF, image, markdown, or notes when the user points to a contest problem, task statement, or requirement document.
   - Extract only the current target, constraints, acceptance criteria, hardware enable/disable rules, and verification clues.
   - Do not copy the full problem statement into `PROJECT.md`.

4. Build and generator entrypoints
   - Inspect files such as `CMakeLists.txt`, `CMakePresets.json`, `*.ioc`, `*.uvprojx`, `.project`, `.cproject`, Makefiles, flash scripts, or VSCode tasks.
   - Use these to identify the actual build target and user source files.

5. Runtime entrypoints
   - Read `Core/Src/main.c`, `main.cpp`, `App_Init`, `App_RunOnce`, loop functions, and scheduler/task startup.
   - Identify init order, poll order, and callback dispatch.

6. User modules
   - List user-owned directories such as `app_*`, `bsp_*`, `driver_*`, `module_*`, `User`, `Src`, `Inc`, `vision_*`, `protocol_*`.
   - Prefer headers first to learn public interfaces.
   - Open `.c/.cpp/.py` implementations only for modules relevant to the map or requested change.

7. Interrupt and callback paths
   - Use focused search for `IRQHandler`, `Callback`, `HAL_UART`, `HAL_TIM`, `ReceiveToIdle`, `DMA`, `EXTI`, `RxCplt`, `ErrorCallback`.
   - Read only the matching user-code callbacks and their immediate dispatch targets.

8. Verification clues
   - Look for build, flash, smoke, serial, test, verify, replay, fixture, or calibration scripts.
   - Ignore `build/`, `Drivers/`, `CMSIS/`, HAL library sources, old zip files, and backup projects unless a current entrypoint references them.

## Goal Clarification Gate

Clarify the goal before planning or implementing, especially when a contest PDF, requirement note, or feature request is involved.

Do not ask the user for facts that are already clear from `PROJECT.md`, the current source, the task document, or the current request. Instead, state the derived fact and use it.

Ask only blocking questions whose answers would change:

- Architecture or ownership boundaries.
- Hardware enable/disable behavior.
- Acceptance criteria or scoring.
- Runtime state transitions, stop conditions, or safety behavior.
- Parameter ranges, persistence, or field-tuning entrypoints.
- Verification method.

For non-blocking gaps, state a default assumption and proceed in map-and-plan mode.

When questions are needed:

- Ask at most 8 blocking questions.
- Separate `Must confirm` from `Default assumption` when useful.
- Ask specific engineering questions, not vague preference questions.
- Provide a recommended answer for every question.
- Explain briefly why the answer affects integration, verification, or hardware behavior.

Professional question directions, in priority order:

1. Contest target and boundary: which requirement or problem item is active, and which parts are out of scope.
2. Acceptance criteria: laps, time, direction, tolerance, stop condition, scoring, and required disabled modules.
3. Hardware state: which sensors, motors, cameras, IMU, UARTs, and power domains must be active or inactive.
4. Control ownership: which app state machine owns the behavior, which module is only an entrypoint, and where business logic must not go.
5. Parameter entrypoints: what is field-tunable, valid range, runtime-only versus Flash-persistent.
6. Failure behavior: line loss, IMU offline, timeout, false corner, serial error, sensor noise, and completed-run behavior.
7. Feedback loop: narrow build check, PC replay/test, serial smoke check, and on-board hardware check.

Example:

```text
Question: When should the lap counter increment?
Recommended: increment after a completed turn, when Track_Poll observes the TURNING -> RECOVER_LINE transition; count 4 completed valid corners as 1 lap.
Reason: counting in CORNER_DETECT can double-count while the gray sensors keep seeing the same corner pattern.
```

## PROJECT.md Absorption

Questioning can be wider than documentation. `PROJECT.md` must stay compressed.

Write only final current facts that affect future engineering:

- Current contest objective and acceptance criteria.
- Hardware and module enable/disable boundaries.
- Integration ownership rules.
- Verification commands or smoke checks.
- Guardrails that prevent wrong edits.

Do not write:

- The question-and-answer history.
- Rejected options unless they are permanent guardrails.
- Long problem statements.
- Agent reasoning, debate, or temporary uncertainty.

If adding a clarified goal would make `PROJECT.md` too long, replace stale or lower-value facts instead of appending. Keep the hard limit under 200 lines.

## PROJECT.md Shape

Use this structure unless the existing `PROJECT.md` is already better and still concise:

```md
# Project Map

## Goal
- Current contest objective.
- Explicit non-goals if they prevent wrong implementation.

## Hardware
- MCU/board.
- Key sensors, actuators, camera/vision modules, communication links.
- Critical UART/TIM/PWM/DMA/GPIO/ADC/encoder ownership.

## Code Map
- Which directories are generated/vendor code.
- Which directories are user app, BSP/driver, algorithm, protocol, or vision code.
- Main public interfaces the agent should use.

## Runtime
- Init order.
- Main loop/task order.
- Important callback/interrupt dispatch.

## Integration Rules
- Where new behavior should connect.
- Where it should not connect.
- Layering rules that protect the contest project from becoming tangled.

## Verification
- Minimal build command.
- Flash/run method if known.
- Serial or on-board smoke checks.
- PC-side tests or replay checks if available.

## Guardrails
- Things not to casually rewrite.
- Known fragile assumptions, timing constraints, hardware dependencies, or field-test requirements.
```

Rules:

- Keep each section short.
- Prefer module-level facts over function internals.
- Do not explain every function. Use headers and implementation files for function detail.
- Keep uncertainty explicit but small. Use `TBD` only for facts that affect integration or verification.
- Remove resolved `TBD` entries instead of preserving old uncertainty.

## Integration Planning

Every plan must include these four items:

```text
Recommended integration point
Not recommended integration point
Short reason
Verification method
```

When the user proposes a method, evaluate whether it fits the current map. If a lighter, safer, or more verifiable method exists, provide it.

Offer:

- One recommended plan.
- At most one alternative plan when it materially helps.

Do not list many options by default.

Example:

```text
Recommended: connect the new tuning command in app_bt and call app_track/app_turn parameter setters.
Not recommended: parse the command directly inside HAL_UARTEx_RxEventCallback or main.c.
Reason: app_bt owns Bluetooth command parsing; keeping decisions in app modules preserves the current layer split.
Verification: build, then run PING, GET, SET <param>, STATUS over UART5.
```

## Architecture Protection

Before suggesting code changes, check whether the change would:

- Put business or contest behavior into CubeMX generated sections.
- Bypass an existing app/BSP interface.
- Make an ISR or HAL callback do parsing, control decisions, or blocking work.
- Add a new module that is only a shallow pass-through.
- Duplicate hardware ownership across modules.
- Make verification harder than the current structure.

If the user's requested method would make the structure worse, say so directly and propose the smallest safer path.

## Verification Discipline

For every planned change, identify the narrowest useful feedback loop:

- Build only, when the change is structural or compile-time.
- PC-side test/replay, for pure logic, parsers, protocols, PID, state machines, and calibration transforms.
- Serial smoke check, for Bluetooth/UART command paths.
- On-board hardware check, for motors, sensors, timers, PWM, DMA, encoders, IMU, camera, and timing behavior.

Do not claim verification that was not run. If hardware is required, state the exact on-board check the user should perform.

## Output Style

Keep results short and operational.

When only mapping:

```text
PROJECT.md updated.
Current map: ...
Unclear facts: ...
Next useful step: ...
```

When planning a change:

```text
PROJECT.md updated or unchanged.
Recommended integration point: ...
Not recommended: ...
Reason: ...
Verification: ...
Awaiting confirmation before code edits.
```

When asked to implement after confirmation, continue to protect `PROJECT.md`: update it only if current project facts changed.
