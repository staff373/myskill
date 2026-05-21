# MCU 工程侦察模板

在真实硬件、COM 口、蓝牙或执行阶段请求中，先用本模板从当前工程提取事实，再向用户追问缺口。保持只读，不修改工程文件。

## 1. 侦察边界

- 只检查当前工作区、用户提供的工程目录，或明显属于该工程的子目录。
- 不扫描 unrelated 用户目录、系统凭据、SSH key、浏览器数据、云凭据或非项目文件。
- 优先使用 `rg --files` 和 `rg -n`。
- 遇到多个固件工程、多个构建目标或重复模块时，把结论标记为 `candidate`，不要当成事实。

## 2. 优先文件

先查工程入口和配置：

- STM32CubeMX: `*.ioc`, `Core/Src/main.c`, `Core/Src/usart.c`, `Core/Inc/usart.h`, `Core/Src/stm32*_it.c`
- PlatformIO: `platformio.ini`, `src/`, `include/`, `lib/`
- CMake: `CMakeLists.txt`, `cmake/`, `Src/`, `Inc/`
- Keil/IAR: `*.uvprojx`, `*.uvoptx`, `*.ewp`, `*.eww`
- Arduino/ESP: `*.ino`, `src/`, `include/`
- 通用控制模块: `pid.*`, `control.*`, `gimbal.*`, `servo.*`, `motor.*`, `bluetooth.*`, `uart.*`, `serial.*`, `protocol.*`, `param.*`, `config.*`, `telemetry.*`

## 3. 搜索模式

项目地图：

```powershell
rg --files
```

MCU、工程和串口配置：

```powershell
rg -n "STM32|ESP32|GD32|AT32|HAL_|LL_|SystemClock|MX_.*Init|BaudRate|UART|USART|Serial|Bluetooth|HC-05|HC-06|BT|DMA|IT" .
```

命令协议和解析器：

```powershell
rg -n "\"SET\"|\"STATUS\"|\"STATUS_REQ\"|\"DAT\"|\"TM_ON\"|\"TM_OFF\"|\"OK\"|cmd|command|parse|parser|strncmp|strcmp|sscanf|strtok|crc|frame|packet" .
```

可调参数、PID 和控制对象：

```powershell
rg -n "kp|ki|kd|PID|pid|gain|param|tune|setpoint|target|error|pan|tilt|yaw|pitch|gimbal|servo|motor|pwm|limit" .
```

遥测输出：

```powershell
rg -n "printf|sprintf|snprintf|Transmit|write|send|DAT|telemetry|debug|log|target|angle|error|out|lost|sat" .
```

持久化、读回和回滚线索：

```powershell
rg -n "EEPROM|FLASH|flash|save|load|readback|status|snapshot|default|factory|restore|baseline|config" .
```

安全限制：

```powershell
rg -n "limit|max|min|clamp|saturat|deadband|timeout|watchdog|stop|fault|current|angle|speed|pwm" .
```

## 4. 证据分级

标记为 `confirmed` 的情况：

- `BaudRate`、UART 实例、DMA/中断模式来自实际初始化函数或 `.ioc`。
- 命令字符串来自当前命令分发或解析逻辑。
- 参数 key 来自真实 `SET` handler、参数表、配置结构体、持久化结构或状态返回。
- `DAT` 字段来自实际格式化发送代码。
- 安全限制来自运行时 clamp、limit、fault、timeout、watchdog 或硬件限位逻辑。

标记为 `candidate` 的情况：

- 只出现在注释、README、旧文件、示例、备份、未引用模块或生成残留。
- 同名参数有多个来源，无法判断当前构建目标。
- 协议有文本和二进制两套实现，当前入口不明确。
- 遥测字段能看到输出函数，但无法确认单位、采样率或缩放系数。

标记为 `missing` 的情况：

- 工程中没有发现该事实。
- 发现的信息不足以决定真实参数、范围、命令格式、单位、采样率或安全阈值。

## 5. 输出侦察结果

在前置条件不完整时，输出紧凑中文清单：

```md
**用户已提供**
- ...

**工程已确认**
- ...

**候选但需确认**
- ...

**还需要你提供**
- ...
```

只追问生成可信调参协议所需的最小缺口。不要要求用户重复提供工程中已经确认的事实。

## 6. 不能做的事

- 不因为变量名像 `pan_kp`、`tilt_kd` 就假设它们可运行时调节；必须看到参数表、命令 handler、状态读回或用户授权。
- 不把代码里的默认值当成当前设备实际值，除非状态读回逻辑或用户确认支持读取当前值。
- 不把注释中的协议格式当成真实协议，除非当前解析器或发送器匹配。
- 不为了补齐协议而创造 `SET`、`STATUS_REQ`、`TM_ON`、`TM_OFF` 等命令。
