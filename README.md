# Ceiling Presence + Air Quality Sensor (`v4.1` — JLCPCB `Y13`)

![Hardware](https://img.shields.io/badge/Hardware-v4.1%20(JLCPCB%20Y13)-0ea5e9?style=flat-square)
![PCB](https://img.shields.io/badge/PCB-%C3%98%2049.8%20mm%20%C2%B7%204--Layer-16a34a?style=flat-square)
![PCBA](https://img.shields.io/badge/JLCPCB-100%25%20Economic%20PCBA-f59e0b?style=flat-square)
![Checks](https://img.shields.io/badge/Checks-0%20ERC%20%C2%B7%200%20DRC%20%C2%B7%200%20Clashes-22c55e?style=flat-square)
![Firmware](https://img.shields.io/badge/Firmware-Rust%20no__std%20%C2%B7%20ESP32--C6-e11d48?style=flat-square)
![KiCad 10](https://img.shields.io/badge/CAD-KiCad%2010-314cb0?style=flat-square)

A compact **`Ø 49.8 mm` circular 4-layer ceiling sensor** combining **PIR** (`EKMC1601111`), **24 GHz mmWave radar** (`HLK-LD2410C`), **ambient light** (`VEML6030`), and optional **CO₂** (`SCD40/SCD41` over `I²C`). Engineered for **100% single-sided Top-SMT JLCPCB Economic PCBA** — **`$65.71` merchandise / `$77.55` shipped** with `−$10` coupon (live order **`Y13` / `SMT026122965892`**, strictly under EU IOSS `€150` = **`$0` customs duty**).

---

| Top — Room-Facing (`F.Cu` SMT + `U4`/`U5`/`J2`) | 3D Isometric (`Ø 49.8 mm`, `1.6 mm` 4-Layer) | Bottom — Ceiling-Facing (`B.Cu`, `J1` + `PR4540`) |
| :---: | :---: | :---: |
| <img src="deliverables/render_top.png" alt="PCB Top Room-Facing" width="280"/> | <img src="deliverables/render_iso.png" alt="PCB 3D Isometric" width="280"/> | <img src="deliverables/render_bottom.png" alt="PCB Bottom Ceiling-Facing" width="280"/> |

---

## Quick Links (1-Click Access)

| Resource | Link |
| :--- | :--- |
| **JLCPCB Order Pack (`Y13`)** | [`gerbers.zip`](deliverables/jlcpcb_upload/ceiling_presence_sensor_v4_1_gerbers.zip) · [`bom_smt.csv`](deliverables/jlcpcb_upload/ceiling_presence_sensor_v4_1_bom_smt.csv) · [`cpl_smt.csv`](deliverables/jlcpcb_upload/ceiling_presence_sensor_v4_1_cpl_smt.csv) |
| **Schematic PDF (Vector)** | [`ceiling_presence_sensor_v4_1_schematic.pdf`](deliverables/ceiling_presence_sensor_v4_1_schematic.pdf) |
| **Interactive HTML BOM** | [`deliverables/ibom.html`](deliverables/ibom.html) |
| **3D STEP Model** | [`deliverables/board.step`](deliverables/board.step) |
| **Interactive KiCad Viewer** | [Open in KiCanvas](https://kicanvas.org/?github=https://github.com/vyzirac-cz/ceiling-presence-sensor) *(public repos)* |
| **Verification Report (`v4.1`)** | [`docs/V4_1_VERIFICATION_REPORT.md`](docs/V4_1_VERIFICATION_REPORT.md) (`ngspice-42` + SOA + PDN + FEM + RF) |
| **EMC & RF Report (`v4-eco`)** | [`docs/V4_ECO_EMC_RF_REPORT.md`](docs/V4_ECO_EMC_RF_REPORT.md) (CISPR 32 / EN 55032 + `openEMS` 3D FDTD) |
| **Assembly & Mfg Guide** | [`DECISIONS_AND_MFG.md`](DECISIONS_AND_MFG.md) |
| **3D-Printed Enclosure** | [`vyzirac-cz/3D-printing/.../Ceiling_Presence_Sensor_v3_Enclosure`](https://github.com/vyzirac-cz/3D-printing/tree/main/Ceiling_Presence_Sensor_v3_Enclosure) (`0°` & `20° Tilt20`) |
| **Rust `no_std` Firmware** | [`firmware/src/main.rs`](firmware/src/main.rs) (`esp-hal` + `embassy` + Loxone UDP) |

---

## Hardware Specifications & System Architecture

| Parameter | Specification |
| :--- | :--- |
| **Board Outline & Stackup** | `Ø 49.8 mm` circular · `1.6 mm` · **4-layer `JLC04161H-7628`** · `LeadFree HASL` · solid `In1.Cu` GND plane |
| **Assembly Tier** | **100% single-sided Top-SMT** JLCPCB Economic PCBA (`29` unique lines / `67` SMT parts, `0` `[Standard Only]`) |
| **Power Inputs** | **`8–26 V DC`** via `J1` (4-pin `3.5 mm` pluggable bus header) **OR `5 V USB-C`** via `J3` (zero-backfeed Schottky OR-ing `D4`/`D5`) |
| **Input Protection** | `F1` (`300 mA / 60 V` PTC) → `D1` (`SS310`, `100 V / 3 A`) → `D2` (`SMAJ26A`, `V_RWM = 26 V`, `V_C = 42.1 V`) → `L2` (`10 µH`) Pi-filter |
| **DC-DC & Regulation** | `U1` (`LMR16006X`, `60 V / 700 kHz`) + `D6` (`SS310`) → `V5_SYS` · `U2` (`AP7361C-33E-13`, `1.0 A`, `~210 mV` dropout) → `V3V3` |
| **MCU & Wireless** | **`ESP32-C6-WROOM-1-N8`** (`C5366877`) · Wi-Fi 6 / BLE / Thread · native USB-Serial/JTAG flashing on `J3` |
| **Sensors** | `U4` `EKMC1601111` PIR (THT) · `U5` `HLK-LD2410C` 24 GHz radar (5-pin `2.54 mm`) · `U6` `VEML6030` lux (`0x10`, SMT) · optional `SCD40/SCD41` CO₂ (`0x62`) on `J2` |
| **Thermal Isolation** | Milled PCB thermal slots isolate `U4` (PIR) and `J2` (CO₂) by **`~10.3 °C`** from warm power half (`U1`/`U2`/`U3`) |
| **Switched Sensor Rails** | `Q3/Q4` → `V3V3_SENS` (`GPIO20`, `R21 10 kΩ` soft-start) · `Q1/Q2` → `V5_RADAR` (`GPIO21`, `R22 10 kΩ` soft-start + `R11 1 kΩ` bleed) |

> [!CAUTION]
> **Do NOT connect `48 V` PoE directly to `J1`!** The `v4.1` input stage is rated for **`8–26 V DC`** (`SMAJ26A` breaks down around `28.9–31.9 V`, filter capacitors are rated `50 V`). Use a `24 V DC` Loxone bus/DIN-rail PSU or `5 V USB-C` (`J3`). Supporting `48 V` requires a future `v4.2` redesign (`100 V` buck, `SMAJ58A`, `100 V` caps).

```mermaid
flowchart LR
    J1["J1: 8-26 V DC Bus<br/>(MC 1,5/4-ST-3,5)"] --> PROT["F1 PTC + D1 SS310<br/>+ D2 SMAJ26A + L2 Pi"]
    PROT --> U1["U1: LMR16006X Buck<br/>(700 kHz, D6 SS310)"]
    U1 --> D5["D5: B5819W<br/>(OR-ing)"]
    J3["J3: 5 V USB-C<br/>(U11 SRV05-4 ESD)"] --> D4["D4: B5819W<br/>(OR-ing)"]
    D5 --> V5["V5_SYS<br/>(C25 22 uF)"]
    D4 --> V5
    V5 --> U2["U2: AP7361C-33E-13<br/>(C8/C9/C10 local)"]
    U2 --> V33["V3V3<br/>(Always-on)"]
    V33 --> U3["U3: ESP32-C6-WROOM-1<br/>(Wi-Fi 6 / USB-JTAG)"]
    J3 -. "USB_DP/DM" .-> U3
    V5 --> SW5["Q1/Q2 High-Side<br/>(GPIO21 + R22 10k)"]
    SW5 --> U5["U5: HLK-LD2410C<br/>(24 GHz UART + OT)"]
    V33 --> SW3["Q3/Q4 High-Side<br/>(GPIO20 + R21 10k)"]
    SW3 --> U4["U4: EKMC1601111 PIR<br/>(R23 100k pull-down)"]
    SW3 --> U6["U6: VEML6030 Lux<br/>(I2C 0x10)"]
    SW3 --> J2["J2: Optional SCD40/41<br/>(I2C 0x62 Header)"]
    U3 <--> U5
    U3 <--> U4
    U3 <--> U6
    U3 <--> J2
```

---

## What's New in `v4.1` (Verified `Y13` Release Highlights)

- **`U2` LDO Upgrade, Warm-Zone Isolation & Local Decoupling:** Replaced `AMS1117-3.3` with **`AP7361C-33E-13`** (`C500795`, `SOT-223`, `1.0 A`, `~210 mV` dropout, MLCC-stable), swapped `U2 ↔ SW1` (`TS-1187A`, `0 mW`) to `(37.95, 11.75)` with `3× GND` thermal vias (`30.33 mm` from `U4`). Relocated **`C8` (`1 µF` → `2.32 mm`), `C9` (`10 µF` → `2.57 mm`), and `C10` (`100 nF` → `4.63 mm`)** right next to `U2`, cutting the `400 mA / 100 ns` inductive notch from **`−125.8 mV → −43.5 mV` (`−65.4%`)**.
- **Shared-Reel `SS310` Upgrade (`D1`, `D6`):** Upgraded both reverse-polarity (`D1`) and buck catch (`D6`) diodes to **`SS310`** (`C7420364`, `100 V / 3 A`) — single reel, 80% SOA margin even under `50 µH` hot-plug ringing (`37.88 V`) and `48 V / 2 ms` surge (`33.58 V`).
- **`D2` Body Clearance Fix (`SMBJ28A` → `SMAJ26A`, `C19077543`):** Replaced wide `D_SMB` (`3.62–3.94 mm`, `0.04 mm` nom / `-0.22 mm` max-tol clash with `F1`/`C7`/`L2` missed by undersized courtyard) with JLCPCB **Preferred** (`$0` feeder fee, `178k+` stock) **`SMAJ26A`** (`D_SMA`, `2.60–2.92 mm`, `V_RWM = 26 V`, `V_C = 42.1 V`). Opens **`+0.54–0.65 mm`** clearance with **`0` 3D body collisions across all 67 SMT parts** and **`17/17` EasyEDA `SE(2)` PASS**.
- **PIR & `BOOT` Hardening:** Added **`R23 = 100 kΩ`** (`C25803` Basic) pull-down on `PIR_OUT` (`GPIO2`, matching firmware `Pull::Down`), moved `C14` (`100 nF`) directly to `U4.1`, and wired `SW1` (`TS-1187A`) across **pin 1 (`BOOT/GPIO9`) → pin 4 (`GND`)** (non-shorted rows).
- **Drop-In `J1` Cable Plug Improvement (No PCB Change):** Replaced expensive MOQ-50 `TFMC 1,5/4-ST-3,5` (`1772634`) with **`Phoenix Contact MC 1,5/4-ST-3,5` (`1840382`)** (1 pc MOQ, lower height, `2× 0.5 mm²` solid wires under one screw, saves `~150 Kč/pc`).

---

## Order Directly from JLCPCB (`Y13` Verified — 1-Click Economic PCBA)

Upload these three files from [`deliverables/jlcpcb_upload/`](deliverables/jlcpcb_upload/):
1. **Gerbers:** [`ceiling_presence_sensor_v4_1_gerbers.zip`](deliverables/jlcpcb_upload/ceiling_presence_sensor_v4_1_gerbers.zip)
2. **BOM (SMT only):** [`ceiling_presence_sensor_v4_1_bom_smt.csv`](deliverables/jlcpcb_upload/ceiling_presence_sensor_v4_1_bom_smt.csv) (`29` unique lines / `67` Top-SMT parts; `J1`, `U4`, `U5`, `J2` excluded for manual THT)
3. **CPL (SMT only):** [`ceiling_presence_sensor_v4_1_cpl_smt.csv`](deliverables/jlcpcb_upload/ceiling_presence_sensor_v4_1_cpl_smt.csv)

**Exact JLCPCB Settings (`Y13` / `SMT026122965892`):**
- **PCB:** `4 Layers` · `1.6 mm` · Stackup **`JLC04161H-7628`** · Surface Finish **`LeadFree HASL`** · Outline `Ø 49.8 mm`
- **PCBA:** **`Economic`** · **`Top Side` only** · **`Confirm Parts Placement = Yes`** · `29/29` Economic-eligible (`0` `[Standard Only]`)
- **Verified Cart Total (`Y13`, 5 pcs PCB / 2 pcs PCBA):** **`$7.10` PCB + `$58.61` PCBA = `$65.71` merchandise** (`$77.55` shipped w/ `+$21.84` shipping & `−$10.00` coupon — strictly under EU IOSS `€150` = **`$0` customs duty**)

| EasyEDA `SE(2)` 2D X-Ray (`17/17` PASS) | Live JLCPCB `Y13` 2D Check (`D2` `SMAJ26A`) | Live JLCPCB `Y13` Cart & Pricing |
| :---: | :---: | :---: |
| <img src="docs/images/v4_1_cpl_xray.png" alt="EasyEDA SE(2) X-Ray Overlay" width="280"/> | <img src="docs/images/jlcpcb_v4_1_y13_d2_2d_verified.png" alt="JLCPCB Y13 Live 2D Placement" width="280"/> | <img src="docs/images/jlcpcb_v4_1_y13_cart.png" alt="JLCPCB Y13 Cart Summary" width="280"/> |

<details>
<summary><b>Critical Orientation Reference (JLCPCB CAM / 2D Verification — <code>Y13</code>)</b></summary>

Verified both in live JLCPCB 2D/3D WebGL viewer and on the official JLCPCB CAM SMT snapshot (`SMT026122965892_Y13`):

| Ref | Part (LCSC) | CPL `(Mid X, Mid Y)` | Rotation | Expected Polarity / Alignment |
| :--- | :--- | :---: | :---: | :--- |
| **`U3`** | `ESP32-C6-WROOM-1-N8` (`C5366877`) | `(31.000, -26.000)` | **`270.0°`** | `−3.000 mm` EasyEDA origin shift; antenna cleanly inside `Ø 49.8 mm` cutout |
| **`U2`** | `AP7361C-33E-13` (`C500795`) | `(37.950, -11.750)` | **`90.0°`** | `Pin 1=VIN` top-right, `Pin 2/Tab=GND`, `Pin 3=VOUT` top-left |
| **`D1`** | `SS310` (`C7420364`) | `(30.600, -46.400)` | **`180.0°`** | Cathode (`-` / band) **LEFT** on `V24_PROT` |
| **`D2`** | `SMAJ26A` (`C19077543`) | `(40.000, -39.550)` | **`90.0°`** | Cathode (`-` / `\|`) **BOTTOM** on `V24_PROT`, Anode (`+`) **TOP** on `GND` |
| **`D3`** | Red LED `0603` (`C2286`) | `(17.800, -3.300)` | **`0.0°`** | Cathode (`-`) **LEFT** on `GND` |
| **`D4`** | `B5819W` (`C8598`) | `(20.600, -9.200)` | **`0.0°`** | Cathode (`-`) **LEFT** on `V5_SYS` |
| **`D5`** | `B5819W` (`C8598`) | `(20.100, -40.800)` | **`90.0°`** | Cathode (`-`) **BOTTOM** on `V5_SYS` |
| **`D6`** | `SS310` (`C7420364`) | `(22.800, -37.000)` | **`0.0°`** | Cathode (`-`) **RIGHT** on `BUCK_SW` |
| **`SW1`** | `TS-1187A` (`C318884`) | `(11.000, -12.200)` | **`0.0°`** | Pin `1` (`BOOT`) ↔ Pin `4` (`GND`) across non-shorted rows |
| **`J3`** | USB-C 16P (`C165948`) | `(24.900, -4.975)` | **`180.0°`** | Opening facing board outer edge (verified `0.05 mm` via `SE(2)`) |

</details>

---

## Multi-Physics Verification Scorecard

| Gate / Solver | Measured Result | Limit / Target | Status |
| :--- | :--- | :--- | :---: |
| **KiCad 10 ERC & DRC** | `0` ERC errors · `0` DRC errors · `0` unconnected · `0` silk/courtyard overlaps | `0` errors | **PASS** |
| **EasyEDA `SE(2)` + 3D Body Audit** | `17/17 SE2_VERIFIED` · **`0` 3D body collisions across all `67` SMT parts** (`D2↔F1/C7 = 0.55 mm`, `D2↔L2 = 0.65 mm`) | `0` clashes | **PASS** |
| **`ngspice-42` Power, Fault & SOA** | `V3V3_min = 3.30 V` (`4.80 V / 0.2 Ω` USB-C @ `755 mA`) · backfeed `2.0 µA` · `−24 V` leak `10.0 µA` · **`31/31` SOA checks** | `80%` derating | **PASS** |
| **`FastHenry2 + scikit-rf` PDN & USB** | `V3V3`: `R_dc = 29.21 mΩ`, `L = 11.08 nH`, **`Z_max = 0.139 Ω`** · `V5_SYS`: `0.403 Ω @ 100 MHz` (`+7%` cosmetic) · `USB`: `Z_diff = 145.9 Ω`, `skew = 28.5 ps` | `Z ≤ 0.375 Ω` | **PASS** |
| **Layout-Coupled `ngspice-42` (`11.08 nH`)** | `10` corners + `20` MC: worst **`V3V3_droop = 83.14 mV`** (MC max `74.45 mV`) · **`V24_peak = 33.98 V`** | `≤ 150 mV`, `≤ 40 V` | **PASS** |
| **`openEMS` 3D FDTD (`2.4 GHz` + `24 GHz`)** | `0°` (`22.4 mm`): `Δf = -15 MHz, Dmax = 1.23 dBi, η = 29.8%` · `20°` (`15.28 mm`): `Δf = -20 MHz, Dmax = 1.20 dBi, η = 29.7%` · `24 GHz` radome: **`2.00 → 0.72 dB`** | Stable tuning | **PASS** |
| **`CalculiX` 3D Thermal FEM (`dE = 0.00%`)** | `35 °C` (`0.98 W`): `T_max = 65.9 °C` (`U4 PIR = 55.3 °C`, `J2 CO₂ = 55.5 °C`, **`~10.3 °C` slot isolation**) · `40 °C` (`1.38 W`): **`84.7 °C`** | `≤ 85.0 °C` | **PASS** |
| **3D Enclosure OCCT Fit (`0°` & `20°`)** | **`GRAND TOTAL CLASH = 0.000000 mm³`** (`0°`: `10/10`, `20° Tilt20`: `16/16` checks) | `0.000 mm³` | **PASS** |

| `ngspice-42` USB-C Load & Hot-Plug | `FastHenry2 + scikit-rf` PDN & USB RF |
| :---: | :---: |
| <img src="docs/images/v4_1_usbc_load_hotplug.png" alt="ngspice-42 USB-C Load and Hot-Plug" width="420"/> | <img src="docs/images/v4_1_pdn_fasthenry.png" alt="FastHenry2 PDN and USB RF" width="420"/> |
| **`CalculiX` 3D Thermal FEM (`35 °C` Nominal)** | **`openEMS` 3D FDTD (`24 GHz` Radome & `2.4 GHz`)** |
| <img src="docs/images/v4_1_thermal_fem.png" alt="CalculiX 3D Thermal FEM 35C" width="420"/> | <img src="docs/images/v4_eco_openems_rf_report.png" alt="openEMS 3D FDTD RF Report" width="420"/> |

> *Full data, corner plots, fault-mutation tables, and Conducted EMI (`74.3 → 25.2 dBµV`, `−30.8 dB` vs EN 55032 Class B QP):* [`docs/V4_1_VERIFICATION_REPORT.md`](docs/V4_1_VERIFICATION_REPORT.md) · [`docs/V4_ECO_EMC_RF_REPORT.md`](docs/V4_ECO_EMC_RF_REPORT.md)

---

## 3D-Printed Ceiling Enclosure (`0°` Flush & `20° Tilt20`)

Hosted in [`vyzirac-cz/3D-printing/Ceiling_Presence_Sensor_v3_Enclosure`](https://github.com/vyzirac-cz/3D-printing/tree/main/Ceiling_Presence_Sensor_v3_Enclosure) with ready-to-print Prusa CORE One `.3mf` projects (`0.6 mm` ObXidian nozzle, `Prusament PETG`):

<p align="center">
  <img src="docs/images/v4_1_enclosure_variants.png" alt="3D-Printed Enclosure 0-deg Flush and 20-deg Tilt20 Variants" width="760"/>
</p>

- **`0.60 mm` recessed PETG radome** above `HLK-LD2410C` cuts 2-way `24.125 GHz` attenuation from **`2.00 → 0.72 dB`**.
- **`14.0 × 14.0 mm` cold-zone `SCD40/SCD41` cradle** with 3 vent slots isolates the CO₂ sensor from PCB self-heating (`Z > 5.0 mm` also clears direct `J2` mounting).
- **`PR4540` spring-clip ceiling retention** + self-tapping **`M2.5 × 5–8 mm`** PCB bosses (`Ø 2.20 mm` bore, `8.7 mm` deep — no heat-set inserts required).
- **Verified print times (`Prusa CORE One 0.6`):**
  - `Ceiling_Presence_Sensor_v3_PETG_COREONE_06.3mf` (`0°` flush): **`1h 26m 15s` · `38.65 g`**
  - `Ceiling_Presence_Sensor_v3_Tilt20_PETG_COREONE_06.3mf` (`20°` eyeball): **`1h 30m 34s` · `40.18 g`**

---

## External / Manual BOM, Assembly & Debug Access

| Ref | Part | Notes / Alternatives | Est. Price / pc | Source |
| :--- | :--- | :--- | :---: | :--- |
| `U4` | **`Panasonic EKMC1601111`** PIR | Hand-solder on `Top` (`square pad 1 = PIR_VDD`) | `~181–286 Kč` | Mouser (`769-EKMC1601111`) / TME |
| `U5` | **`HLK-LD2410C`** 24 GHz radar | **Must be `C` variant (`2.54 mm` pitch), NOT `B`!** Plug into 5-pin female header | `~140–155 Kč` | Allegro.cz / Pájeníčko.cz |
| `J1` (PCB) | `Phoenix MCV 1,5/4-G-3,5` (`1843622`) | Hand-solder on `Bottom` · Alt. Mouser **`TE 284514-4`** (`571-284514-4`) | `~35–45 Kč` | TME / Mouser / Conrad |
| `J1` (plug) | **`Phoenix MC 1,5/4-ST-3,5`** (`1840382`) | `2× 0.5 mm²` solid wires/screw · Alt. Mouser **`TE 284506-4`** (`571-2845064`) / `Degson 15EDGK-3.5-04P` | `~70–98 Kč` | TME / Mouser / Conrad |
| `J2` | 4-pin `2.54 mm` header | Optional `I²C` header (`1=GND, 2=3V3, 3=SCL, 4=SDA`) | `~5 Kč` | Mouser (`710-61300411121`) / local |
| `U5` sock. | 5-pin `2.54 mm` female header | Vertical socket (`≥ 8 mm` height) for `LD2410C` | `~8 Kč` | Mouser (`710-61300511821`) / local |
| Spring | Bohemia-Design **`PR4540`** | `1×` ceiling retention spring clip | `~25 Kč` | Bohemia-Design (`p-10298`) |
| Screws | **`M2.5 × 5–8 mm`** self-tapping | Threads directly into `Ø 2.20 mm` PETG bosses | `~2 Kč` | Hardware store / AliExpress |
| *Optional* | `SCD40` CO₂ breakout (`I²C`) | Purple/blue module matching `GND/VDD/SCL/SDA` 1:1 to `J2` | `~400–639 Kč` | AliExpress / CZ shop |

**Total external:** **`~600–650 Kč / sensor`** (without CO₂) · **`~1 000–1 250 Kč / sensor`** (with `SCD40`).

### Hand-Soldering & Debug Access
1. Solder **`J1`** (`Bottom` / `B.Cu`) matching `B.SilkS`: `+24V  GND  T+  T-`.
2. Solder **`U4`** (`Top` / `F.Cu`) — square pad `1` = `3V` (`PIR_VDD`).
3. Solder 5-pin female header at **`U5`** (`Top`) and plug in `HLK-LD2410C` matching `5V  G  OT  RX  TX`.
4. Optional CO₂: wire **`J2`** (`G  3V  CL  DA`, pin 1 square = `GND`) with 4 short flexible wires to the cold-zone PETG cradle.

**Debug / Logic Analyzer Tap Points:**
- **`I²C` (`SDA`/`SCL`):** `J2` (`G  3V  CL  DA`, `2.54 mm`) — hook up analyzer directly (`VEML6030 0x10`, `SCD40 0x62`).
- **`UART` (`256 000 baud`) & Radar Binary:** `U5` (`5V  G  OT  RX  TX`, `2.54 mm`).
- **Console / JTAG Flashing:** `J3` USB-C (native `ESP32-C6` USB-Serial/JTAG; hold `SW1` `BOOT` if needed).

<details>
<summary><b>Complete SMT Bill of Materials (<code>29</code> unique lines / <code>67</code> parts — JLCPCB Economic PCBA)</b></summary>

| Comment | Designator | Footprint | LCSC Part # |
| :--- | :--- | :--- | :--- |
| `USB-C 16P` | `J3` | `Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12` | `C165948` |
| `VEML6030` | `U6` | `ceiling_sensor:Vishay_VEML6030_2x2mm` | `C132182` |
| `ESP32-C6-WROOM-1-N8` | `U3` | `ceiling_sensor:ESP32-C6-WROOM-1` | `C5366877` |
| `100nF 50V` | `C17,C14,C18,C22,C30,C29,C24,C16,C12,C10,C5,C3` | `Capacitor_SMD:C_0603_1608Metric` | `C14663` |
| `4.7k 1%` | `R5,R6,R12` | `Resistor_SMD:R_0603_1608Metric` | `C23162` |
| `100R 1%` | `R18` | `Resistor_SMD:R_0603_1608Metric` | `C22775` |
| `22uF 16V` | `C28,C25,C6,C7` | `Capacitor_SMD:C_0805_2012Metric` | `C45783` |
| `RED` | `D3` | `LED_SMD:LED_0603_1608Metric` | `C2286` |
| `1k 1%` | `R7,R11` | `Resistor_SMD:R_0603_1608Metric` | `C21190` |
| `10uF 16V` | `C26,C21,C15,C11,C9` | `Capacitor_SMD:C_0805_2012Metric` | `C15850` |
| `AO3401A` | `Q3,Q1` | `Package_TO_SOT_SMD:SOT-23` | `C15127` |
| `2N7002` | `Q4,Q2` | `Package_TO_SOT_SMD:SOT-23` | `C8545` |
| `100k 1%` | `R20,R8,R9,R10,R1,R23` | `Resistor_SMD:R_0603_1608Metric` | `C25803` |
| `10k 1%` | `R19,R4,R16,R21,R22` | `Resistor_SMD:R_0603_1608Metric` | `C25804` |
| `1uF 16V` | `C20,C13,C8` | `Capacitor_SMD:C_0603_1608Metric` | `C15849` |
| `B5819W` | `D4,D5` | `Diode_SMD:D_SOD-123` | `C8598` |
| `SRV05-4` | `U11` | `Package_TO_SOT_SMD:SOT-23-6` | `C7420376` |
| `5.1k 1%` | `R14,R15` | `Resistor_SMD:R_0603_1608Metric` | `C23186` |
| `TS-1187A` | `SW1` | `Button_Switch_SMD:SW_Push_SPST_TS-1187A_5.1x5.1mm` | `C318884` |
| `AP7361C-33E-13` | `U2` | `Package_TO_SOT_SMD:SOT-223-3_TabPin2` | `C500795` |
| `120k 1%` | `R2` | `Resistor_SMD:R_0603_1608Metric` | `C25808` |
| `20k 1%` | `R3` | `Resistor_SMD:R_0603_1608Metric` | `C4184` |
| `LMR16006X` | `U1` | `ceiling_sensor:TSOT-23-6` | `C87080` |
| `22uH` | `L1` | `Inductor_SMD:L_Sunlord_SWPA4030S` | `C83472` |
| `SS310` | `D6,D1` | `Diode_SMD:D_SMA` | `C7420364` |
| `SMAJ26A` | `D2` | `Diode_SMD:D_SMA` | `C19077543` |
| `300mA_60V` | `F1` | `ceiling_sensor:Fuse_1812_4532Metric` | `C70109` |
| `4.7uF 50V` | `C1,C2` | `Capacitor_SMD:C_1206_3216Metric` | `C29823` |
| `10uH` | `L2` | `Inductor_SMD:L_Sunlord_SWPA252012S` | `C37428` |

</details>

---

## Firmware (`Rust no_std` — ESP32-C6 + Loxone UDP)

Located in [`firmware/`](firmware/) (`esp-hal` + `embassy` async runtime):

| Module | Role |
| :--- | :--- |
| [`main.rs`](firmware/src/main.rs) | Entry point, Wi-Fi STA, task supervision, sensor-rail power-cycle watchdog |
| [`fusion.rs`](firmware/src/fusion.rs) | PIR + 24 GHz mmWave occupancy fusion state machine |
| [`ld2410.rs`](firmware/src/ld2410.rs) | `HLK-LD2410C` binary frame parser (`256 000 baud` UART) |
| [`veml7700.rs`](firmware/src/veml7700.rs) | `VEML6030`/`VEML7700` ambient light (`0x10`, `I²C`) |
| [`air_quality.rs`](firmware/src/air_quality.rs) | `SCD40/SCD41` CO₂ (`0x62`) driver *(optional module on `J2`)* |
| [`loxone_udp.rs`](firmware/src/loxone_udp.rs) | UDP telemetry push to Loxone Miniserver (port `7000`) |
| [`ota.rs`](firmware/src/ota.rs) | Signed OTA update handler |
| [`hil_selftest.rs`](firmware/src/hil_selftest.rs) | Hardware-in-the-loop self-test helper |
| [`pins_generated.rs`](firmware/src/pins_generated.rs) | Hardware GPIO pin constants for `ESP32-C6-WROOM-1-N8` |

> [!NOTE]
> **`v4.1` vs `firmware/`:** To stay 100% single-sided **Economic PCBA**, `v4.1` drops the external `TPS3823-33DBVR` (`U10`) watchdog and onboard `SGP41` (`U8`) VOC sensor. Use the internal `ESP32-C6` RTC/Task WDT; connect `SCD40/SCD41` optionally via `J2`.

---

## Hardware Versions & Git Tags

Full history of every major hardware revision is preserved with annotated Git tags:

| Tag | Commit | Description |
| :--- | :---: | :--- |
| **`v4.1-jlcpcb-y13`** *(current `main`)* | `HEAD` | Single-sided Top-SMT **Economic PCBA** (`SMAJ26A` `C19077543`, ordered on JLCPCB as **`Y13`**) |
| **`v3.2-standard-pcba`** | `b6bb778` | `v3.2` redesign — **Standard PCBA** with onboard `SCD40/41` + `SGP41` + `TPS3823` |
| **`v2.4.2-double-sided`** | `04751b8` | Legacy **double-sided** `Ø 50.0 mm` PCB (72 turnkey JLCPCB parts, both sides populated) |

To branch off and continue the double-sided design at any time:
```bash
git checkout -b feat/double-sided v2.4.2-double-sided
```

---

## Verify & Export with KiCad CLI (`Makefile`)

```bash
make verify   # Run KiCad 10 ERC & DRC (reports written to build/)
make erc      # Schematic ERC only (exit non-zero on errors)
make drc      # PCB DRC only (exit non-zero on errors)
make pdf      # Re-export schematic PDF
make step     # Re-export 3D STEP model
```

---

## Pinout (`ESP32-C6-WROOM-1-N8`, `C5366877` — Verified vs. Espressif Datasheet v1.4 Table 3-1)

| U3 Pin | ESP32-C6 Signal | Net | Connected To / Notes |
| :---: | :--- | :--- | :--- |
| `1, 28, 29` | `GND` | `GND` | Solid `In1.Cu` GND plane (incl. exposed thermal pad `29`) |
| `2` | `3V3` | `V3V3` | `U2` (`AP7361C-33E-13`) output + `C9–C12` decoupling |
| `3` | `EN` | `RESET` | `R4` (`10 kΩ`) + `C13` (`1 µF`) RC reset |
| `6` | `GPIO6` | `UART1_TX` | `R12` (`4.7 kΩ` anti-back-power) → `U5.2` (`LD2410C` RXD, `256000` baud) |
| `7` | `GPIO7` | `UART1_RX` | `U5.1` (`LD2410C` TXD, `256000` baud) |
| `8` | `GPIO0` | `I2C_SDA` | `U6` (`VEML6030` `0x10`), `J2.4` (optional `SCD40/41` `0x62`), `R5` (`4.7 kΩ`) |
| `9` | `GPIO1` | `I2C_SCL` | `U6` (`VEML6030`), `J2.3` (optional `SCD40/41`), `R6` (`4.7 kΩ`) |
| `10` | `GPIO8` | `GPIO8_STRAP` | `R16` (`10 kΩ` pull-up) for deterministic Download Boot |
| `13` | `GPIO12` | `USB_DM` | `J3` USB-C `D-` via `U11` (`SRV05-4` ESD) |
| `14` | `GPIO13` | `USB_DP` | `J3` USB-C `D+` via `U11` (`SRV05-4` ESD) |
| `15` | `GPIO9` | `BOOT` | `SW1` (`TS-1187A`, pin `1` → pin `4` `GND`) |
| `16` | `GPIO18` | `LED_CTRL` | `R7` (`1 kΩ`) → `D3` (Red diagnostic LED) |
| `18` | `GPIO20` | `SENS_3V3_EN` | `Q4/Q3` (`2N7002` + `AO3401A` + `R21 10 kΩ` soft-start → `V3V3_SENS`) |
| `19` | `GPIO21` | `RADAR_5V_EN` | `Q2/Q1` (`2N7002` + `AO3401A` + `R22 10 kΩ` soft-start → `V5_RADAR`, `R11 1 kΩ` bleed) |
| `26` | `GPIO3` | `RADAR_OUT` | `U5.3` (`LD2410C` OT binary presence backup) |
| `27` | `GPIO2` | `PIR_OUT` | `U4.2` (`EKMC1601111` PIR) + **`R23 100 kΩ` pull-down** (FW `Pull::Down`) |
