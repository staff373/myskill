# CubeMX Ownership And Generation

Use this reference only when STM32 CubeMX owns a touched peripheral or the active `.ioc` must change.

## Ownership Gate

Treat `*.ioc`, generated `Core/Src/*`, `Core/Inc/*`, and `cmake/stm32cubemx/*` as the initialization source of truth.

Before editing:

1. Inspect generated `adc`, `tim/hrtim`, `usart`, `gpio`, `dma`, MSP, IRQ, and `main` files relevant to the change.
2. Assign one owner:
   - Generated: handles, clocks, GPIO modes, MSP, NVIC, DMA, IRQ skeletons, and `MX_*_Init()`.
   - Application/BSP: behavior, control, protection, status, and public APIs using generated handles.
   - Protocol: parsing and public API calls, never duplicate UART initialization.
3. Include generated headers and reuse handles such as `hadc1`, `htimx`, `hhrtim1`, and `huartx`.
4. Keep `MX_*_Init()` calls in the generated startup path.
5. Stop if a required generated file or handle is missing.

Do not add duplicate `HandleTypeDef` globals, `HAL_*_MspInit`, `MspPostInit`, IRQ handlers, or full replacement peripheral init functions in user modules.

Focused checks:

```powershell
rg -n "HandleTypeDef|HAL_.*MspInit|MspPostInit|IRQHandler|MX_.*_Init" Core/Src Core/Inc
rg -n "ADC_HandleTypeDef|TIM_HandleTypeDef|HRTIM_HandleTypeDef|UART_HandleTypeDef" Core/Src Core/Inc
```

## IOC Workflow

1. Read the current `.ioc`, generated source/header, and runtime init order.
2. Edit only narrow keys with a confirmed current-project or official-example pattern.
3. For clock trees, HRTIM/DMA/ADC trigger chains, or pin conflicts, find legal CubeMX keys before editing.
4. Run CubeMX generation locally when available; do not leave regeneration to the user after changing `.ioc`.
5. Locate CubeMX via `$env:STM32CubeMX_PATH`, known local installation paths, or project documentation.
6. Generate with a temporary script:

```text
config load "<absolute\path\project.ioc>"
project generate
exit
```

```powershell
& "$env:STM32CubeMX_PATH\jre\bin\java.exe" -jar "$env:STM32CubeMX_PATH\STM32CubeMX.exe" -q "<absolute\path\script.txt>"
```

7. Remove temporary generation scripts after verification.
8. Do not patch generated sections outside `USER CODE BEGIN/END` to compensate for failed generation.
9. If CubeMX removes keys, rejects the config, or omits the expected setup, find legal keys or use the GUI; do not hand-patch generated output as a substitute.
10. Recheck generated files, init order, handles, MSP, DMA, IRQ ownership, and the narrowest clean build.

For ADC/HRTIM/DMA changes, specifically inspect `adc.c/h`, `hrtim.c/h`, `dma.c/h`, `stm32xx_it.c`, and ordering such as `MX_DMA_Init()` before ADC initialization.
