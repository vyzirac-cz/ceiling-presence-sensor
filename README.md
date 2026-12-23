# Ceiling Presence + Air Quality Sensor (v3.0 — Cost-Optimized, Single-Sided Economic PCBA)

Standalone, shareable hardware repository built with [`llm-cad`](https://github.com/draon7/llm-cad). Based on [`vyzirac-cz/ceiling-presence-sensor`](https://github.com/vyzirac-cz/ceiling-presence-sensor) (v2.4), redesigned for **100% single-sided JLCPCB Economic PCBA** (`Ø 50.0 mm`, 4-layer) while keeping full sensor reliability (**PIR `EKMC1601111`**, **24 GHz `HLK-LD2410C`**, **`VEML6030` Lux**, **`SCD40` CO₂**, **`SGP41` VOC/NOx**, and **`TPS3823-33` HW Watchdog**).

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
| `UART1_TX` / `UART1_RX` | `GPIO6` / `GPIO7` | `HLK-LD2410C` (`256000` baud; `1 kΩ` `R12` anti-back-powering on TX) |
| `GPIO8_STRAP` | `GPIO8` | Dedicated `10 kΩ` pull-up (`R16`) for deterministic Download Boot |
| `BOOT` / `RESET` | `GPIO9` / `EN` | `SW1` tactile button; `R4/C13` RC reset |
| `USB_D-` / `USB_D+` | `GPIO12` / `GPIO13` | Native USB-Serial/JTAG via `U11` (`USBLC6-2SC6`) |
| `STATUS_LED` | `GPIO18` | Diagnostic green LED (`R7` `1 kΩ`) |
| `WDT_WDI` | `GPIO19` | `TPS3823-33DBVR` (`U10`) → `R13` (`1 kΩ`) → `SJ_WDT` solder jumper → `EN` |
| `SENS_3V3_EN` | `GPIO20` | Enables `U9` (`AP2112K-3.3` + `R19` `10 kΩ` discharge) |
| `RADAR_5V_EN` | `GPIO21` | Enables `Q1/Q2` soft-start high-side switch for `V5_RADAR` |

See [`DECISIONS_AND_MFG.md`](DECISIONS_AND_MFG.md) for the detailed cost breakdown vs. v2.4 and manual THT assembly notes.
