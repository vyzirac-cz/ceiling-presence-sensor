# DIY Ceiling Presence Sensor (KiCad 10 + Rust `no_std`)

Drop-in 50 mm circular ceiling presence sensor combining **PIR** (instant trigger, zero through-wall false positives), **24 GHz mmWave radar** (micro-motion / breathing hold), and **VEML7700** ambient light sensing, powered from a **24 V DC home-automation bus** via a removable 4-pin `PTSM 0,5/ 4-HV-2,5-THR` pass-through clamp header and reporting presence/lux over **UDP**.

- **Interactive Browser Review (KiCanvas):** [Open schematic & PCB in KiCanvas](https://kicanvas.org/?github=https://github.com/vyzirac-cz/ceiling-presence-sensor)
- **Printable Vector Schematic:** [loxone-presence-sensor-schematic.pdf](hardware/loxone-presence-sensor-schematic.pdf)

---

## Visual Review

### Schematic (`0` ERC Errors, `0` Warnings)
![Schematic](hardware/renders/schematic_preview.png)

### 4-Layer Circular PCB (`Ø 50.0 mm`)
| Top (Room-Facing: PIR + Thermal Slot + 24 GHz Radar + Lux) | Bottom (Ceiling-Facing: ESP32-C6 + EMC DC-DC + Loxone 200358) |
| :---: | :---: |
| ![PCB Top](hardware/renders/pcb_top.png) | ![PCB Bottom](hardware/renders/pcb_bottom.png) |

---

## Hardware Architecture & Verification

| Feature | Implementation | Status |
| :--- | :--- | :--- |
| **Tree Pass-Through** | Single 4-pin vertical header `PTSM 0,5/ 4-HV-2,5-THR` (`J1`) for removable **Loxone Clamp Tree `200358`** (2×4 internal bridge — bus stays live even when sensor is unplugged, zero stubs on `TREE+/TREE-`) | Verified |
| **Input Protection** | `250 mA` PTC polyfuse (`F1`) → `SS34` reverse-polarity (`D1`) → `SMBJ28A` TVS (`D2`) → `600 Ω @ 100 MHz` ferrite (`FB1`) + `2× 4.7 µF` + `100 nF` 50 V X7R | Verified |
| **Power Cascade** | `24 V → 5 V` synchronous buck `LMR36510ADDA` (`400 kHz`, `22 µH`, `100 kΩ / 24.9 kΩ = 5.016 V`) → low-noise LDO `TLV75533PDBV` (`3.3 V / 500 mA`) | Verified |
| **EMC DC-DC Loops** | Locked on `B.Cu` (`0` vias): `SW` = `5.37 mm` (`1.0 mm` wide), `BOOT` = `1.72 mm`, `FB` = `10.84 mm` (uncut `In1.Cu` GND plane) | Verified |
| **MCU & RF** | `ESP32-C6-MINI-1-N4` (Wi-Fi 6, RISC-V, onboard PCB antenna flush with board edge + 4-layer RF keepout) | Verified |
| **Sensors** | Panasonic `EKMC1603111` PIR (with milled thermal isolation slot) + Hi-Link `HLK-LD2410C` (UART `256000` baud) + Vishay `VEML7700-TT` (`I2C 0x10`) + optional Sensirion `SCD41` CO₂ (`I2C 0x62`, `C3659294`) & `SGP41` VOC/NOx (`I2C 0x59`, `C3659325`) | Verified |
| **KiCad ERC / DRC** | **ERC:** `0` Errors, `0` Warnings · **DRC:** `0` shorts, `0` clearance, `0` unconnected (`100 %` routed, Freerouting `1000.00`) | Passed |

---

## JLCPCB Fabrication & Assembly Files

All production files are in [`hardware/jlcpcb/`](hardware/jlcpcb/):
- **Gerbers + Excellon Drill (4-layer):** [`loxone-presence-sensor-gerbers.zip`](hardware/jlcpcb/loxone-presence-sensor-gerbers.zip)
- **BOM (with LCSC codes):** [`bom_jlcpcb.csv`](hardware/jlcpcb/bom_jlcpcb.csv)
- **CPL (Pick-and-Place, 40 SMD parts):** [`cpl_jlcpcb.csv`](hardware/jlcpcb/cpl_jlcpcb.csv)
- **3D STEP (AP214 for FreeCAD enclosure):** [`hardware/step/loxone-presence-sensor.step`](hardware/step/loxone-presence-sensor.step)

### Manual THT Parts (4 parts soldered after JLCPCB PCBA)
1. `J1`: Phoenix Contact `PTSM 0,5/ 4-HV-2,5-THR` (`1778573`) — mates with Loxone Clamp Tree `200358`
2. `U4`: Panasonic `EKMC1603111` PaPIRs white-lens PIR sensor (`C7588226`)
3. `U5`: Hi-Link `HLK-LD2410C` 24 GHz mmWave radar module (5-pin `2.54 mm` header)

---

## Firmware (Rust `no_std`, ESP32-C6)

Located in [`firmware/`](firmware/) (`esp-hal` + `embassy`, target `riscv32imac-unknown-none-elf`, `PowerSaveMode::None` for `< 5 ms` UDP latency):
- **Sensor Fusion:** Only `PIR` rising edge (`GPIO2`) triggers `0 → 1`; `PIR || radar` holds `1`; configurable `5 s` holdover before `1 → 0`.
- **Loxone Virtual UDP Input (port `7000`):** `<room_id>_p=<0|1>;<room_id>_l=<lux>` sent immediately on edge + `40 ms` duplicate copy + `20 s` heartbeat.

```bash
cd firmware
WIFI_SSID="YourSSID" WIFI_PASSWORD="YourPassword" ROOM_ID="obyvak" cargo run --release
```
