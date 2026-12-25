# Ceiling Presence + Air Quality Sensor (v3.2 — Cost-Optimized, Single-Sided Economic PCBA)

Standalone, shareable hardware repository built with [`llm-cad`](https://github.com/draon7/llm-cad). Based on [`vyzirac-cz/ceiling-presence-sensor`](https://github.com/vyzirac-cz/ceiling-presence-sensor) (v2.4), redesigned for **100% single-sided JLCPCB Economic PCBA** (`Ø 49.8 mm`, 4-layer) while keeping full sensor reliability (**PIR `EKMC1601111`**, **24 GHz `HLK-LD2410C`**, **`VEML6030` Lux**, **`SCD40` CO₂**, **`SGP41` VOC/NOx**, and **`TPS3823-33` HW Watchdog**).

## v3.2 Audit Sign-Off (`7/7` Independent EMC Gates PASS)
- **Planar 0-Via `F.Cu` Buck Hot Loop (`v3.2`):** `U1`, `L1`, `C5`, `D6`, `R3`, `R2` routed strictly on `F.Cu` (`net_layers`) with **`0` vias and `0.00 mm` `B.Cu`**: `BUCK_SW = 7.10 mm` *(was `24.85 mm`, `4` vias)*, `BUCK_CB = 1.85 mm` *(was `17.11 mm`, `4` vias)*, `BUCK_FB = 4.30 mm` *(was `9.15 mm`, `2` vias)*. `USB` skew improved to **`0.72 mm`**, `V3V3_SENS = 0.30 mm`, total vias reduced to **`159`** (`-22`).
- **Buck Feedback (`P0-1`):** `R3.2` connected to `GND` (`R2 = 120 kΩ`, `R3 = 20 kΩ` → `V_BUCK = 5.355 V`).
- **USB-C Oval Shield Slots (`P0-3`):** `J3` (`TYPE-C-31-M-12`) emits `4×` milled `G85` oval slots (`0.6 × 1.7 mm` & `0.6 × 1.2 mm`; `7` total including `3×` on `J1`).
- **Radar Socket Orientation (`P0-4`):** `U5` rotated `180°` at `[28.6, 16.0, 180.0]` so the plugged-in `22 × 16 mm` `HLK-LD2410C-P` extends `+Y` over the warm half, fully clear of `U6` Lux, dual thermal slots, and `U3` East antenna notch.
- **CPL Rotation Parity (`P0-5`):** Fixed `0°` double-flip (`J3 = 180.0°`, `D2/D4/D5/D6 = 0.0°`, `D1/D3 = 90.0°`).
- **Anti-Back-Powering (`P1-2`):** `R12 = 4.7 kΩ` (`C23162` Basic) + `R11 = 1 kΩ` (`C21190` Basic) clamps off-state `V5_RADAR` bleed to `≤ 0.526 V` (`< 0.55 V` POR).
- **Dual Milled Thermal Isolation Slots (`P1-3`):** Collinear slots isolate both `U4` PIR and `U7` `SCD40` with a `2.6 mm` routing bridge; firmware applies `2.50 °C` residual `SCD4x` temp offset (`0x241D`).
- **Verified Outputs:** `37/37` routed (`3.2 s`), `0` ERC/DRC/parity errors, **`0.000000 mm³`** OCCT clash vs 85-solid `board.step`, **`$103.55`** live JLCPCB estimate (`5` PCB / `2` PCBA Top-SMT Economic).

## Quick Start

### Option A — Order Directly from JLCPCB (No Toolchain Needed)
All ready-to-order manufacturing outputs are tracked under [`deliverables/`](deliverables/):
- Gerbers & drill files (upload ZIP or Gerber folder as **4-layer, 1.6 mm, Ø 50 mm**)
- [`deliverables/bom.csv`](deliverables/bom.csv) — Bill of Materials with verified LCSC codes
- [`deliverables/cpl.csv`](deliverables/cpl.csv) — Pick-and-Place (**100% SMD on `Top` = 1-sided Economic PCBA**)
- [`deliverables/ceiling_presence_sensor_v3.kicad_pcb`](deliverables/ceiling_presence_sensor_v3.kicad_pcb) / `.kicad_sch` — KiCad 10 design files
- [`deliverables/release.json`](deliverables/release.json) — Automated verification scorecard

### Option B — Rebuild / Customize Using `llm-cad`
```bash
pip install -e ../llm-cad          # or: pip install git+https://github.com/draon7/llm-cad.git
llmcad build board.json --fast     # fast inner loop (placement, routing, zone refill, ERC/DRC)
llmcad build board.json            # full release (adds Gerbers, 3D STEP, PNG renders, release.json)
```

## Repository Layout
```text
ceiling-presence-sensor/
├── pyproject.toml           # Dependency on llmcad>=0.2.0
├── board.json               # Declarative board definition (Ø50mm circle, PIR slot, nets, parts)
├── design_rules.json        # Structured design intent & power/RF/thermal rules
├── datasheets/              # Stage-0 manufacturer datasheet summary & notes
├── library/
│   ├── ceiling_sensor.pretty/  # Self-contained custom KiCad footprints
│   └── parts/                  # Project-local Part Card v2 JSONs
├── firmware/                # Rust no_std Embassy firmware (100% pin-compatible with v2.4)
├── deliverables/            # Generated KiCad, Gerbers, BOM, CPL, STEP, renders, release.json
└── DECISIONS_AND_MFG.md     # Cost optimization breakdown vs. v2.4 & assembly instructions
```

## Pinout (ESP32-C6-MINI-1-N4 — 100% Compatible with `firmware/`)
| Signal | GPIO | Notes |
| :--- | :---: | :--- |
| `I2C_SDA` / `I2C_SCL` | `GPIO0` / `GPIO1` | `VEML6030` (`0x10`), `SGP41` (`0x59`), `SCD40` (`0x62`); `4.7 kΩ` pull-ups to `V3V3_SENS` |
| `PIR_OUT` | `GPIO2` | `Panasonic EKMC1601111` (sole `0→1` trigger) |
| `RADAR_OUT` | `GPIO3` | `HLK-LD2410C` binary presence backup |
| `UART1_TX` / `UART1_RX` | `GPIO6` / `GPIO7` | `HLK-LD2410C` (`256000` baud; `4.7 kΩ` `R12` + `1 kΩ` `R11` bleed anti-back-powering) |
| `GPIO8_STRAP` | `GPIO8` | Dedicated `10 kΩ` pull-up (`R16`) for deterministic Download Boot |
| `BOOT` / `RESET` | `GPIO9` / `EN` | `SW1` tactile button; `R4/C13` RC reset |
| `USB_D-` / `USB_D+` | `GPIO12` / `GPIO13` | Native USB-Serial/JTAG via `U11` (`USBLC6-2SC6`) |
| `STATUS_LED` | `GPIO18` | Diagnostic green LED (`R7` `1 kΩ`) |
| `WDT_WDI` | `GPIO19` | `TPS3823-33DBVR` (`U10`) → `R13` (`1 kΩ`) → `SJ_WDT` solder jumper → `EN` |
| `SENS_3V3_EN` | `GPIO20` | Enables `U9` (`AP2112K-3.3` + `R19` `10 kΩ` discharge) |
| `RADAR_5V_EN` | `GPIO21` | Enables `Q1/Q2` soft-start high-side switch for `V5_RADAR` |

See [`DECISIONS_AND_MFG.md`](DECISIONS_AND_MFG.md) for the detailed cost breakdown vs. v2.4 and manual THT assembly notes.
