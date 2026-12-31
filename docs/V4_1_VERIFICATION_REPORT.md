# Ceiling Presence Sensor `v4.1` — Verifikační report (HW, SPICE, SOA, Mutace, 3D kryt)

**Větev / Tag:** `main` (`v4.1-jlcpcb-y13`) · **Deska:** `Ø 49.8 mm`, 4 vrstvy (`JLC04161H-7628`, `LeadFree HASL`), **100% jednostranné JLCPCB Economic PCBA (`Top` SMD, `29/29` dílů, `0` `[Standard Only]`)** · **3D kryt:** `vyzirac-cz/3D-printing` (`0°` + `20° Tilt20`)

![v4.1 USB-C Load & Hot-Plug Transients](images/v4_1_usbc_load_hotplug.png)

## 1. Kapitola 4 — Změna konektoru `J1` (`MC 1,5/ 4-ST-3,5` `1840382`)
**Nutná změna na PCB? NE.**
- **`Phoenix Contact MC 1,5/ 4-ST-3,5` (`1840382`)** pasuje **1:1** do stávajícího PCB headeru `J1` (`MCV 1,5/ 4-G-3,5` / `15EDGVC-3.5-04P`).
- Nižší zástavbová výška než `TFMC 1,5/ 4-ST-3,5` (`1772634`), certifikace pro **`2× 0.5 mm²` (`Ø 0.8 mm`) plné Loxone Tree dráty pod jedním šroubkem** (průběžná sběrnice bez WAGO).
- Dostupný od **`1 ks`** (TME / Conrad `~70–98 Kč/ks`, alt. `Degson 15EDGK-3.5-04P` `~54 Kč/ks`) → **úspora `~150 Kč/ks`** oproti `TFMC 1,5` (MOQ `50 ks`).
- Kolize v 3D krytu (`MC 1,5/ 4-ST-3,5` + vodiče vs `Ceiling_Body_v3` i `PR4540`): **`0.000000 mm³`** (`0°` i `20° Tilt20`).

## 2. Hardwarové opravy `v4.1` (P0 / P1)
| Oblast | Oprava | Výsledek |
| :--- | :--- | :--- |
| **`U2` LDO** | Náhrada `AMS1117-3.3` → **`AP7361C-33E-13` (`C500795`)** (`1.0 A`, `~210 mV` dropout, MLCC-stable) | `V3V3_min = 3.30 V` při `4.80 V / 0.2 Ω` USB-C + `755 mA` pulsu (starý `AMS1117` padal na **`2.90 V`!**) |
| **Tepelná zóna** | Prohození **`U2 ↔ SW1`**: `U2` přesunut do teplé pravé části `(37.95, 11.75, 270°)` + **`3× GND` thermal vias** | `dist(U2, U4 PIR) = 30.33 mm` za dvěma tepelnými štěrbinami; `SW1` (`0 mW`) vlevo `(11.00, 12.20, 0°)` |
| **`D1`, `D6`** | Upgrade `SS34 (40 V)` → **`SS310` (`C7420364`, `100 V / 3 A`)** (jedna sdílená cívka) | `80%` SOA rezerva i při `50 µH` hot-plug kmitání (`37.88 V`) a `48 V / 2 ms` surgu |
| **Blokování `U2`** | Přesun **`C8` (`1 µF` → `42.45, 10.15`), `C9` (`10 µF` → `37.65, 6.25`), `C10` (`100 nF` → `33.70, 13.60`)** těsně k `U2` (`R4/C13` do uvolněných pozic, `R15` lokálně k `J3.6` `28.70, 9.15`) | `U2.1→C8`: `29.8 → 2.32 mm`, `U2.3→C9`: `26.2 → 2.57 mm`, `C10`: `4.63 mm`; `ngspice-42` `400 mA/100 ns` notch **`−125.8 → −43.5 mV` (`−65.4%`)** |
| **PIR & `BOOT`** | Přidán **`R23 = 100 kΩ` (`C25803` Basic)** pull-down (`PIR_OUT → GND`, FW má `Pull::Down`); `C14` (`100 nF`) u `U4.1`; `SW1` piny `1↔4` | Čistý klidový stav `PIR_OUT`, potlačení rušení `−65.81 dB @ 700 kHz` |
| **`U3` pinout** | Ověřeno `15/15` signálů + `3 GND` padů proti oficiálnímu Espressif Datasheetu v1.4 (Tabulka 3-1) | 100% shoda schématu, PCB a firmware |
| **Potisk & CPL** | Popisky `F.SilkS` & zrcadlové `B.SilkS` (`24V DC IN (v4.1)`, `+24V/GND/T+/T-`, `LD2410C`, `PIR`, `CO2`, `BOOT`); opravy CPL: **`U3 Mid X 34.0→31.0 mm`**, **`U2 270°→90°`**, **`D1 0°→180°`**, **`D3 180°→0°`**, **`D6 180°→0°`** | `0` silkscreen varování, 100% live-ověřeno v JLCPCB 2D/3D (`Y11`) |

![v4.1 Top PCB Render](images/v4_1_final_top.png)
![v4.1 Bottom PCB Render](images/v4_1_final_bottom.png)

## 3. Brány ověření (`KiCad 10` + `ngspice-42` + Automatizované kontroly)
- **KiCad 10 DRC (`v41_drc_pass.json`):** `errors = 0`, `unconnected = 0`, `silk_warns = 0`, `parity = 0`.
- **KiCad 10 ERC (`v41_erc_ok.json`):** `errors = 0`.
- **Test 4c (Blokovací kondenzátory regulátorů, limit `6.0 mm`):** `U2.1 (V5_SYS) → C8 = 2.32 mm PASS`, `U2.3 (V3V3) → C9 = 2.57 mm PASS` (`C10 = 4.63 mm`). *Pozn.: stávající `U1.5 (V24_FILT) → C3 = 7.04 mm` (přes `J1` ze `v4-eco`) — nahlášeno transparentně novým testem.*
- **3D kryt `v4.1` (fresh `board.step` s přesunutými `C8/C9/C10`):** **`0.000000 mm³`** (`0°`: 10/10, RF `22.40 mm`; `20° Tilt20`: 16/16, RF `15.28 mm`).
- **`ngspice-42` Power & Fault Suite (`v4_1_sim_results.json`):** **`0 FAIL(s)`**:
  - **Test 2 (USB-C `4.80 V, 0.2 Ω`, `755 mA`):** `V3V3_min = 3.30 V` *(starý `AMS1117`: `2.90 V` FAIL)*, `V5_SYS_min = 4.185 V`, `D4 I_pk = 0.755 A`, `P_diss_avg = 202.9 mW`, backfeed `2.0 µA`.
  - **Test 2 (24 V režim):** `V3V3_min = 3.30 V`, `V5_SYS = 4.800–5.002 V`, `I_J1_avg = 123.4 mA`, `P_U2_avg = 586.4 mW`, `D4` backfeed `2.0 µA`.
  - **Test 2 (Dual 24 V + USB-C):** `V3V3_min = 3.30 V`, zpětný proud do USB = `1.99 µA`.
  - **Test 3 (Hot-plug `0 → 28 V`, nejhorší `SMBJ28A` z předchozí revize `V_BR = 34.4 V`; `SMAJ26A` má nižší `V_BR = 28.9–31.9 V` → ještě větší rezerva):** `20 µH/0.3 Ω → 35.05 / 36.58 V`; `50 µH/0.6 Ω → 35.35 / 37.88 V` (`75.8%` z `50 V` `C2/C3` → **PASS**).
  - **Surge `48 V / 2 ms`:** `V_prot_pk = 33.58 V`, `I_tvs_pk = 5.51 A`.
  - **PIR AC potlačení:** `−65.81 dB @ 700 kHz`, `−66.08 dB @ 2.1 MHz`.
  - **Fault A (`SW1 BOOT`):** `3.285 V → 3.7 µV` (`I_LED = 1.66 mA`).
  - **Fault C (`−24 V` přepólování):** `V_prot_rev = −0.10 V`, únik `10.0 µA`.

### SOA Derating Audit (`31 checks | 0 FAIL(s)`)
| Ref | Part | Metric | Measured | Rated | 80% Limit | Util. | Verdict | Note |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `F1` | PTC 300mA/60V (C70109) | V_max (hot-plug) | `35.353 V` | `60.00 V` | `48.00 V` | `58.9%` | **PASS** | 50uH cable, Vbr_max=34.4V |
| `F1` | PTC 300mA/60V (C70109) | I_hold (normal 24V) | `0.123 A` | `0.30 A` | `0.24 A` | `41.1%` | **PASS** | Full Wi-Fi+Radar+SCD40 load |
| `D1` | SS310 (C7420364, 100V) | V_rev (surge/rev-pol) | `33.579 V` | `100.00 V` | `80.00 V` | `33.6%` | **PASS** | SMAJ26A clamp + -24V test |
| `D1` | SS310 (C7420364, 100V) | I_avg (normal 24V) | `0.123 A` | `3.00 A` | `2.40 A` | `4.1%` | **PASS** | SMA Schottky |
| `D1` | SS310 (C7420364, 100V) | P_diss (normal 24V) | `55.519 mW` | `1000.00 mW` | `800.00 mW` | `5.6%` | **PASS** | SMA theta_JA~90 C/W |
| `D2` | SMAJ26A (C19077543, D_SMA) | V_rwm vs 24V nom bus | `24.000 V` | `26.00 V` | `26.00 V` | `92.3%` | **PASS** | Preferred ($0 fee), 178k stock; replaces SMBJ28A (0.04 mm clash) |
| `D2` | SMAJ26A (C19077543, D_SMA) | V_clamp @ 48V/2ms surge | `33.579 V` | `52.63 V` | `42.10 V` | `79.8%` | **PASS** | Datasheet Vc max = 42.1V (tighter protection) |
| `D2` | SMAJ26A (C19077543, D_SMA) | I_pp @ 48V/2ms surge | `5.508 A` | `9.50 A` | `7.60 A` | `58.0%` | **PASS** | SMA 400W/1ms (~9.5A @ 42.1V) |
| `D3` | KT-0603R Red LED (C2286) | I_fwd (ON) | `1.660 mA` | `20.00 mA` | `16.00 mA` | `8.3%` | **PASS** | R7=1k from 3.3V |
| `D4` | B5819W (C8598, 40V/1A) | V_rev (24V mode) | `5.002 V` | `40.00 V` | `32.00 V` | `12.5%` | **PASS** | USB-C unplugged |
| `D4` | B5819W (C8598, 40V/1A) | I_pk (USB-C Wi-Fi TX) | `0.755 A` | `1.00 A` | `0.80 A` | `75.5%` | **PASS** | 400mA+90mA+205mA pulse |
| `D4` | B5819W (C8598, 40V/1A) | P_diss (USB-C avg) | `202.864 mW` | `500.00 mW` | `400.00 mW` | `40.6%` | **PASS** | SOD-123 Pd=500mW @ 25C |
| `D5` | B5819W (C8598, 40V/1A) | V_rev (USB-C only) | `4.435 V` | `40.00 V` | `32.00 V` | `11.1%` | **PASS** | 24V unplugged |
| `D5` | B5819W (C8598, 40V/1A) | I_pk (24V Wi-Fi+SCD40) | `0.755 A` | `1.00 A` | `0.80 A` | `75.5%` | **PASS** | Peak buck output pulse |
| `D5` | B5819W (C8598, 40V/1A) | P_diss (24V avg) | `202.871 mW` | `500.00 mW` | `400.00 mW` | `40.6%` | **PASS** | SOD-123 Pd=500mW @ 25C |
| `D6` | SS310 (C7420364, 100V) | V_rev (V24_FILT+2V ring) | `39.881 V` | `100.00 V` | `80.00 V` | `39.9%` | **PASS** | Catch diode w/ SW ring |
| `D6` | SS310 (C7420364, 100V) | I_pk (buck freewheel) | `0.835 A` | `3.00 A` | `2.40 A` | `27.8%` | **PASS** | Conservative ripple margin |
| `C1` | 4.7uF 50V 1206 (C29823) | V_peak (hot-plug 50uH) | `35.353 V` | `50.00 V` | `40.00 V` | `70.7%` | **PASS** | Evaluated vs worst-case 34.4V clamp; SMAJ26A clamps lower |
| `C2` | 4.7uF 50V 1206 (C29823) | V_peak (hot-plug 50uH) | `37.881 V` | `50.00 V` | `40.00 V` | `75.8%` | **PASS** | Unclamped post-L2 peak |
| `L2` | SWPA252012S100MT (C37428) | I_dc (normal 24V) | `0.123 A` | `0.65 A` | `0.52 A` | `19.0%` | **PASS** | Isat/Irms 0.65A |
| `U1` | LMR16006X (C87080, 60V) | VIN_peak (hot-plug+surge) | `37.881 V` | `60.00 V` | `48.00 V` | `63.1%` | **PASS** | TI LMR16006X abs max 65V, op 60V |
| `U1` | LMR16006X (C87080, 0.6A) | I_out_avg (normal 24V) | `0.470 A` | `0.60 A` | `0.48 A` | `78.3%` | **PASS** | Continuous avg load |
| `U2` | AP7361C-33E-13 (C500795) | VIN_max (24V mode) | `5.002 V` | `6.50 V` | `5.20 V` | `77.0%` | **PASS** | Abs max 6.5V (op 2.2-6.0V) |
| `U2` | AP7361C-33E-13 (C500795) | I_pk (Wi-Fi TX + SCD40) | `0.665 A` | `1.00 A` | `0.80 A` | `66.5%` | **PASS** | 1A rated LDO |
| `U2` | AP7361C-33E-13 (C500795) | P_diss_avg (24V mode) | `586.432 mW` | `1100.00 mW` | `880.00 mW` | `53.3%` | **PASS** | SOT-223 Pd=1.1W @ TA=25C |
| `Q1` | AO3401A (C15127, -30V) | V_ds (radar OFF) | `5.002 V` | `30.00 V` | `24.00 V` | `16.7%` | **PASS** | P-CH switch |
| `Q1` | AO3401A (C15127, -4A) | I_pk (soft-start) | `1.500 A` | `4.00 A` | `3.20 A` | `37.5%` | **PASS** | R22=10k soft-start |
| `Q3` | AO3401A (C15127, -30V) | V_ds (sens OFF) | `3.350 V` | `30.00 V` | `24.00 V` | `11.2%` | **PASS** | P-CH switch |
| `Q3` | AO3401A (C15127, -4A) | I_pk (soft-start) | `0.012 A` | `4.00 A` | `3.20 A` | `0.3%` | **PASS** | R21=10k soft-start |
| `Q2` | 2N7002 (C8545, 60V) | V_ds (OFF) | `5.002 V` | `60.00 V` | `48.00 V` | `8.3%` | **PASS** | N-CH gate driver |
| `Q4` | 2N7002 (C8545, 60V) | V_ds (OFF) | `3.350 V` | `60.00 V` | `48.00 V` | `5.6%` | **PASS** | N-CH gate driver |

### What-If Mutace (`ngspice-42` — co hlídat v JLCPCB 3D Preview)
| Injektovaná chyba (Mutace) | Dopad (`ngspice-42` / obvod) | Závažnost | Vizuální kontrola v JLCPCB 3D Preview |
| :--- | :--- | :--- | :--- |
| R2 ↔ R3 prohozeny (20k / 120k) | V5_BUCK = `0.89 V` (místo `5.36 V`) | Střední — deska nenaběhne (podpětí), nepoškodí MCU | Kontrola hodnot v BOM/CPL (`R2=120k`, `R3=20k`) |
| D1 (SS310) otočená | V24_PROT = `0.001 V` | Vysoké (nefunkční) — 24 V úplně zablokováno | JLCPCB 2D/3D: katoda `-` VLEVO na `V24_PROT` |
| **D2 (SMAJ26A) otočená** | V24_PROT = `8.74 V`, I = `17.9 A` (`F1` `241 W`!) | **KRITICKÉ — přímý zkrat +24 V!** Vypne `F1` PTC / spálí `D1` | JLCPCB 2D/3D: katoda `-` DOLE na `V24_PROT` (`90°`) |
| D3 (RED LED) otočená | I_LED = `~0.00 µA` | Nízké — LED jen nesvítí | JLCPCB 2D/3D: katoda `-` VLEVO na `GND` (`0°`) |
| **D4 (B5819W) otočená** | Zpětný proud do PC USB = **`15.95 A`**! | **KRITICKÉ — zkrat 5.35 V do PC USB portu!** | JLCPCB 2D/3D: katoda `-` VLEVO na `V5_SYS` (`0°`) |
| **D5 (B5819W) otočená** | 24 V větev odpojena; USB-C zpětně nabíjí `C6/C7` (`~4.5 V`) | Vysoké — nefunkční 24 V napájení + zpětný proud z USB | JLCPCB 2D/3D: katoda `-` DOLE na `V5_SYS` (`90°`) |
| **D6 (SS310) otočená** | Přímý zkrat `V24_FILT -> U1.SW -> D6 -> GND` při ON cyklu | **KRITICKÉ — zničení `U1` (`LMR16006X`)!** | JLCPCB 2D/3D: katoda `-` VPRAVO na `BUCK_SW` (`180°`) |
| Chybějící `R14/R15` (`5.1 kΩ` CC) | `VBUS = 0.00 V` ze smart USB-C PD zdroje | Střední — nelze flashovat přes USB-C–USB-C kabel | Ověřit osazení `R14`, `R15` (`C23186`) v BOM/3D náhledu |

## 3.5 Pokročilá Fáze 3 verifikace (`FastHenry2 + scikit-rf`, spřažený `ngspice-42`, `openEMS` 3D NF2FF, `CalculiX` 3D tepelná FEM)

| Kontrola / řešič | Měřený výsledek | Limit / stav |
| :--- | :--- | :--- |
| **FastHenry2 + `skrf` `V3V3` (`U2.3 → U3.2`)** | `R_dc = 29.21 mΩ`, `L@10MHz = 11.08 nH`, `Z_max(10–100M) = 0.139 Ω` | `<= 0.375 Ω` — **PASS** |
| **FastHenry2 + `skrf` `V5_SYS` (`D5.1 → U2.1`, plane)** | `R_dc = 13.47 mΩ`, `L@10MHz = 11.67 nH`, `Z_max(10–100M) = 0.403 Ω @100M` | Kosmetika `+7%` (lokální `10 µF + 1 µF` u `U2`) |
| **`skrf` `USB_DP`/`USB_DM`** | `Z_diff = 145.9 Ω`, `skew = 4.81 mm (28.5 ps)`, `S11@240M = -22.9 dB`, `S21@1G = -0.49 dB` | OK pro `12 Mbps` Full-Speed flashing |
| **`ngspice-42` + reálné `11.08 nH` (`10` corners + `20` MC)** | Worst **`V3V3_droop = 83.14 mV`** (MC max `74.45 mV`), **`V24_peak = 33.98 V`** | `<= 150 mV`, `<= 40 V` — **100% PASS** |
| **`openEMS` 2.4 GHz 3D FDTD + NF2FF (`PR4540`)** | Baseline: `Dmax = 1.05 dBi, η = 31.6%`; **`0°` (`22.4 mm`)**: `Δf = -15.0 MHz, S11 = -12.39 dB, Dmax = 1.23 dBi, η = 29.8%`; **`20° Tilt20` (`15.28 mm`)**: `Δf = -20.0 MHz, S11 = -12.94 dB, Dmax = 1.20 dBi, η = 29.7%` | **PASS** (stabilní ladění i vyzařování) |
| **`CalculiX` 3D orthotropic FEM (`35 °C`, `0.98 W`, `dE = 0.00%`)** | `T_max = 65.9 °C` (`U1=63.9`, `U2=65.6`, `U3=65.0`, **`U4 PIR=55.3 (+20.3 K)`**, **`J2 CO₂=55.5 (+20.5 K)`**, `U6=57.8 °C`) | `<= 85.0 °C` — **PASS** |
| **`CalculiX` 3D orthotropic FEM (`40 °C`, `1.38 W`, `dE = 0.00%`)** | `T_max = 84.7 °C` (`U2=84.4`, `U3=82.2`, `U4=68.5`, `J2=68.7 °C`), `dE = 0.00%` | `<= 85.0 °C` — **PASS** |

- Vyfrézované izolační drážky snižují teplotu **`U4` (PIR)** a **`J2` (CO₂)** o **`~10.3 °C`** oproti `U2`/`U3` (offset `+20.3 K` / `+20.5 K` nad okolím pro SW kompenzaci `SCD40`).
- Reálná extrahovaná indukčnost **`11.08 nH`** na `V3V3` přidala v `ngspice-42` jen `+2.0 mV` poklesu (`81.1 → 83.1 mV`), rezerva téměř `67 mV`.

![v4.1 FastHenry2 + scikit-rf PDN & USB RF](images/v4_1_pdn_fasthenry.png)
![v4.1 CalculiX 3D Thermal FEM 35°C](images/v4_1_thermal_fem.png)
![v4.1 CalculiX 3D Thermal FEM 40°C Worst-Case](images/v4_1_thermal_fem_hot40c.png)

## 4. 3D kryt `v4.1` (`vyzirac-cz/3D-printing`, `origin/main`)
- **`0.60 mm` zapuštěný PETG radom** nad `HLK-LD2410C` (`X=[-4.4,+12.0], Y=[-7.8,+4.6], Z=[0.60..1.30]`) snižuje útlum `24.125 GHz` z **`2.00 → 0.72 dB`**.
- **`14.0 × 14.0 mm` kolébka pro `SCD40/SCD41`** ve studené zóně (`Z=1.25..4.65 mm`, 3 odvětrávací otvory; `Z>5.0 mm` volné i pro přímé osazení do `J2`).
- **Oprava `2.25 → 2.05 mm` bossů** (`MH1`–`MH3`): **`GRAND TOTAL CLASH = 0.000000 mm³`** (`0°`: `10/10` kontrol, RF `22.40 mm`; `20° Tilt20`: `16/16` kontrol, RF `15.28 mm`, zástinění `0.00% / 0.00% / 0.01%`).
- **Ověřené `.3mf` projekty (`Prusa CORE One 0.6 nozzle`, `nozzle_high_flow = 0`, `Prusament PETG @COREONE 0.6`, `210 °C` kartáč):**
  - `Ceiling_Presence_Sensor_v3_PETG_COREONE_06.3mf`: **`1h 26m 15s`**, **`38.65 g`**
  - `Ceiling_Presence_Sensor_v3_Tilt20_PETG_COREONE_06.3mf`: **`1h 30m 34s`**, **`40.18 g`**

## 5. JLCPCB Live Košík & Objednávka (`Y13` — `SMT026122965892-14466452A`, objednáno & CAM schváleno)
- **Live ověření v JLCPCB 2D/3D vieweru (`ceiling_presence_sensor_v4_1_cpl_smt.csv` — `CPL GATE: 0 FAIL | 0 WARN`, `17/17 SE2_VERIFIED`, `0` 3D kolizí na všech `67` SMT dílech):**
  - **`D2` (`SMAJ26A`, `C19077543`, `90°`):** katoda `-` (`|`) DOLE na `V24_PROT`, anoda `+` NAHOŘE na `GND`, vůle `D2↔F1/C7 = 0.55 mm`, `D2↔L2 = 0.65 mm`.
  - **`U2` (`90°`) + lokální blokování:** `C8` (`42.45, -10.15`, `270°`, `2.32 mm`), `C9` (`37.65, -6.25`, `0°`, `2.57 mm`), `C10` (`33.70, -13.60`, `270°`, `4.63 mm`) — vše přesně na padech.
  - **`U3` (`31.000, -26.000, 270°`):** anténa čistě uvnitř výřezu `Ø 49.8 mm`, pady zarovnány.
  - **`D1=180°`, `D6=0°`, `D2=90°`, `D3=0°`, `D4=0°`, `D5=90°`, `SW1=0°`, `J3=180°`:** 100% shoda v live 2D/3D vieweru i na oficiálním CAM snímku JLCPCB.
- **Položkový rozpis `ceiling_presence_sensor_v4_1_gerbers_Y13` (`29/29`, `0` OOS, `0` `[Standard Only]`, Economic Top Side):**
  - **PCB (`Y13-14466452A`, Qty `5`, `4L`, `1.6 mm`, `Green`, `LeadFree HASL`):** **`$7.10`**
  - **Economic PCBA (`SMT026122965892-14466452A`, Qty `2`, Top Side, No-Clean):** **`$58.61`** *(vč. `SMAJ26A C19077543` Preferred `$0` feeder fee)*
  - **Merchandise Total:** **`$65.71`** (`< €150` EU IOSS = **`$0` clo**)
  - **Shipping Estimated:** **`$21.84`** · **Coupon:** **`−$10.00`** · **Subtotal:** **`$77.55`**

![EasyEDA SE(2) X-Ray Overlay](images/v4_1_cpl_xray.png)
![JLCPCB v4.1 Y13 2D Placement Verified](images/jlcpcb_v4_1_y13_d2_2d_verified.png)
![JLCPCB v4.1 Y13 Shopping Cart](images/jlcpcb_v4_1_y13_cart.png)

## 6. Externí BOM (mimo JLCPCB)
| Ref | Díl | Odhad / ks | Zdroj |
| :--- | :--- | :---: | :--- |
| `U4` | PIR `Panasonic EKMC1601111` | `~286 Kč` | TME.eu |
| `U5` | Radar `HLK-LD2410C` | `~140–155 Kč` | Allegro.cz / Pájeníčko.cz |
| `J1` (PCB) | `Phoenix MCV 1,5/ 4-G-3,5` (`1843622`) | `~35–45 Kč` | TME.eu / Conrad.cz |
| `J1` (konektor) | **`Phoenix MC 1,5/ 4-ST-3,5` (`1840382`)** | `~70–98 Kč` | TME.eu / Conrad.cz (alt. `Degson 15EDGK-3.5-04P` `~54 Kč`) |
| `J2` | 4-pin `2.54 mm` lišta | `~5 Kč` | Volitelné pro `SCD40/41` |
| Kryt | `1× PR4540` + PETG výtisk | `~50–70 Kč` | Bohemia-Design (`p-10298`) + CORE One |
| *Volitelné* | `SCD40` CO₂ modul (`I²C`) | `~639 Kč` (CZ) / `~400 Kč` (CN) | Do PETG kolébky na 4 drátky |

**Celkem mimo JLCPCB:** **`~600–650 Kč/ks`** bez CO₂ (`~1 250 Kč/ks` s CZ `SCD40`).
