# 受控 Skill 自我升级流程

当使用 `mcu-bluetooth-tuner` 时发现工具链调用、工程侦察规则、协议发现方式或重复项目模式错误，按本流程处理。默认只提出建议，不自动写回。

## 1. 触发条件

仅在这些情况下考虑写回：

- 用户明确说“写回 skill”、“升级 skill”、“记住这个规则”、“以后按这个方式”。
- 同一类工程中可复用的工具链或侦察规则被证明错误或缺失。
- 规则影响后续调参协议的事实提取、命令识别、参数识别、遥测识别或校验方式。

不要写回：

- 一次性项目特例。
- 没有证据支撑的猜测。
- 只适用于当前目录结构但没有可泛化价值的路径。
- 用户没有批准的永久修改。

## 2. 写回前先提案

在修改 skill 前，先用简短中文输出：

```md
**建议写回**
- 问题:
- 正确方式:
- 适用范围:
- 写回位置:
- 验证方式:
- 回滚方式:
```

只有用户批准后才执行写回。

## 3. 写回位置选择

- `SKILL.md`: 只写稳定的高层流程、硬性约束、何时读取 reference。
- `references/project-recon.md`: 写 MCU 工程侦察、工具链识别、搜索模式、证据分级、常见构建文件和目录规则。
- `references/scoring-patterns.md`: 写评分模式、遥测指标组合、目标函数选择规则。
- `references/rule-template.md`: 写最终调参协议的结构模板。
- `agents/openai.yaml`: 只在用户可见的默认提示或简介明显过期时同步。

优先修改 reference 文件，避免 `SKILL.md` 变成长文档。

## 4. 规则写法

- 把强证据规则写成 `must` / `do not`。
- 把项目族经验写成 `candidate pattern`，并要求用户确认或工程证据确认。
- 写清适用范围，例如 `STM32CubeMX + HAL`、`PlatformIO`、`Keil uvprojx`、`binary-frame protocol`。
- 不把某个工程的参数名、COM 口、baudrate、命令格式写成全局默认值。
- 不为了减少追问而引入猜测。

## 5. 验证

写回后必须运行：

```powershell
python 'C:\Users\1\.codex\skills\.system\skill-creator\scripts\quick_validate.py' 'C:\Users\1\.codex\skills\mcu-bluetooth-tuner'
```

如果校验失败，修复本次修改。若无法快速修复，使用 `apply_patch` 回退本次自己做的修改，不回退用户或其他任务的无关改动。

## 6. 回滚纪律

- 修改前先了解当前文件内容。
- 每次只改一个清晰主题。
- 发现新规则不可靠时，把它降级为 `candidate pattern` 或移除。
- 不使用 destructive git 命令回滚。
- 不创建 README、CHANGELOG 或无关辅助文档。
