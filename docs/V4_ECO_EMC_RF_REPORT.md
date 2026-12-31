# Stropní senzor `v4-eco` — Kompletní EMC, SPICE & 3D RF audit a opravy

> **Projekt:** [`vyzirac-cz/ceiling-presence-sensor`](https://github.com/vyzirac-cz/ceiling-presence-sensor) · větev `feat/v4-economic-pcba` · commit `2eeb24b`  
> **Solvery:** `ngspice-42` (KLU/SPARSE) · `openEMS v0.37.0` 3D FDTD (Ubuntu 24.04 `aarch64`) · `KiCad 10` DRC/ERC  
> **Stav výroby:** JLCPCB košík **`Y10`** připraven k objednání (**$56.09** zboží / **$68.32** s dopravou a kuponem, nezaplaceno) · `SW1` opraven (`2eeb24b`)

---

## Shrnutí výsledků (KPI Scorecard)

Simulace na reálných řešičích před objednáním odhalily **2 kritické hardwarové chyby na PCB**, **2 chyby polarity diod v CPL (`D2`, `D3`)**, **kritický vnitřní zkrat `SW1.1 BOOT ↔ SW1.2 GND`** a **1 optimalizaci 3D tištěného krytu**. Všechny chyby na PCB jsou opravené, znovu odsimulované, prošly **`0/0/0` DRC**, **`0/0` ERC**, **`0 FAIL` ve statickém auditu** i **4/4 `ngspice-42` fault testy** a jsou nahrané ve finálním košíku JLCPCB **`Y10`**.

| Parametr / Test | `v3.2` Standard | `v4-eco` před opravou | `v4-eco` po opravě (`03a2f66`) | Výsledek |
| :--- | :---: | :---: | :---: | :---: |
| **Vedené rušení `H1` (`700 kHz`, EN 55032 Class B QP `56 dBµV`)** | neověřeno | **`74.3 dBµV`** (`+18.3 dB`) | **`25.2 dBµV`** (**`−30.8 dB` rezerva**) | **PASS** |
| **Vedené rušení vs AVG limit (`46 dBµV`)** | neověřeno | `+28.3 dB` FAIL | **`−20.8 dB` rezerva** | **PASS** |
| **`V3V3_SENS` soft-start (`Q3 AO3401A`) — propad `V3V3`** | jiný LDO | **`2.50 V`** *(BOR riziko!)* | **`3.242 V`** *(pokles jen `58 mV`)* | **PASS** |
| **`V3V3_SENS` špičkový záběrový proud `I_inrush`** | jiný LDO | **`10.05 A`** (`t_rise = 7.8 µs`) | **`0.73 A`** (`−93 %`, `t_rise = 89.7 µs`) | **PASS** |
| **`V5_RADAR` soft-start (`Q1 AO3401A`) — minimum `V5_SYS`** | bez `R22` | bez sériového `R` | **`5.254 V`** (`I_pk = 0.959 A`, `54.3 µs`) | **PASS** |
| **`SCD40` `205 mA / 5 ms` puls — pokles `V3V3_SENS`** | `~47 mV` | `34.9 mV` | **`35.5 mV`** (`3.295 → 3.259 V`) | **PASS** |
| **`PIR` filtrace (`R18=100 Ω, C28=22 µF, C14=100 nF`)** | `−66 dB` | `−66.0 dB @ 700 kHz` | **`−66.0 dB @ 700 kHz`** (`−65.8 @ 2.1 MHz`) | **PASS** |
| **Přepěťový puls `24 → 48 V / 2 ms` (`SMBJ28A`)** | `33.9 V` | `33.91 V` | **`33.91 V`** (`26.1 V` rezerva pod `60 V`) | **PASS** |
| **24.125 GHz PETG radom (`CRADLE_FACE_T = 1.25 mm`)** | `1.25 mm` | `2.00 dB` 2-way | `0.60 mm`: **`0.72 dB`** / `3.65 mm`: **`0.32 dB`** | **Volitelný upgrade** |
| **2.44 GHz `ESP32-C6-WROOM-1` detuning (kryt + `MH3`)** | MINI-1 | neověřeno | **`Δf = −20 MHz`** (šroub jen `+5 MHz`) | **PASS** |
| **KiCad 10 DRC / ERC** | `0/0` | `0/0` (`1` silk warn) | **`0` chyb / `0` nepřipojených / `0` silk warn** | **PASS** |
| **Celková cena JLCPCB (5× PCB, 2× PCBA, doprava, sleva)** | `$257.47` *(clo!)* | `$65.62` (`Y7`) | **`$68.32`** (`Y10`, pod `€150` IOSS) | **−73.5 %** |

> [!IMPORTANT]
> **Co zachránilo prototyp před chybou?** Předběžná `ngspice-42` simulace odhalila, že paralelní `R20 ∥ C30` mezi Gate a Source PMOS tranzistoru zpomaluje **pouze vypínání**. Při zapnutí NMOS `Q4` vybil `C30` za `~0.2 µs` a strhl `V3V3` na **`2.50 V`** (těsně u Brown-Out resetu ESP32-C6). Přidání jediného základního rezistoru **`R21 = 10 kΩ`** (`C25804`, **$0** extra poplatek) — a preventivně i **`R22 = 10 kΩ`** na radarovém spínači `Q1/Q2` — problém definitivně odstranilo.

---

## 1. Vedené rušení (`ngspice-42` + CISPR 32 / EN 55032 Class B)

### Příčina problému
Buck regulátor **`LMR16006X`** spíná na **`700 kHz`** (pozor: až verze `LMR16006Y` běží na `2.1 MHz`!). Původní feritová perlička **`FB1`** (`600 Ω @ 100 MHz`, `C1017`) má na `700 kHz` impedanci jen několik ohmů, takže pouštěla spínací pulzy přímo zpět do `24 V` kabeláže (`74.3 dBµV`, tedy **`+18.3 dB`** nad limitem Quasi-Peak).

### Provedená oprava: 3-pólový Pi-filtr `C1 – L2 – C2`
```mermaid
flowchart LR
    J1["24 V DC vstup (J1)"] --> F1["F1 PTC (300 mA)"]
    F1 --> D1["D1 SS310"]
    D1 --> P["V24_PROT + D2 SMBJ28A + C1 (4.7 uF 50V)"]
    P --> L2["L2 SWPA252012S100MT (10 uH, C37428)"]
    L2 --> F["V24_FILT + C2 (4.7 uF 50V) + C3 (100 nF)"]
    F --> U1["U1 LMR16006X (700 kHz Buck)"]
```

### Srovnání všech reálně odsimulovaných variant (`150 kHz – 30 MHz`)

| Varianta vstupního filtru | `H1` (`700 kHz`) | `H2` (`1.4 MHz`) | `H3` (`2.1 MHz`) | Rezerva vs QP (`56 dBµV`) | Rezerva vs AVG (`46 dBµV`) | Stav |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Původní `FB1` (`600 Ω @ 100 MHz`, `C1017`) | `74.3 dBµV` | `65.8 dBµV` | `62.2 dBµV` | `+18.3 dB` | `+28.3 dB` | **FAIL** |
| Samotná `10 µH` `0805` (bez `C1` před ní) | `71.8 dBµV` | `60.1 dBµV` | `52.9 dBµV` | `+15.8 dB` | `+25.8 dB` | **FAIL** |
| `10 µH` + `4.7 µF` Pi-filtr (`DCR = 0.40 Ω`) | `18.7 dBµV` | `−1.0 dBµV` | `−7.4 dBµV` | `−37.3 dB` | `−27.3 dB` | PASS |
| `22 µH` (`C83472`) + `4.7 µF` Pi-filtr *(nevešlo se 4×4 mm)* | `11.3 dBµV` | `−6.0 dBµV` | `−8.4 dBµV` | `−44.7 dB` | `−34.7 dB` | PASS |
| **FINÁLNÍ `C1–L2(C37428)–C2` (`10 µH, DCR = 0.69 Ω`)** | **`25.2 dBµV`** | **`4.3 dBµV`** | **`−6.3 dBµV`** | **`−30.8 dB`** | **`−20.8 dB`** | **PASS (na PCB)** |

> [!TIP]
> **Klíčové zjištění:** Samotná výměna `FB1` za `10 µH` cívku nestačí (`71.8 dBµV`, stále FAIL). Rozhodující bylo otočit **`C1` (`4.7 µF / 50 V`, `C29823`)** před `L2` na větev `V24_PROT`, čímž vznikl skutečný **C–L–C Pi-filtr** se strmým útlumem `60 dB/dekádu`. DC úbytek na `L2` je pouze **`82.0 mV`** a zvlnění na vstupu bucku **`170 mVpp`** (`0.7 %` z `23.34 V`).

---

## 2. Soft-start PMOS spínačů (`R21` & `R22`) a napájecí testy (`ngspice-42`)

```mermaid
flowchart LR
    MCU["ESP32-C6 GPIO20 / GPIO21"] --> QN["Q4 / Q2 (2N7002, Basic C8545)"]
    QN --> R["R21 / R22 (10 kOhm, Basic C25804)"]
    R --> G["Gate node + R20/R9 (100k) || C30/C29 (100 nF)"]
    G --> QP["Q3 / Q1 (AO3401A, Basic C15127)"]
    QP --> RAIL["V3V3_SENS / V5_RADAR"]
```

- **Větev `V3V3_SENS` (`Q3/Q4` + `R21 = 10 kΩ`):**
  - Záběrový proud `I_inrush`: **`10.05 A → 0.73 A`** (**−93 %**).
  - Nejnižší napětí na `V3V3` při zapnutí senzorů: **`2.50 V → 3.242 V`** (pouze `58 mV` pokles, daleko nad BOR prahem `~2.55 V`).
  - Náběh `t_rise (10→90 %)`: **`7.8 µs → 89.7 µs`** (`11.5×` jemnější).
  - Zatěžovací puls `SCD40` (`205 mA / 5 ms`): pokles **`35.5 mV`** (`3.295 → 3.259 V`) — **PASS**.
- **Větev `V5_RADAR` (`Q1/Q2` + `R22 = 10 kΩ`):**
  - Záběrový proud `I_inrush`: **`0.959 A`**, minimum `V5_SYS`: **`5.254 V`**, ustálené `V5_RADAR`: **`5.335 V`**, `t_rise = 54.3 µs` — **PASS**.
- **Další ověřené bloky (`ngspice-42` + analytika):**
  - **PIR filtr (`R18 = 100 Ω, C28 = 22 µF, C14 = 100 nF`):** útlum **`−66.0 dB` @ `700 kHz`**, **`−65.8 dB` @ `2.1 MHz`**.
  - **Induktivní přepětí `24 → 48 V / 2 ms` (`F1 + D1 + D2 SMBJ28A`):** omezeno na **`33.91 V`** (`26.1 V` rezerva pod limitem `60 V` u `LMR16006X`).
  - **`I²C` sběrnice (`4.7 kΩ ∥ 10 kΩ = 3.2 kΩ` s `SCD40` modulem):** `t_rise = 162.7 ns` @ `100 kHz`, `I_sink = 0.906 mA`.
  - **`U2 AMS1117-3.3`:** rezerva vstupu `1.40 V`, `T_j = 105.2 °C` při okolí `45 °C` (`+19.8 °C` rezerva).

### Výchozí 4-panel `ngspice-42` report
![Baseline 4-panel ngspice-42 EMC a napájecí report](./images/v4_eco_spice_emc_report.png)

### Srovnání před a po opravách (`C37428` Pi-filtr + `R21/R22`)
![Finální srovnání před a po opravách](./images/v4_eco_spice_fixes_comparison.png)

---

## 3. Reálné 3D FDTD RF simulace (`openEMS v0.37.0`, Ubuntu `aarch64`)

### 3A. `24.125 GHz` PETG radomový sweep (`HLK-LD2410C`, `ε_r = 2.9`, `tan δ = 0.01`, `λ_0 = 12.43 mm`, `λ_g = 7.30 mm`)

Křížová kontrola proti analytickému Fresnelovu řešení vyšla s shodou **`< 0.015 dB`** ve všech 13 bodech (`1.73 s` celkový čas).

| Tloušťka PETG `t` | `S11` odraz | `S21` průchod (1-way) | Obousměrná ztráta | Vliv na dosah radaru | Poznámka |
| :---: | :---: | :---: | :---: | :---: | :--- |
| `0.00 mm` | `−57.22 dB` | `−0.004 dB` | `0.01 dB` | `0.0 %` | Volný prostor (reference) |
| **`0.60 mm`** | `−11.49 dB` | `−0.360 dB` | **`0.72 dB`** | **`−4.1 %`** | **Ultra-tenké okénko (doporučeno)** |
| `0.80 mm` | `−9.51 dB` | `−0.565 dB` | `1.13 dB` | `−6.3 %` | Přijatelný kompromis |
| `1.00 mm` | `−8.19 dB` | `−0.774 dB` | `1.55 dB` | `−8.5 %` | Střední ztráta |
| **`1.25 mm`** | **`−7.13 dB`** | **`−1.002 dB`** | **`2.00 dB`** | **`−10.9 %`** | **Současný kryt `v3.2` (`CRADLE_FACE_T`)** |
| `1.50 mm` | `−6.53 dB` | `−1.168 dB` | `2.34 dB` | `−12.6 %` | Blízko `λ_g/4` maxima odrazu |
| `1.80 mm` | `−6.27 dB` | `−1.250 dB` | `2.50 dB` | `−13.4 %` | **Nejhorší čtvrtvlnná `λ_g/4` stěna!** |
| `2.15 mm` | `−6.54 dB` | `−1.178 dB` | `2.36 dB` | `−12.7 %` | Vyhnout se |
| `2.50 mm` | `−7.52 dB` | `−0.946 dB` | `1.89 dB` | `−10.3 %` | Střední ztráta |
| `3.00 mm` | `−11.00 dB` | `−0.481 dB` | `0.96 dB` | `−5.4 %` | Dobré |
| `3.40 mm` | `−18.66 dB` | `−0.203 dB` | `0.41 dB` | `−2.3 %` | Výborné |
| **`3.65 mm`** | **`−42.70 dB`** | **`−0.160 dB`** | **`0.32 dB`** | **`−1.8 %`** | **Optimální půlvlnná `λ_g/2` stěna (+`1.68 dB`!)** |
| `4.00 mm` | `−15.90 dB` | `−0.293 dB` | `0.59 dB` | `−3.3 %` | Dobré |

### 3B. `2.44 GHz` `ESP32-C6-WROOM-1` rozladění antény (`Ø 49.8 mm` PCB, východní výřez)

| Scénář (`37 720` buněk, `PML_8`) | Rezonance `f_res` | Posun `Δf` | `S11` v minimu | `S11 @ 2.44 GHz` | Nejhorší v `2.40–2.48 GHz` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Case A — volný prostor (PCB + výřez)** | `2.415 GHz` | ref | `−9.35 dB` | `−9.08 dB` | `−7.80 dB` |
| **Case C — jen `1.35 mm` PETG stěna (`0.85 mm` mezera)** | `2.390 GHz` | **`−25.0 MHz`** | `−9.40 dB` | `−8.33 dB` | `−6.69 dB` |
| **Case B — PETG stěna + ocelový M2.5 šroub `MH3`** | `2.395 GHz` | **`−20.0 MHz`** | `−9.84 dB` | `−8.78 dB` | `−7.05 dB` |

![openEMS 3D FDTD RF report](./images/v4_eco_openems_rf_report.png)

---

## 4. Chirurgické úpravy PCB, DRC/ERC a finální košík JLCPCB (`Y10`)

- **`FB1` (`C1017`, `0805`) → `L2` (`SWPA252012S100MT`, `C37428`, `10 µH`)** na `(42.95, 37.90, 90°)` — skladem, Economic-eligible.
- **`C1` (`4.7 µF 50 V`, `C29823`)** otočen o `180°` na `(24.90, 46.80)` a přepojen na `V24_PROT` před `L2`. `V24_FILT` bezpečně obvedena kolem `J1.4`.
- **`R21` (`10 kΩ 1%`, Basic `C25804`)** přidán na `(15.60, 36.85, 270°)` v sérii `Q4.3 → R21 → Q3.1` (`SENS_GATE_DRV → SENS_GATE`).
- **`R22` (`10 kΩ 1%`, Basic `C25804`)** přidán na `(20.90, 11.125, 180°)` v sérii `Q2.3 → R22 → Q1.1` (`RADAR_GATE_DRV → RADAR_GATE`) přes čisté propojky na `In2.Cu`.
- **`TP_3V3`** posunut na `(45.45, 36.85)` a přední potisk **`3V3`** posunut na `(42.95, 35.80)` → odstraněno poslední `silk_over_copper` varování.
- **Potisky & kalibrace všech 6 diod ověřeny živě v JLCPCB 2D (`70ea8a2`):** `D1, D6` vyměněny na Basic **`SS34` (`C8678`, `40 V`)** (`D1=0°` `-` vlevo, `D6=180°` `-` vpravo); **`D2 SMBJ28A` opraveno `270° → 90°`** (`-` dole na `V24_PROT`, `+` nahoře na `GND`); **`D3 RED` opraveno `180° → 0°`** (`-` vlevo na `GND`, `+` vpravo na `LED_A`); `D4=0°` (`-` vlevo), `D5=90°` (`-` dole).
- **Verifikace:** KiCad 10 DRC = **`0` chyb / `0` nepřipojených / `0` silkscreen varování**, ERC = **`0` chyb / `0` nezapojených vodičů**.

### Rozpis ceny košíku JLCPCB **`ceiling_presence_sensor_v4_eco_gerbers_Y10`**
| Položka | Hodnota | Poznámka |
| :--- | :---: | :--- |
| PCB (`Y10-14466452A`, Qty `5`, 4 vrstvy, `LeadFree HASL`) | **`$7.10`** | Obnovený **`$2.00 Special offer`** |
| Economic PCBA (`SMT026122664587-14466452A`, Qty `2`, Top) | **`$48.99`** | Setup `$8.24` + Stencil `$1.55` + Díly `$15.48` + Extended `$21.63` + SMT `$0.78` + Confirm `$0.45` + N₂ `$0.86` |
| **Zboží celkem** | **`$56.09`** | **`29/29` matched, `0` `[Standard Only]`, pod EU IOSS `€150` (`$0` clo)** |
| Odhad dopravy + kupon | `+$22.23 − $10.00` | `0.35 kg`, expedice `2027-01-01` |
| **Finální subtotal v košíku** | **`$68.32`** | **Úspora −$189.15 (`−73.5 %`) oproti `v3.2` Standard (`$257.47`)** |

### Finální 3D rendery PCB `v4-eco` a košík `Y10`
![Finální 3D render vrchní strany PCB v4-eco](./images/v4_eco_final_top.png)
![Finální 3D render spodní strany PCB v4-eco](./images/v4_eco_final_bottom.png)
![Finální košík JLCPCB Y10 ($68.32 subtotal, Y4 odškrtnuto)](./images/jlcpcb_v4_eco_y10_cart.png)

---

## 5. Dvouvrstvý Short & Pinout Audit (`pcbnew` + 4-případová `ngspice-42` simulace)

- **Opravená kritická chyba `SW1` (`TS-1187A`, `C318884`):** Horní pár (`1–2`) i spodní pár (`3–4`) jsou uvnitř trvale propojeny; původní zapojení `BOOT` na `1` a `GND` na `2` trvale zkratovalo `GPIO9` na `GND`. Opraveno přesunem `GND` z `SW1.2` (`NC`) na **`SW1.4`** + nový `GND` prokov `(40.15, 14.30)`.
- **Vrstva 1 — Statický audit (`audit_pcb_shorts_and_pinout.py`):** `38` sítí, **`0` FAIL, `0` WARN** (4-pin spínače, pasivy, `< 500 Ω` mosty na `GND`, plovoucí sítě, polarita `D1–D6`, `66` řádků CPL).
- **Vrstva 2 — 4 nezávislé `ngspice-42` fault testy (start z `0 V`):**
  - **A (`+24 V` + `SW1`):** uvolněno `V(BOOT) = 3.291 V`, stisknuto `0.000007 V`; `V5_BUCK = 5.348 V`, `V3V3 = 3.292 V`, `V3V3_SENS = 3.289 V`, `V5_RADAR = 5.107 V`, `I_LED = 1.49 mA`.
  - **B (`USB-C 5 V` jen):** `V5_SYS = 4.981 V`, `V3V3 = 3.295 V`, zpětný únik přes `D5` = **`20.0 µA`**.
  - **C (přepólování `−24 V` na `J1`):** `D1 (SS34)` blokuje, `V24_PROT = −0.341 V`, `|I_J1| = 10.0 µA`.
  - **D (`+24 V` + `USB-C 5 V` současně):** `D5` vyhrává (`V5_SYS = 5.336 V`), zpětný únik přes `D4` do USB = **`20.0 µA`**.
- **Verifikace:** KiCad 10 DRC **`0/0/0`**, ERC **`0/0`**.
