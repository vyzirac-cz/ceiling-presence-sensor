# Manufacturing, Assembly & Cost Comparison vs. v2.4

## Key Design Decisions (v3.0)
1. **100% Single-Sided JLCPCB Economic PCBA (`69/69` SMD on `Top` / `F.Cu`)**:
   - Moving every SMD part to the room-facing `Top` side drops JLCPCB assembly from **2-sided Standard PCBA** (`~$25.50+` setup + 2× stencils) to **1-sided Economic PCBA** (`~$8.00` setup + 1× stencil), keeping the exact same `Ø 50.0 mm` **4-layer `$2.00` PCB** (`JLC04161H-7628`) with solid `In1.Cu` GND plane.
   - `J1` (`Degson 15EDGVC-3.5-04P`) is THT on `Bottom` (ceiling side). `U4` (PIR) and `U5` (`HLK-LD2410C` raised 5-pin 2.54 mm vertical header) are manual THT on `Top`.
2. **Full Sensor & Watchdog Reliability Preserved**:
   - Retained `Panasonic EKMC1601111` (PIR) + milled thermal isolation slot + RC filter, `HLK-LD2410C` (24 GHz radar), `VEML6030` (lux), **`SCD40-D-R2`** (CO₂), **`SGP41-D-R4`** (VOC/NOx), and **`TPS3823-33DBVR`** external HW watchdog (`U10`).
   - Replaced SMD pinheader `J2` (`C41417359`, `$3` Extended fee) with a **`$0` bare-ENIG solder jumper `SJ_WDT`** between `R13` (`1 kΩ`) and `EN` — still isolates `/RESET` for JTAG debugging when open.
   - Fixed a subtle reference v2.4 netlist bug: `GPIO8` (`pin 22` strapping pin) now has its own dedicated `10 kΩ` pull-up (`R16`) instead of being tied to `GPIO20` (`SENS_3V3_EN` with `100 kΩ` pull-down `R8`).
3. **Cost-Optimized Power Stage (60 V Surge Margin Intact)**:
   - `U1`: `TI LMR16006XDDCR` (`C87080`, 60 V / 0.6 A / 700 kHz, `~$0.54` vs `LMR36510ADDA` `~$3.00`) + external freewheeling catch diode `D6` (**`SS310` `C85658`**, reused from `D1` → **`$0` extra Extended fee!**) + `L1` (`SWPA4030S220MT`, `C83472`, 4×4×3 mm, 1.0 A Irms / 1.3 A Isat).
   - `R2/R3`: **JLCPCB Basic** `120 kΩ` (`C25808`) / `20 kΩ` (`C4184`) → `0.765 × (1 + 120/20) = 5.355 V` before `D5` (**`B5819W` `C8598`**, Basic `SOD-123` `40 V / 1 A` replacing oversized `SMA` `SS34` to free `~32 mm²` in the central routing corridor) → `~4.9–5.0 V` post-OR-ing.
   - `U2, U9`: `AP2112K-3.3TRG1` (`C51118`, 600 mA with `EN`, `~$0.08` vs `TLV75533PDBV` `~$0.80`) + `R19` (`10 kΩ` Basic) passive discharge on `V3V3_SENS`.
   - `J1`: `Degson 15EDGVC-3.5-04P` (`C7466035`, `~$0.50–0.80`) replacing Phoenix Contact `1843622` + `TFMC` (`~$7–10/pc`).

## Estimated Cost Comparison (Batch of 5 Units, Excluding Optional CO₂/VOC Silicon)

| Cost Item | Original v2.4 (2-sided Standard) | **Optimized v3.0 (1-sided Economic)** | Savings (5 pcs) |
| :--- | :---: | :---: | :---: |
| 4-layer `Ø 50 mm` bare PCB (5 pcs) | `~$2.00` | `~$2.00` | `$0` |
| JLCPCB PCBA setup + stencil(s) | `~$25.50–33.00` | **`~$8.00`** | **`~$17.50–25.00`** |
| `J1` 3.5 mm 4-pin header (+ mating plug) | `~$35–50` | **`~$2.50–4.00`** | **`~$32–46`** |
| `U1` 60 V buck (`LMR36510` → `LMR16006X` + reused `SS310`) | `~$15.00` | **`~$2.70`** | **`~$12.30`** |
| `U2, U9` LDOs (`TLV75533` → `AP2112K-3.3` + `10k`) | `~$4.00 + $3 fee` | **`~$0.80`** | **`~$6.20`** |
| `R3` (`23.2k` Ext → `20k` Basic) + `J2` (`$3` Ext → `SJ_WDT` `$0`) | `~$6.00 fees` | **`$0`** | **`~$6.00`** |
| **Subtotal Savings (before SCD40/SGP41)** | | | **`~$74–95` (`~$15–19/pc`)** |

*Note: Exact JLCPCB quotes fluctuate with LCSC live pricing, coupons, and EU shipping. `SCD40-D-R2` (`C3659421`) and `SGP41-D-R4` (`C3659325`) are populated on the same single-sided `Top` stencil pass.*

## Manual Post-PCBA Steps (Per Unit)
1. Solder `J1` (`Degson 15EDGVC-3.5-04P`) on **Bottom (`B.Cu`, ceiling-facing)**.
2. Solder `U4` (`Panasonic EKMC1601111` PIR) on **Top (`F.Cu`, room-facing)**.
3. Solder a **5-pin 2.54 mm vertical female/male header** at `U5` on **Top** and plug in `HLK-LD2410C` raised ~8 mm above the low-profile center SMD parts.
4. Bridge `SJ_WDT` with a solder blob for normal operation (leave open during JTAG debugging).

## Firmware Compatibility
`firmware/` is copied verbatim from v2.4 (`esp-hal` + `embassy`, Rust `no_std`). Every GPIO pin assignment (including `GPIO19` `WDT_WDI`, `GPIO20` `SENS_3V3_EN`, `GPIO21` `RADAR_5V_EN`, `GPIO0/1` I²C, `GPIO2` PIR, `GPIO6/7` UART1, `GPIO12/13` USB-C, `GPIO18` LED) is identical.
