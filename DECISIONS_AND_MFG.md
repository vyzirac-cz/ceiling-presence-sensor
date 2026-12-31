# Manufacturing, Assembly & External BOM (`v4.1` — JLCPCB Economic PCBA)

## Key Design Decisions (`v4.1`)
1. **100% Single-Sided JLCPCB Economic PCBA (All SMD on `Top` / `F.Cu`):**
   - Keeps the `Ø 49.8 mm` 4-layer PCB (`JLC04161H-7628`, solid `In1.Cu` GND plane, `LeadFree HASL`) strictly in **Economic PCBA** (`0` `[Standard Only]` parts, well under EU IOSS `€150` threshold = **`$0` customs duty**).
   - Hand-soldered THT parts excluded from SMT BOM (`--exclude J1,U4,U5,J2`): `J1` (`MCV 1,5/ 4-G-3,5` / `15EDGVC-3.5-04P`, `Bottom`), `U4` (`Panasonic EKMC1601111` PIR, `Top`), `U5` (`HLK-LD2410C` 5-pin `2.54 mm` vertical socket header, `Top`), `J2` (4-pin `2.54 mm` `I²C` header for optional `SCD40/SCD41`, `Top`).
2. **Power & Thermal Architecture (`v4.1` P0/P1 Fixes):**
   - **Input & EMI Pi-Filter:** `J1` → `F1` (`300 mA / 60 V` PTC, `C70109`) → `D1` (**`SS310`**, `100 V / 3 A`, `C7420364`) → `V24_PROT` (`D2 SMAJ26A` `C19077543` Preferred `$0` feeder fee, `D_SMA` `2.60–2.92 mm` wide for `>= +0.54 mm` clearance vs `F1`/`C7`/`L2` + `C1 4.7 µF 50 V` `C29823`) → `L2` (`SWPA252012S100MT` `10 µH`, `C37428`) → `V24_FILT` (`C2 4.7 µF 50 V` + `C3 100 nF`) → `U1` (`LMR16006X`, `60 V / 700 kHz`, `C87080`) + `D6` (**`SS310`**, shared reel `C7420364`) + `L1` (`22 µH`, `C83472`). Cuts conducted EMI `74.3 → 25.2 dBµV` (`−30.8 dB` vs EN 55032 Class B QP).
   - **3.3 V LDO Relocated to Warm Half:** `U2` (**`AP7361C-33E-13`**, `C500795`, `SOT-223`, `1.0 A`, `~210 mV` dropout @ `600 mA`, MLCC-stable, **Pin 1=`VIN`, Pin 2/Tab=`GND`, Pin 3=`VOUT`**) swapped with `SW1` (`TS-1187A`, `0 mW`) to `(37.95, 11.75, 270°)` — `+21 mm` right of thermal slots with `3× GND` thermal vias. Keeps `V3V3 = 3.30 V` even on `4.80 V` USB-C + `0.2 Ω` cable under `755 mA` pulsed load (old `AMS1117-3.3` collapsed to `2.90 V`!).
   - **Switched Rails & Soft-Start:** `Q3/Q4` (`AO3401A` + `2N7002`, `V3V3_SENS`) and `Q1/Q2` (`V5_RADAR`) include **`R21/R22 = 10 kΩ`** (`C25804` Basic) series gate resistors to limit inrush (`10.05 → 0.73 A`, `V3V3` dip `2.50 → 3.24 V`).
   - **PIR & Button Fixes:** `SW1` (`TS-1187A`, `C318884`) connects **pin 1 (`BOOT/GPIO9`)** and **pin 4 (`GND`)** across non-shorted rows (synced in schematic, PCB, and Gerbers). `C14` (`100 nF`) sits next to `U4.1` (`PIR_VDD`), and `R23` (`100 kΩ`, `C25803` Basic) pulls `PIR_OUT` (`GPIO2`) to `GND` (firmware also enables `Pull::Down`).
3. **Cable-Side Loxone Tree Connector Change (NO PCB Change Needed!):**
   - **Replaced:** `Phoenix Contact TFMC 1,5/ 4-ST-3,5` (`1772634`, MOQ `50` pcs at EU distributors / `~220–250 Kč/pc` on Mouser).
   - **Approved drop-in replacement:** [**`Phoenix Contact MC 1,5/ 4-ST-3,5`** (`1840382`)](https://www.phoenixcontact.com/en-pc/products/printed-circuit-board-connector-mc-15-4-st-35-1840382) — mates **1:1** to existing PCB header `J1` (`Phoenix MCV 1,5/ 4-G-3,5`, `1843622`, or `Degson 15EDGVC-3.5-04P`), **lower height**, sold from **1 pc** on TME/Conrad (`~70–98 Kč/pc`), and certified for **`2× 0.5 mm²` (`Ø 0.8 mm`) solid Loxone Tree wires clamped side-by-side under one screw** (continuous bus daisy-chaining with **no WAGO**!).
   - **Budget equivalent:** `Degson 15EDGK-3.5-04P` (`~54 Kč/pc`).

## Unpopulated / Manually Sourced Parts (Per 1 Sensor)

| Ref | Part | Est. Price / 1 pc | Source / Notes |
| :--- | :--- | :---: | :--- |
| `U4` | PIR `Panasonic EKMC1601111` | `~286 Kč` | TME.eu (manual THT on `Top`) |
| `U5` | 24 GHz radar `HLK-LD2410C` | `~140–155 Kč` | Allegro.cz / Pájeníčko.cz (5-pin `2.54 mm` header on `Top`) |
| `J1` (PCB) | `Phoenix MCV 1,5/ 4-G-3,5` (`1843622`) | `~35–45 Kč` | TME.eu / Conrad.cz (manual THT on `Bottom`) |
| `J1` (plug) | **`Phoenix MC 1,5/ 4-ST-3,5` (`1840382`)** | `~70–98 Kč` | TME.eu / Conrad.cz (1 pc MOQ; alt. `Degson 15EDGK-3.5-04P` `~54 Kč`) |
| `J2` | 4-pin `2.54 mm` pin header | `~5 Kč` | Optional plug-in header for `SCD40/SCD41` (`1=GND, 2=3V3, 3=SCL, 4=SDA`) |
| Enclosure | `1×` Bohemia-Design `PR4540` spring + PETG | `~50–70 Kč` | Bohemia-Design (`p-10298`) + Prusa CORE One print |
| *Optional* (`J2`) | CO₂ breakout `SCD40` (`I²C`, purple/blue) | `~639 Kč` (CZ) / `~400 Kč` (CN) | Install only in rooms requiring CO₂; fits PETG cold-zone cradle via 4 short wires |

**Total external parts (excl. JLCPCB PCBA):** **`~600–650 Kč/sensor`** without CO₂ (saves `~150 Kč/pc` vs `TFMC 1,5`), or **`~1 250 Kč/sensor`** with CZ-sourced `SCD40`. All main items (`EKMC1601111`, `MCV 1,5`, `MC 1,5`) can be bought in **one TME.eu order**.

## Manual Post-PCBA Assembly Steps
1. Solder `J1` (`MCV 1,5/ 4-G-3,5` / `15EDGVC-3.5-04P`) on **Bottom (`B.Cu`, ceiling side)** — match `B.SilkS`: `+24V  GND  T+  T-`.
2. Solder `U4` (`Panasonic EKMC1601111` PIR) on **Top (`F.Cu`, room side)** — square pad `1` = `3V` (`PIR_VDD`).
3. Solder a **5-pin `2.54 mm` vertical female header** (`≥ 8 mm` height) at `U5` on **Top** and plug in `HLK-LD2410C` matching `5V  G  OT  RX  TX`.
4. Optional CO₂: solder 4-pin `2.54 mm` header at `J2` matching **`G  3V  CL  DA`** (pin 1 square pad = `GND`), OR solder 4 short flexible wires to place the `SCD40` module inside the **3D-printed cold-zone PETG cradle** for zero PCB thermal coupling!
