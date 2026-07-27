# Peripheral Patterns

Use this reference for MaixCAM-side UART/GPIO/I2C/SPI/PWM/ADC code. Verify exact pin names, device paths, and function names against the board and official docs.

## UART Rule For STM32 Links

UART is usually the machine-readable bridge from MaixCAM vision to STM32 control. The exact frame is project-specific, but it must define:

- fixed baud rate
- fixed frame format for that project
- `frame_id` or timestamp
- valid/invalid field
- line framing, and checksum only when reliability or noise requires it
- non-blocking read/write in the vision loop

## UART Skeleton

```python
from maix import app, err, pinmap, sys, time, uart

device_id = sys.device_id()
if device_id == "maixcam2":
    pin_function = {
        "A21": "UART4_TX",
        "A22": "UART4_RX",
    }
    device = "/dev/ttyS4"
else:
    pin_function = {
        "A16": "UART0_TX",
        "A17": "UART0_RX",
    }
    device = "/dev/ttyS0"

for pin, func in pin_function.items():
    err.check_raise(pinmap.set_pin_function(pin, func), f"set pin {pin} failed")

serial = uart.UART(device, 115200)

while not app.need_exit():
    rx = serial.read()
    if rx:
        # parse commands without blocking the vision loop
        pass

    serial.write_str("VISION,0,1,0,0.00,-1,-1,0,0,0\r\n")
    time.sleep_ms(10)
```

Do not assume these pins are correct for the user's wiring. Confirm board and wiring before deployment.

## Protocol Shape

Do not force one universal protocol. Define fields based on the task. A compact CSV-like line is often enough during contest development:

```text
VISION,<frame_id>,<valid>,<class_id>,<confidence>,<cx>,<cy>,<w>,<h>,<latency_ms>\r\n
```

Other valid project-specific shapes include line tracking, target angle, QR payload, or obstacle distance fields. Always state units and invalid values. Checksum may be omitted for short bench wiring if line framing and timeout are enough.

## Command Handling

Keep commands small:

- `START`
- `STOP`
- `STATUS`
- `SET CONF <value>`
- `SET MODE <name>`

Keep command parsing simple. For MaixCAM contest scripts, a few explicit branches are usually better than a command framework.

## GPIO/I2C/SPI/PWM/ADC

Use official MaixPy modules and `pinmap.set_pin_function(...)` before opening peripheral objects.

Typical ownership:

- GPIO: simple trigger, LED, mode select, external ready/busy line.
- I2C/SPI: sensors or small displays; avoid adding unless score requires it.
- PWM: light control or simple actuator only when MaixCAM owns that hardware.
- ADC: battery/analog sensor monitoring only if wired to MaixCAM and verified.

For robot motor control, STM32 usually owns PWM/encoder/motor timing. Do not move motor ownership to MaixCAM without an explicit project decision.
