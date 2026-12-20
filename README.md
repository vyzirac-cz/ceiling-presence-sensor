# DIY Ceiling Presence Sensor (KiCad 10 + Rust `no_std`)

50 mm circular 4-layer ceiling sensor combining **PIR** (instant trigger), **24 GHz mmWave radar** (micro-motion hold), **VEML7700** lux sensor, and optional **SCD41 (CO₂)** + **SGP41 (VOC/NOx)** air quality sensors. Powered from a **24 V DC bus** via a removable 4-pin push-in pass-through clamp header (`PTSM 0,5/ 4-HV-2,5-THR`).

## Quick Links (1-Click Review)

| What | Direct Link |
| :--- | :--- |
| **Schematic (Zoomed Blocks)** | [1. Power & DC-DC](#1-power--dc-dc-24v--5v--33v) · [2. MCU & Debug](#2-mcu-esp32-c6--debug) · [3. Sensors & Air Quality](#3-sensors-pir--radar--lux--co2--voc) |
| **Schematic PDF (Vector)** | [loxone-presence-sensor-schematic.pdf](hardware/loxone-presence-sensor-schematic.pdf) |
| **Interactive Browser Viewer** | [Open in KiCanvas](https://kicanvas.org/?github=https://github.com/vyzirac-cz/ceiling-presence-sensor) *(works on Public repos)* |
| **PCB 3D Renders** | [Top (Room-Facing)](#pcb-top--bottom-ø-500-mm-4-layer) · [Bottom (Ceiling-Facing)](#pcb-top--bottom-ø-500-mm-4-layer) |
| **JLCPCB Order Pack** | [Gerbers + Drill ZIP](hardware/jlcpcb/loxone-presence-sensor-gerbers.zip) · [BOM CSV](hardware/jlcpcb/bom_jlcpcb.csv) · [CPL CSV](hardware/jlcpcb/cpl_jlcpcb.csv) |
| **3D CAD (FreeCAD Enclosure)** | [loxone-presence-sensor.step](hardware/step/loxone-presence-sensor.step) |
| **ERC / DRC Reports** | [ERC Report (0 errors)](hardware/erc_report.rpt) · [DRC Report (0 electrical errors)](hardware/drc_report.rpt) |
| **Rust `no_std` Firmware** | [main.rs](firmware/src/main.rs) · [fusion.rs](firmware/src/fusion.rs) · [ld2410.rs](firmware/src/ld2410.rs) · [veml7700.rs](firmware/src/veml7700.rs) · [loxone_udp.rs](firmware/src/loxone_udp.rs) |

---

## PCB Top & Bottom (`Ø 50.0 mm`, 4-Layer)

| Top — Room-Facing (`U4` PIR + Thermal Slot, `U5` 24GHz Radar, `U6` Lux, `U7` CO₂, `U8` VOC) | Bottom — Ceiling-Facing (`U3` ESP32-C6 + RF Keepout, `U1` EMC Buck, `U2` LDO, `J1` 24V Header) |
| :---: | :---: |
| ![PCB Top](hardware/renders/pcb_top.png) | ![PCB Bottom](hardware/renders/pcb_bottom.png) |

---

## Schematic Review (Zoomed Per Block)

### 1. Power & DC-DC (`24V → 5V → 3.3V`)
- `J1`: 4-pin vertical `PTSM 0,5/ 4-HV-2,5-THR` header for removable 2×4 pass-through clamp (data bus bridged inside clamp; zero stubs on PCB).
- Protection: `F1` (`250 mA` PTC) → `D1` (`SS34`) → `D2` (`SMBJ28A` TVS) → `FB1` (`600 Ω @ 100 MHz`) + `2× 4.7 µF / 100 nF` 50 V X7R.
- Buck `U1` (`LMR36510ADDA`, `400 kHz`, `22 µH`, `100 kΩ / 24.9 kΩ = 5.016 V`) → LDO `U2` (`TLV75533PDBV`, `3.3 V / 500 mA`).
- EMC loops locked on `B.Cu` (`0` vias): `SW` = `5.37 mm` (`1.0 mm` wide), `BOOT` = `1.72 mm`, `FB` = `10.84 mm` (uncut `In1.Cu` GND plane).

![Power and DC-DC Schematic](hardware/renders/review_01_power_dcdc.png)

### 2. MCU (`ESP32-C6-MINI-1`) & Debug
- Native USB-Serial/JTAG on `J3` (`JST-SH 6-pin`: `3V3`, `GND`, `USB_D-`, `USB_D+`, `RESET`, `BOOT`) + tactile `SW1` (`BOOT`).
- Strapping pins (`GPIO4/5/8/9/15`) kept clean; `R4/C13` (`10 kΩ / 1 µF`) RC reset on `EN`; `R5/R6` (`4.7 kΩ`) I2C pull-ups; `D3` diagnostic LED on `GPIO18`.

![MCU and Debug Schematic](hardware/renders/review_02_mcu_debug.png)

### 3. Sensors (PIR + 24GHz Radar + Lux + Optional CO₂ / VOC)
- Shared I2C bus (`GPIO0` SDA / `GPIO1` SCL): `VEML7700` (`0x10`) + optional `SCD41` CO₂ (`0x62`) + optional `SGP41` VOC/NOx (`0x59`).
- `U4` (`EKMC1603111` PIR) on `GPIO2` (sole `0→1` trigger, thermally isolated by milled PCB slot).
- `U5` (`HLK-LD2410C` 24GHz mmWave) on `UART1` (`GPIO6/7`, `256000` baud) + backup `GPIO3`.

![Sensors and Air Quality Schematic](hardware/renders/review_03_sensors_aq.png)

<details>
<summary>Full A3 Schematic Overview (click to expand)</summary>

![Full Schematic](hardware/renders/schematic_preview.png)

</details>

---

## Pinout & I2C Map

| Signal / Bus | ESP32-C6 Pin | Destination | Notes |
| :--- | :--- | :--- | :--- |
| `I2C_SDA` / `I2C_SCL` | `GPIO0` / `GPIO1` | `U6` (`0x10`), `U7` (`0x62`), `U8` (`0x59`) | `4.7 kΩ` pull-ups to `+3V3` |
| `PIR_OUT` | `GPIO2` | `U4` (`EKMC1603111` pin 2) | Rising-edge wake / `0→1` trigger |
| `RADAR_OUT` | `GPIO3` | `U5` (`HLK-LD2410C` pin 3) | Binary presence backup |
| `UART1_TX` / `UART1_RX` | `GPIO6` / `GPIO7` | `U5` (`HLK-LD2410C` RXD / TXD) | `256000` baud binary telemetry |
| `USB_D-` / `USB_D+` | `GPIO12` / `GPIO13` | `J3` pins 3 & 4 | Native USB-Serial/JTAG flashing |
| `BOOT` / `RESET` | `GPIO9` / `EN` | `J3` pins 6 & 5, `SW1` | `10 kΩ` + `1 µF` RC reset |
| `STATUS_LED` | `GPIO18` | `R7` (`1 kΩ`) → `D3` | Off during normal run |
| `J1` (24V Bus Header) | Pin 1–4 | `1: +24V (OR)`, `2: GND (OR-BI)`, `3: Data+ (ZE, NC)`, `4: Data- (ZE-BI, NC)` | Mates with 2×4 pass-through clamp |

---

## Complete Bill of Materials (BOM)

| Designator | Value / Part | Package | MPN | LCSC | Qty | Assembly |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| `U3` | `ESP32-C6-MINI-1` | Module (PCB Ant.) | `ESP32-C6-MINI-1-N4` | `C5736265` | 1 | JLCPCB PCBA |
| `U1` | `LMR36510ADDA` | HTSOP-8-EP | `LMR36510ADDAR` | `C518664` | 1 | JLCPCB PCBA |
| `U2` | `TLV75533PDBV` | SOT-23-5 | `TLV75533PDBVR` | `C404027` | 1 | JLCPCB PCBA |
| `U6` | `VEML7700-TT` | Top-view SMD | `VEML7700-TT` | `C1850416` | 1 | JLCPCB PCBA |
| `U7` | `SCD41-D-R2` *(opt.)* | LGA-20 10.1×10.1 | `SCD41-D-R2` | `C3659294` | 1 | Optional PCBA / DNP |
| `U8` | `SGP41-D-R4` *(opt.)* | DFN-6 2.44×2.44 | `SGP41-D-R4` | `C3659325` | 1 | Optional PCBA / DNP |
| `F1` | `250 mA / 30 V` PTC | 1206 | `SMD1206P025TF/30` | `C70108` | 1 | JLCPCB PCBA |
| `D1` | `SS34` (40V/3A) | SMA | `SS34` | `C8678` | 1 | JLCPCB PCBA |
| `D2` | `SMBJ28A` (28V TVS) | SMB | `SMBJ28A` | `C113997` | 1 | JLCPCB PCBA |
| `FB1` | `600 Ω @ 100 MHz` | 0805 | `PZ2012U601-2R0TF` | `C1017` | 1 | JLCPCB PCBA |
| `L1` | `22 µH` (2.3A) | 6.3×6.3 mm | `SWPA6045S220MT` | `C169395` | 1 | JLCPCB PCBA |
| `J3` | `JST-SH 6-pin` | 1.0 mm SMD | `SM06B-SRSS-TB(LF)(SN)` | `C160405` | 1 | JLCPCB PCBA |
| `SW1` | `BOOT_BTN` | SMD Tactile | `TS-1187A-B-A-B` | `C318884` | 1 | JLCPCB PCBA |
| `D3` | Green LED | 0603 | `19-217/GHC-YR1S2/3T` | `C72043` | 1 | JLCPCB PCBA |
| `C1,C2` | `4.7 µF / 50 V` X7R | 1206 | `CL31B475KBHNNNE` | `C29823` | 2 | JLCPCB PCBA |
| `C6,C7` | `22 µF / 16 V` X5R | 0805 | `CL21A226MAQNNNE` | `C45783` | 2 | JLCPCB PCBA |
| `C9,C11,C15` | `10 µF / 16 V` | 0805 | `CL21A106KAYNNNE` | `C15850` | 3 | JLCPCB PCBA |
| `C4,C8,C13` | `1 µF / 16 V` | 0603 | `CL10A105KB8NNNC` | `C15849` | 3 | JLCPCB PCBA |
| `C3,C5,C10,C12,C14,C16–C19` | `100 nF / 50 V` X7R | 0603 | `CL10B104KB8NNNC` | `C14663` | 9 | JLCPCB PCBA |
| `R1,R2` | `100 kΩ` 1% | 0603 | `0603WAF1003T5E` | `C25803` | 2 | JLCPCB PCBA |
| `R3` | `24.9 kΩ` 1% | 0603 | `0603WAF2492T5E` | `C22962` | 1 | JLCPCB PCBA |
| `R4` | `10 kΩ` | 0603 | `0603WAF1002T5E` | `C25804` | 1 | JLCPCB PCBA |
| `R5,R6` | `4.7 kΩ` | 0603 | `0603WAF4701T5E` | `C23162` | 2 | JLCPCB PCBA |
| `R7` | `1 kΩ` | 0603 | `0603WAF1001T5E` | `C21190` | 1 | JLCPCB PCBA |
| **`J1`** | **4-pin 2.5mm Header** | **THR** | **`PTSM 0,5/ 4-HV-2,5-THR`** | `TME 1778573` | **1** | **Manual THT** |
| **`U4`** | **PIR Sensor** | **THT Ø11mm** | **`EKMC1603111`** | `C7588226` | **1** | **Manual THT** |
| **`U5`** | **24GHz mmWave Radar** | **5-pin 2.54mm** | **`HLK-LD2410C`** | `C5377586` | **1** | **Manual THT** |

---

## Review Checklist

- [ ] Verify `J1` pin order (`+24V`, `GND`, `Data+`, `Data-`) matches your removable 2×4 push-in clamp
- [ ] Verify `24 V → 5 V → 3.3 V` power protection & feedback divider (`100 kΩ / 24.9 kΩ = 5.016 V`)
- [ ] Verify `ESP32-C6` antenna keepout and `J3` debug connector pinout
- [ ] Decide which rooms populate optional `U7` (`SCD41` CO₂) and `U8` (`SGP41` VOC/NOx)
- [ ] Approve Gerbers + BOM + CPL for JLCPCB 4-layer order

---

## Firmware Quick Start (Rust `no_std`)

```bash
cd firmware
WIFI_SSID="YourSSID" WIFI_PASSWORD="YourPassword" ROOM_ID="obyvak" cargo run --release
```
- Target: `riscv32imac-unknown-none-elf` (`esp-hal` + `embassy`, `PowerSaveMode::None`)
- UDP telemetry on port `7000`: `<room_id>_p=<0|1>;<room_id>_l=<lux>` (`40 ms` edge duplicate + `20 s` heartbeat)
