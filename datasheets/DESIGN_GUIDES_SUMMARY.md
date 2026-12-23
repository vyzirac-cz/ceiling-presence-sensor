# Stage-0 Design Guide & Datasheet Summary

Summary of key electrical, pinout, and layout constraints extracted from official manufacturer datasheets for `ceiling-presence-sensor` v3.0.

| Ref | Part / MPN | LCSC | Key Constraints & Layout Rules |
| :--- | :--- | :--- | :--- |
| `U3` | `ESP32-C6-MINI-1-N4` | `C5736265` | 3.0–3.6 V supply (~350–400 mA TX peak). Antenna placed at East perimeter (`Rmax <= 24.9 mm`) with 4-layer copper keepout directly under antenna (`[-6.6..6.6] x [-11.0..-5.6]`). `GPIO8` (`pin 22`) has dedicated `R16` `10 kΩ` pull-up to `V3V3` (separated from `GPIO20` `SENS_3V3_EN`). `GPIO12/13` = native USB D-/D+. |
| `U1` | `TI LMR16006XDDCR` | `C87080` | 4–60 V input, 0.6 A, 700 kHz **non-synchronous** buck (`TSOT-23-6`). Pinout: `1=CB, 2=GND, 3=FB, 4=SHDN, 5=VIN, 6=SW`. `V_FB = 0.765 V`; `R2 = 120 kΩ` (`C25808`) / `R3 = 20 kΩ` (`C4184`) -> **`5.355 V`** before `D5` (`B5819W`, `C8598`, Basic `SOD-123`) -> `~4.9–5.0 V` post-OR-ing. Requires external freewheeling catch diode **`D6` (`SS310`, `C85658`)** from `GND` to `SW` and `C5` (`100 nF`) bootstrap cap `CB↔SW`. |
| `L1` | `Sunlord SWPA4030S220MT` | `C83472` | 4×4×3 mm shielded inductor, `22 µH`, `I_rms = 1.0 A`, `I_sat = 1.3 A` (adequate margin for 0.6 A buck peak load). |
| `U2, U9` | `Diodes AP2112K-3.3TRG1` | `C51118` | 600 mA LDO with `EN` (`SOT-23-5`: `1=VIN, 2=GND, 3=EN, 4=NC, 5=VOUT`). No internal active output discharge -> `R19` (`10 kΩ`) added on `V3V3_SENS` to guarantee clean rail reset. |
| `U10` | `TI TPS3823-33DBVR` | `C7719` | 1.6 s HW watchdog + 2.93 V brown-out supervisor (`SOT-23-5`: `1=nRESET, 2=GND, 3=nMR, 4=WDI, 5=VDD`). `GPIO19` drives `WDI`; `R13` (`1 kΩ`) + bare-ENIG solder jumper **`SJ_WDT`** isolate `nRESET` from `EN` for JTAG debug. |
| `U11` | `ST USBLC6-2SC6` | `C7519` | Flow-through USB 2.0 ESD array (`SOT-23-6`) right behind `J3` (`TYPE-C-31-M-12`). |
| `U4` | `Panasonic EKMC1601111` | `C2684441` | PaPIRs THT (`Ø 11 mm` base, `Ø 9.5 mm` lens). Sole `0→1` presence trigger (`GPIO2`). Thermally isolated by milled `0.9 × 11.0 mm` PCB slot + `R18 = 100 Ω` / `C28 = 22 µF` / `C14 = 100 nF` RC filter against `205 mA` `SCD40` pulses. |
| `U5` | `Hi-Link HLK-LD2410C` | `C19723500` | 24 GHz mmWave radar (`5V`, `UART1` 256000 baud + `OUT`). Mounted via **raised 5-pin 2.54 mm vertical header** so low-profile SMD parts fit beneath the radar PCB while keeping `U4`, `U6`, `U7`, `U8`, and `U3` antenna unobstructed. |
| `U6` | `Vishay VEML6030` | `C132182` | Top-view OPLGA-6 lux sensor (`2×2 mm`, I²C `0x10`, `ADDR=GND`). |
| `U7` | `Sensirion SCD40-D-R2` | `C3659421` | Photoacoustic CO₂ sensor (`10.1×10.1 mm`, I²C `0x62`). Requires local `C26` (`10 µF`) + `C18` (`100 nF`) for `205 mA` IR LED pulses. |
| `U8` | `Sensirion SGP41-D-R4` | `C3659325` | VOC/NOx gas sensor (`2.44×2.44 mm`, I²C `0x59`). `R17` (`10 Ω`) + `C19` (`100 nF`) filter on `VDD`; `C27` (`1 µF`) on `VDDH`; pin 4 tied to `GND`. |
| `J1` | `Degson 15EDGVC-3.5-04P` | `C7466035` | 3.5 mm 4-pin vertical THT pluggable header (`8 A / 300 V`), mounted on `B.Cu` (ceiling-facing). Drop-in cost-optimized replacement for Phoenix Contact `1843622`. |

## Datasheet References (Download Notes)
- Texas Instruments `LMR16006`: https://www.ti.com/product/LMR16006
- Texas Instruments `TPS3823`: https://www.ti.com/product/TPS3823
- Diodes Inc. `AP2112K-3.3`: https://www.diodes.com/part/view/AP2112K
- Espressif `ESP32-C6-MINI-1`: https://www.espressif.com/sites/default/files/documentation/esp32-c6-mini-1_mini-1u_datasheet_en.pdf
- Sensirion `SCD40`: https://sensirion.com/products/catalog/SCD40
- Sensirion `SGP41`: https://sensirion.com/products/catalog/SGP41
- Vishay `VEML6030`: https://www.vishay.com/en/product/84366/
- Panasonic `EKMC1601111`: https://industry.panasonic.eu/products/devices/sensors/motion-sensors/papirs-motion-sensors
- Hi-Link `HLK-LD2410C`: https://www.hlktech.net/index.php?id=1182
- Degson `15EDGVC-3.5-04P`: https://www.degson.com/

> Note: Local PDF copies were not bundled in git (sandbox has no outbound PDF fetch); `manifest.json` records verified part parameters only without placeholder checksums.
