# PSU / Power Distribution Board — Design Plan & Documentation

Project: `pcb/psu/psu.kicad_pro`

Target: 12 V in → 5 V (servos + WS2812 LED strip + ESP32) and 3.3 V
aux out, 2-layer PCB, hand-solder friendly, EU/Austria sourceable parts.

Status: **schematic done, footprints assigned, PCB layout and routing done.**
`psu.pdf` is the rendered schematic. ERC: 0 electrical errors (one
library-mismatch warning on the local AP64501 symbol, see §7). PCB: 96 × 64 mm,
2 layers, GND pours on both layers, DRC 0 errors / 0 unconnected.
Preview: `psu_pcb_preview.png`; JLC-ready Gerbers: `psu_jlcpcb_gerbers.zip`.

---

## 1. What this board does (decisions in short)

| Item | Decision |
|---|---|
| Input | 12 V DC, 5 A wall adapter, 5.5 × 2.1 mm barrel jack, centre positive (`J1`) |
| Input protection | 4 A time-lag fuse (`F1`) + P-channel MOSFET reverse-polarity protection (`Q1`) with 12 V gate zener (`D1`) |
| 5 V rail | **AP64501 synchronous 5 A buck** (`U2`), 12 V → 5 V, 570 kHz, external loop compensation |
| 5 V load budget | 2 servos + WS2812 strip (0.5 A) + ESP32 DevKit + 3.3 V LDO → ≈ 4.1 A absolute peak (both servos stalled), 1.9 A typical. The 5 A buck covers this. |
| 12 V input current | ≈ 1.9 A max at 5 V / 4.1 A (90 % eff.). The 4 A fuse is correct for this board, not the 5 A of the adapter. |
| 3.3 V rail | AMS1117-3.3 LDO (`U3`) → 3.3 V rail (no external connector; `J7` was removed). 1 A capable, ~0.85 W worst case. |
| ESP32 | Pre-built DevKit on 2 × 19-pin female headers (`U1`). Powered from the PCB **+5V via pin 19 (EXT_5V)**. Pin 1 (3V3) stays open. **No second supply.** |
| Servos | Driven by the **ESP32 PWM**: `IO26` (pin 10) → `SERVO1_SIG` → `J3.3`, `IO27` (pin 11) → `SERVO2_SIG` → `J4.3`. |
| LED strip | **WS2812 type, 5 V**, on 3-pin header `J2` (`1 = +5V`, `2 = DI`, `3 = GND`). Data from ESP32 `IO25` (pin 9) through series resistor `R5` (330 Ω). |
| Servo bulk cap | `C9` = 1000 µF / 16 V low-ESR electrolytic at the servo headers. |
| User parts reused | 10 kΩ 0805: `R1`. (The 1N4148 parts are not used in this revision.) |

### Parts removed to keep it simple
- `Q2`, `R5`, `R6`-as-100R, `D2`, `D3`, `J3` (old low-side MOSFET LED
  switch + flyback + supply-select jumper) — removed. The LED strip is
  now driven directly with a data line.
- `J6`, `R7`, `R8`, `D4`, `D5` (old external servo PWM input) — removed.
  The ESP32 drives the servos directly.
- `D6` (optional TVS), `C6` (optional COMP cap), `J8` (extra 5 V header)
  — removed.

---

## 2. Block diagram

```
12V 5A --> J1 barrel --> F1 T4A --> Q1 P-FET rev.prot. --> VIN (12V)
                                                              |
                        +-------------------------------------+
                        |
                   U2 AP64501 buck 12V->5V (5A)
                   L1 3.3uH, C6..C8 3x22uF, C9 1000uF
                        |
            +-----------+-----------+-------------+
            |                       |             |
     J3/J4 servo headers      U3 AMS1117-3.3   U1 ESP32    J2 WS2812 strip
     (+C9 1000uF bulk)        +3V3 (no hdr)   pin19 <- +5V   1 = +5V
     SIG <- U1 IO26/IO27       out              IO25 -> R5 -> 2 = DI
                                                (330R)         3 = GND
```

Schematic text blocks (1–6):
1. 12V input + protection
2. 5V buck (AP64501)
3. 3.3V LDO (AMS1117)
4. ESP32 DevKit (`U1`, powered from `+5V` at pin 19)
5. Servo outputs (ESP32 PWM on `IO26` / `IO27`)
6. WS2812 LED strip (ESP32 data on `IO25`)

---

## 3. Complete netlist (pin-to-pin)

### 3.1 Input, fuse, reverse-polarity protection

| Net | Pin A | Pin B | Notes |
|---|---|---|---|
| `RAW_12V` | J1.1 (centre pin) | F1.1 | Barrel jack pin 1 = centre positive |
| `VIN_F` | F1.2 | Q1.2 (Drain) | Fused, unprotected 12 V |
| `VIN` | Q1.3 (Source) | D1.1 (cathode, band) | Protected 12 V rail; Q1 source |
| `GND` | R1.1 (10 kΩ) | GND | Gate pull-down: turns Q1 ON when input is positive (Vgs = -12 V) |
| `Q1_GATE` | Q1.1 (Gate) | R1.2 | Other end of gate pull-down |
| `Q1_GATE` | Q1.1 | D1.2 (anode) | 12 V zener clamps Vgs (Q1 max ±16 V); cathode to VIN/source |
| `VIN` | D1.1 | C1.1, C2.1 | Buck input caps |
| `VIN` | C1.1, C2.1 | U2.2 (VIN) | — |
| `VIN` | U2.2 | U2.3 (EN) | Enable tied high |
| `GND` | J1.2, J1.3 | GND | Sleeve + switch tied to ground |
| `GND` | C1.2, C2.2 | GND | Buck input cap return |

### 3.2 5 V buck converter (U2 = AP64501SP-13, SO-8EP)

U2 pinout: 1 BST, 2 VIN, 3 EN, 4 SS, 5 FB, 6 COMP, 7 GND, 8 SW,
9 exposed pad (EP).

| Net | Pin A | Pin B | Notes |
|---|---|---|---|
| `BST` | U2.1 (BST) | C3.1 (100 nF) | Bootstrap cap |
| `SW` | U2.8 (SW) | C3.2 (100 nF) | Other end of bootstrap cap |
| `SW` | U2.8 | L1.1 | Switching node → inductor |
| `+5V` | L1.2 | C6.1, C7.1, C8.1 | Output caps |
| `SS` | U2.4 (SS) | C4.1 (10 nF) | Soft-start cap; C4.2 = GND |
| `FB` | U2.5 (FB) | R2.2 (52.3 kΩ) | Feedback node |
| `FB` | U2.5 (FB) | R3.1 (10 kΩ) | Feedback node |
| `+5V` | R2.1 | — | 52.3 k top resistor to FB |
| `GND` | R3.2 | GND | 10 k bottom resistor |
| `COMP` | U2.6 (COMP) | R4.1 (15.8 kΩ) | Compensation |
| `COMP_RC` | R4.2 | C5.1 (2.7 nF) | Series RC |
| `GND` | C5.2 | GND | — |
| `GND` | U2.7, U2.9 (EP) | GND | Exposed pad to GND plane via thermal vias |

**Output voltage check:** Vfb = 0.8 V, Vout = 0.8 × (1 + 52.3/10) =
**4.98 V**.

**Inductor ripple:** ΔI_L = 5 × (12−5) / (12 × 3.3 µH × 570 kHz) =
**1.55 A peak-to-peak**. With 4 A load, I_peak ≈ 4.8 A (< 5 A limit).

### 3.3 5 V distribution and 3.3 V LDO (U3 = AMS1117-3.3, SOT-223)

U3 pinout: 1 GND, 2 VOUT + tab, 3 VIN.

| Net | Pin A | Pin B | Notes |
|---|---|---|---|
| `+5V` | L1.2 / C6.1 | C9.1 (+) | 1000 µF bulk at servo headers |
| `+5V` | C9.1 (+) | J3.2, J4.2 | Servo power pins |
| `+5V` | C9.1 | U3.3 (VIN) | LDO input |
| `+5V` | U3.3 | C10.1 (10 µF) | LDO input cap; C10.2 = GND |
| `+3V3` | U3.2 (VOUT/tab) | C11.1 (22 µF) | LDO output cap; C11.2 = GND |
| `GND` | U3.1 | GND | — |
| `GND` | C9.2 (−) | GND | Bulk cap return |

Note: `J7` (3.3 V output header) was removed from the schematic by the user.
`+3V3` now ends at `U3.2` and `C11.1`; `U3`, `C10` and `C11` stay on the board.

### 3.4 ESP32 DevKit (U1, existing symbol)

| Net | Pin A | Pin B | Notes |
|---|---|---|---|
| `+5V` | U1.19 (EXT_5V) | C12.1 (10 µF), C13.1 (100 nF) | DevKit power input (its own onboard LDO makes 3.3 V) |
| `GND` | U1.14 (GND1), U1.32 (GND2), U1.38 (GND3) | GND | All three ground pins |
| `GND` | C12.2, C13.2 | GND | Decoupling |
| `LED_DATA` | U1.9 (IO25) | R5.1 (330 Ω) | WS2812 data out |
| `SERVO1_SIG` | U1.10 (IO26) | J3.3 | Servo 1 PWM (3.3 V logic) |
| `SERVO2_SIG` | U1.11 (IO27) | J4.3 | Servo 2 PWM (3.3 V logic) |
| — | U1.1 (3V3) | **leave open** | Do not connect: DevKit already regulates 3.3 V |
| — | U1.2 (EN) and strapping pins | **leave open** | — |

### 3.5 WS2812 LED strip header (J2, 1×3)

| Net | Pin A | Pin B | Notes |
|---|---|---|---|
| `LED_DATA` | R5.1 (330 Ω) | U1.9 (IO25) | ESP32 data out |
| `LED_DI` | R5.2 | J2.2 (DI) | Data into strip (series resistor protects/limits ringing) |
| `+5V` | J2.1 | +5V | Strip power (counts in the 5 V budget) |
| `GND` | J2.3 | GND | Strip ground |

| J2 pin | Function |
|---|---|
| 1 | +5V |
| 2 | DI (data in) |
| 3 | GND |

> The ESP32 drives WS2812 DI with 3.3 V logic. This usually works on a
> short wire. If the strip flickers or shows wrong colours, add a 5 V
> level shifter (e.g. 74HCT125/74AHCT125) on the data line later.

### 3.6 Servo headers (driven by ESP32)

| Net | Pin A | Pin B | Notes |
|---|---|---|---|
| `GND` | J3.1, J4.1 | GND | Servo GND |
| `+5V` | J3.2, J4.2 | +5V | Servo power (after C9 bulk cap) |
| `SERVO1_SIG` | J3.3 | U1.10 (IO26) | ESP32 PWM 1 → servo 1 |
| `SERVO2_SIG` | J4.3 | U1.11 (IO27) | ESP32 PWM 2 → servo 2 |

> Servo header pin order is GND / +5V / SIG (brown/red/orange or
> black/red/white). Verify against your servo's connector.

### 3.7 Full GND list
J1.2, J1.3, R1.1, C1.2, C2.2, U2.7, U2.9, C4.2, R3.2, C5.2, C6.2, C7.2,
C8.2, C9.2, U3.1, C10.2, C11.2, U1.14, U1.32, U1.38, C12.2, C13.2,
J3.1, J4.1, J2.3.

---

## 4. Bill of Materials (EU sourceable) and footprints

All parts are standard EU-stocked items (Reichelt, Mouser EU, DigiKey EU,
TME, RS/Farnell). Verify live stock at order time. Footprints are already
assigned in `psu.kicad_sch`.

| Designator | Value | Footprint (KiCad) | Qty | MPN | EU supplier |
|---|---|---|---|---|---|
| U1 | ESP32-DevKitC 38-pin | `psu_footprints:ESP32-DevKitC_38Pin` (custom, see below) | 1 | existing user module | — |
| U2 | AP64501SP-13 | `Package_SO:SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.3mm_ThermalVias` | 1 | Diodes AP64501SP-13 | Mouser EU, DigiKey, TME |
| U3 | AMS1117-3.3 | `Package_TO_SOT_SMD:SOT-223-3_TabPin2` | 1 | AMS1117-3.3 (AMS; second sources: UMW, EVVO) | Mouser EU, DigiKey, Reichelt |
| Q1 | IPD50P04P4L11ATMA2 | `Package_TO_SOT_SMD:TO-252-3_TabPin2` | 1 | Infineon IPD50P04P4L11ATMA2 | Mouser EU, DigiKey, RS |
| D1 | BZT52C12 (12 V zener) | `Diode_SMD:D_SOD-123` | 1 | Diodes BZT52C12-7-F | Mouser EU, DigiKey |
| L1 | SRP1038A-3R3M (3.3 µH) | `Inductor_SMD:L_Bourns_SRP1038C_10.0x10.0mm` | 1 | Bourns SRP1038A-3R3M | Mouser EU, DigiKey |
| F1 | T4A 5×20 mm + holder | `Fuse:Fuseholder_Cylinder-5x20mm_Schurter_FPG4_Vertical_Closed` | 1 | Schurter 0034.3123 + FPG4 holder | Reichelt, Mouser EU |
| J1 | DC barrel jack 5.5×2.1 | `Connector_BarrelJack:BarrelJack_CUI_PJ-102AH_Horizontal` | 1 | Same Sky PJ-002AH (verify footprint) | Mouser EU, DigiKey |
| J2 | WS2812 strip (5V/DI/GND) | `Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical` | 1 | generic 1×3 header | Reichelt, Mouser EU |
| J3, J4 | servo GND/+5V/SIG | `Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical` | 2 | generic 1×3 header | Reichelt, Mouser EU |
| R1 | 10 kΩ | `Resistor_SMD:R_0805_2012Metric` | 1 | Yageo RC0805FR-0710KL | Reichelt, Mouser EU |
| R2 | 52.3 kΩ 1 % | `Resistor_SMD:R_0805_2012Metric` | 1 | Yageo RC0805FR-0752K3L | Mouser EU, DigiKey |
| R3 | 10 kΩ 1 % | `Resistor_SMD:R_0805_2012Metric` | 1 | Yageo RC0805FR-0710KL | Mouser EU, DigiKey |
| R4 | 15.8 kΩ 1 % | `Resistor_SMD:R_0805_2012Metric` | 1 | Yageo RC0805FR-0715K8L | Mouser EU, DigiKey |
| R5 | 330 Ω | `Resistor_SMD:R_0805_2012Metric` | 1 | Yageo RC0805FR-07330RL | Mouser EU, DigiKey |
| C1, C2 | 10 µF 50 V X7R | `Capacitor_SMD:C_1206_3216Metric` | 2 | Samsung CL31B106KBHNNNE | Mouser EU, DigiKey |
| C3, C13 | 100 nF 50 V X7R | `Capacitor_SMD:C_0603_1608Metric` | 2 | Kemet C0603C104K5RACTU | Reichelt, Mouser EU |
| C4 | 10 nF 25 V X7R | `Capacitor_SMD:C_0603_1608Metric` | 1 | Würth 885012206065 | Mouser EU, DigiKey |
| C5 | 2.7 nF 50 V C0G | `Capacitor_SMD:C_0603_1608Metric` | 1 | Murata GRM1885C1H272JA01D | Mouser EU, DigiKey |
| C6, C7, C8 | 22 µF 25 V X7R | `Capacitor_SMD:C_1210_3225Metric` | 3 | Samsung CL32B226KAJNNNE | Mouser EU, DigiKey |
| C9 | 1000 µF 16 V | `Capacitor_THT:CP_Radial_D10.0mm_P5.00mm` | 1 | Panasonic EEU-FR1C102 | Mouser EU, Reichelt |
| C10, C12 | 10 µF 25 V X7R | `Capacitor_SMD:C_0805_2012Metric` | 2 | Samsung CL21B106KAFNNNE | Mouser EU, DigiKey |
| C11 | 22 µF 10 V X7R | `Capacitor_SMD:C_0805_2012Metric` | 1 | Samsung CL21A226KQCLNNE | Mouser EU, DigiKey |
| H1, H2 | 1×19 female header | `PinSocket_1x19_P2.54mm_Vertical` (2 pieces) | 2 | generic | Reichelt, Mouser EU |

Notes:
- **J7 removed:** the 3.3 V output header was removed from the schematic.
  `U3`, `C10` and `C11` remain on the board.
- **U1 footprint:** `psu_footprints.pretty/ESP32-DevKitC_38Pin.kicad_mod`
  is a project-local footprint with two rows of 19 THT pads (2.54 mm
  pitch, row spacing 22.86 mm, pin 1 top-left, pin 38 top-right). Solder
  the two 1×19 female headers `H1/H2` into these pads. The footprint
  courtyard is 30 × 58 mm; the module antenna end should overhang the
  board edge or sit over a copper-free keep-out. Verify pin 1 position
  against your physical DevKit before layout.
- **J1 footprint:** the stock `PJ-102AH` barrel-jack footprint is used
  as the closest standard footprint. Verify the pad spacing against the
  PJ-002AH data sheet before ordering the PCB, or draw a PJ-002AH
  footprint from its data sheet.
- `psu_custom.kicad_sym` contains the AP64501 symbol; `psu_custom` and
  `psu_footprints` are registered in the project `sym-lib-table` and
  `fp-lib-table`.

---

## 5. PCB layout & routing checklist

### 5.1 Board stack and ground
- [ ] 2 layers, 1 oz (35 µm) copper, 1.6 mm. Top = components + power;
      Bottom = continuous GND plane.
- [ ] Keep bottom layer as an unbroken GND pour under U2/L1.
- [ ] Add top GND pour, stitched with vias (~2–3 mm grid).
- [ ] Thermal vias under U2's exposed pad (the chosen footprint already
      has thermal vias; keep them).

### 5.2 Buck converter
- [ ] Place C1/C2 → U2 → L1 → C6/C7/C8 in one tight cluster.
- [ ] C1/C2 within 3–5 mm of U2 VIN (pin 2) and GND.
- [ ] SW node U2.8 → L1.1: short, wide (1.5–2.0 mm), small copper area.
- [ ] FB trace from +5V side of C6..C8, away from SW/L1, R2/R3 at U2 pin 5.
- [ ] R4/C5 directly at U2 pin 6; C3 across pins 1 and 8; C4 at pin 4.
- [ ] Keep L1 and SW copper ≥ 20 mm from ESP32 antenna.
- [ ] U2 exposed pad to GND plane with thermal vias.

### 5.3 Trace widths (1 oz copper)
| Net / path | Current | Minimum | Recommended |
|---|---|---|---|
| 12 V input (J1 → F1 → Q1 → C1/C2 → U2) | ≤ 2.0 A | 1.0 mm | 1.5–2.0 mm |
| 5 V main (L1/C6..C8 → C9 → J3/J4) | 3–5 A peak | 2.0 mm | 2.5–3.0 mm + pour |
| 5 V branch to U3, U1 pin 19, J2 | ≤ 1 A | 0.5 mm | 0.8 mm |
| 3.3 V (U3 → +3V3) | ≤ 1 A | 0.5 mm | 0.8 mm |
| WS2812 DI (U1 IO25 → R5 → J2.2) | mA | 0.25 mm | 0.25–0.3 mm |
| Servo signals (U1 IO26/IO27 → J3/J4) | mA | 0.25 mm | 0.25–0.3 mm |
| GND | full current | bottom plane | pour + vias |

### 5.4 Star power routing and separation
- [ ] Star point: +5V node at C9 (+) / C6..C8 output.
- [ ] Thick branch to J3/J4 + C9; thin branches to U3 and U1 pin 19
      and J2.1.
- [ ] Servo return straight back to output caps' GND, away from ESP32.
- [ ] C9 within 10–15 mm of J3/J4.
- [ ] ESP32 antenna overhangs board edge (or copper-free keep-out on
      both layers).
- [ ] Buck section ≥ 20 mm from antenna and J3/J4 signals.
- [ ] Keep servo signal traces and LED data/connector J2 away from SW
      node and L1.
- [ ] C12/C13 within ~5 mm of U1 pin 19.

### 5.5 Connector and assembly notes
- [ ] J1 barrel jack at board edge; F1 close to J1 with thick traces.
- [ ] Silkscreen: label J1 `+12V` polarity, J2 `5V | DI | GND`,
      J3/J4 `GND | +5V | SIG`, fuse `T4A`.
- [ ] SMD parts are hand-solder friendly: 0805/1206, SOD-123, SOT-23 no
      longer used, SOT-223, TO-252, SO-8EP, 1210, headers. Only U2 has a
      thermal pad; use hot air or heat from below through vias.

### 5.6 Pre-fabrication checks
- [ ] Run KiCad ERC and PCB DRC.
- [ ] Check U2 thermal pad = GND; U1 GND pins 14/32/38 = GND; J1 pin 1
      = +12 V.
- [ ] Verify U1 custom footprint pad numbering and J1 footprint against
      the real parts.
- [ ] Verify J2 pin order against the WS2812 strip.
- [ ] Print 1:1 and check barrel jack, fuse holder, servo headers,
      DevKit headers.

---

## 6. Implementation status

1. Schematic symbols and wiring — **done** (`psu.kicad_sch`).
2. Net labels and block text annotations — **done**.
3. Footprints — **assigned for all 30 components**; project libraries
   `psu_custom.kicad_sym` and `psu_footprints.pretty` are in `pcb/psu/`.
4. Board outline — **done** (compact 96 × 64 mm outline; all 29 footprints
   placed in six labelled blocks).
5. Placement and routing — **done** (2 layers, 0.3 mm minimum track,
   0.6/0.3 mm vias, wide 1.5 mm 12 V / +5V rails, GND pours on top and bottom,
   antenna keep-out, DRC 0 errors, 0 unconnected; only 2 library-mismatch
   warnings for the intentional U2 thermal-via and U1 silk tweaks).
6. Gerbers produced — **done** (`gerbers/` and `psu_jlcpcb_gerbers.zip`,
   JLC 2-layer 1.6 mm, ≤100 × 100 mm tier). Bring-up test — after assembly.

---

## 7. Open points / notes

- ESP32 supply: connect only pin 19 (`EXT_5V`) to PCB +5V. Pin 1 (3V3)
  is left open. Do not connect USB and the PCB 5 V at the same time
  unless the DevKit has protection diodes.
- WS2812 data is 3.3 V from the ESP32 through R5 (330 Ω). For short
  wires this usually works. If flicker appears, add a 74HCT125/74AHCT125
  level shifter powered from 5 V.
- The 5 V budget includes the WS2812 strip (0.5 A). For long strips with
  many LEDs, check peak current and add local capacitance at J2.
- J2 pin order is assumed `1 = +5V, 2 = DI, 3 = GND`; verify against the
  actual strip connector before soldering.
- Servo PWM is 3.3 V logic; typical hobby servos accept it.
- J1 footprint is the stock CUI PJ-102AH footprint; verify it against
  the PJ-002AH drawing before ordering the PCB.
- U1 footprint is custom (2×19 THT pads, 22.86 mm row spacing). Check
  pad 1 orientation against your DevKit.
- ERC shows one harmless warning: the AP64501 schematic symbol differs
  from the copy in `psu_custom.kicad_sym` (field/value difference). No
  electrical errors.
- The AP64501 values follow the Diodes Inc. datasheet/EVM 5 V example.

---

## 8. Simulation results (12 V in → 5 V / 3.3 V)

Run `ngspice -b -o sim.log psu_sim.cir` in `pcb/psu/sim/` (see
`pcb/psu/sim/README.md`). The schematic has no SPICE models for the buck,
LDO, fuse, FET or connectors, so `sim/psu_sim.cir` is a separate
testbench with averaged behavioral models for `U2` and `U3` and the same
component values/loads. It does not model switching ripple.

Assumed loads: `+5V` 1.9 A nominal → 4.09 A peak (20–25 ms), including
LDO input; `+3V3` 0.1 A → 0.5 A (18–25 ms). 12 V source rise 0.5 ms.

| Quantity | Result |
|---|---|
| `+5V` nominal | 4.984 V |
| `+5V` startup peak | 5.001 V |
| `+5V` load-step trough (4.09 A) | 4.961 V (23 mV dip) |
| `+5V` startup to 4.9 V | 1.57 ms |
| `+3V3` nominal (0.1 A) | 3.297 V |
| `+3V3` load-step trough (0.5 A) | 3.285 V (12 mV dip); ~3.285 V at 0.5 A |
| `+3V3` startup to 3.2 V | 1.35 ms |
| 12 V input current nominal / peak | 0.869 A / 1.878 A |
| 5 V output current nominal / peak | 1.898 A / 4.088 A |

Outputs: `pcb/psu/sim/psu_sim_plot.png`, `psu_sim_data.txt`, `sim.log`.
The 4 A fuse has margin over the 1.88 A peak input current.

**Schematic fix during simulation:** `R1` was connected from `VIN` to
`Q1_GATE`, which kept the P-FET off (body diode only). It now connects
`Q1_GATE` to `GND` as a gate pull-down; `D1` clamps `Vgs` to 12 V. Q1
turns on with ~15 mΩ on-resistance.

### 8.1 KiCad simulation models

The schematic now has SPICE simulation fields so KiCad's simulator can run a
transient analysis directly. A `.tran 5u 35m 0 10u uic` text directive is in
the schematic. Models are in `pcb/psu/sim/psu_kicad.lib` and are assigned via
`Sim.Device`, `Sim.Library`, `Sim.Name` and `Sim.Pins`:

| Symbol | Model |
|---|---|
| U2 | `AP64501_KICAD` (averaged buck, feedback R2/R3 = 4.984 V) |
| U3 | `AMS1117_33_KICAD` (averaged LDO) |
| F1 | `FUSE_4A` (20 mΩ) |
| Q1 | `PMOS_REVPROT` (15 mΩ on-resistance) |
| Vin1 | built-in DC voltage source 12 V |

Excluded from simulation (`exclude_from_sim`): `U1`, `J1`, `J2`, `J3`, `J4`,
`D1`, `R5` (connectors/ESP32, and gate/LED parts not needed for the power
path). Capacitors with a rating in their visible value (e.g. `22uF/25V`) have
hidden `Sim.Params` values (`c=22u`) for valid SPICE numbers.

Unloaded transient result from the KiCad-exported SPICE netlist: +5V = 4.984 V,
+3V3 = 3.300 V, VIN ≈ 12.0 V. Add load resistors or use `sim/psu_sim.cir` for
load-step tests. On macOS the KiCad simulator may show harmless `spinit` /
`CMdevNum` / `ivlng` messages; the `.tran` directive makes the job run.

---

## 9. Part values, sources and datasheets

Every value comes from one of three places: the chip datasheet
(reference circuit or table), a calculation shown below, or a common
practice choice (marked).

### 9.1 What Q1 does

`Q1` is a P-channel MOSFET in the positive 12 V line, between the fuse
and the rest of the board. It is **reverse-polarity protection**:

- Correct polarity (centre positive): `R1` pulls the gate to GND, so
  Vgs = −12 V. The MOSFET is fully on and drops only ~10 mΩ × I
  (≈ 20 mV at 2 A). Power loss is tiny.
- Wrong polarity: the gate sits at +12 V relative to the source, so Q1
  stays off. The body diode is also reverse-biased. No current flows and
  the buck converter is saved.
- Without Q1, a reversed 12 V adapter would destroy `U2` (its VIN rating
  is −0.3 V). `D1` (12 V zener) clamps Vgs so input spikes stay below
  Q1's ±16 V gate limit.

Q1 is optional. You can remove `Q1`, `R1` and `D1` and accept that the
barrel jack must never be plugged into a reversed supply.

### 9.2 Datasheet sources

| Part | Datasheet / source |
|---|---|
| U2 AP64501SP-13 (5 V buck) | [AP64501 datasheet](https://www.diodes.com/assets/Datasheets/AP64501.pdf) · [AP64501SP-EVM user guide (5 V table & BOM)](https://www.diodes.com/assets/Evaluation-Boards/AP64501SP-EVM-User-Guide.pdf) · [product page](https://www.diodes.com/part/view/AP64501) |
| U3 AMS1117-3.3 (3.3 V LDO) | [AMS1117 datasheet (Advanced Monolithic)](http://www.advanced-monolithic.com/pdf/ds1117.pdf) · [alternate UMW datasheet](https://umw-ic.com/static/pdf/71f663f5ded4039c93bc4964839a88b1.pdf) |
| Q1 IPD50P04P4L11ATMA2 (P-FET) | [Infineon datasheet](https://www.infineon.com/assets/row/public/documents/10/49/infineon-ipd50p04p4l-11-datasheet-en.pdf) · [product page](https://www.infineon.com/part/IPD50P04P4L-11) |
| D1 BZT52C12 (12 V zener) | [BZT52Cxx datasheet (Diodes)](https://www.diodes.com/datasheet/download/BZT52Cxx.pdf) |
| L1 SRP1038A-3R3M (3.3 µH) | [Bourns SRP1038A datasheet](https://www.bourns.com/docs/Product-Datasheets/SRP1038A.pdf) |
| F1 T4A fuse + FPG4 holder | [Schurter FPG4 datasheet](https://www.schurter.com/en/datasheet/FPG4) · fuse 0034.3123 (FST time-lag 5×20 mm), search the part number on schurter.com |
| J1 barrel jack | Same Sky PJ-002AH datasheet, search the part number on sameskydevices.com |
| U1 ESP32-DevKitC | [Espressif DevKitC docs](https://docs.espressif.com/projects/esp-idf/en/latest/esp32/hw-reference/esp32/get-started-devkitc.html) |
| WS2812 LED strip | [WS2812B datasheet (Worldsemi)](https://www.world-semi.com/downloads/datasheets/en/ws2812b-v7-1.0.pdf) |
| Ceramic caps (Samsung) | each MPN has a page in the [Samsung MLCC library](https://product.samsungsem.com/mlcc/CL31B106KBHNNN.do), e.g. C1/C2 = CL31B106KBHNNNE |

### 9.3 Where each value comes from

| Ref | Value | Source of the value |
|---|---|---|
| U2 | AP64501SP-13 | 3.8–40 V input, 5 A synchronous buck, 570 kHz. Picked to make 5 V from 12 V with ≥ 4 A peak load. |
| R2, R3 | 52.3 kΩ / 10 kΩ | Feedback divider. Datasheet VFB = 0.8 V → Vout = 0.8 × (1 + 52.3/10) = **4.984 V**. Ratio equals the 5.0 V row (52.3 k / 10 k) in the AP64501 datasheet; the EVM table uses 115 k / 22.1 k for the same 5 V. |
| L1 | 3.3 µH | Ripple formula from the datasheet: ΔIL = Vout·(1 − Vout/Vin)/(L·fsw) = 5·(1 − 5/12)/(3.3 µH·570 kHz) = **1.55 A p-p** (≈ 31 % of 5 A). AP64501 EVM 5 V row uses 3.6 µH (earlier revision 3.3 µH); 3.3 µH is a standard value close to it. Bourns SRP1038A-3R3M: 11 A Irms, 20 A Isat, 11.8 mΩ max DCR → fits 5 A + ripple. |
| C1, C2 | 2× 10 µF 50 V X7R 1206 | Datasheet Figure 1 / Table 1 and EVM BOM: 2× 10 µF 50 V X7R 1206. 50 V rating gives margin on the 12 V (max 40 V) input. |
| C3 | 100 nF | Datasheet pin 1 (BST): “A 100nF capacitor is recommended from BST to SW”. |
| C4 | 10 nF | Datasheet pin 4 (SS): Css = 10 nF, sets soft-start time. |
| R4, C5 | 15.8 kΩ, 2.7 nF | Datasheet Table 1 / Figure 1 COMP network for VOUT = 5.0 V. |
| C6–C8 | 3× 22 µF 25 V X7R 1210 | Datasheet Table 1 / EVM BOM: 3× 22 µF output. 25 V rating instead of the EVM's 16 V for more margin. |
| C9 | 1000 µF 16 V | *Practice choice:* bulk capacitor for servo current pulses. Not required by the U2 datasheet. 16 V is the next standard rating above the 5 V rail. |
| C10 | 10 µF 25 V | AMS1117 datasheet: “An input capacitor is recommended. A 10 μF tantalum on the input is a suitable input bypassing”. |
| C11 | 22 µF 10 V | AMS1117 datasheet stability: “22 μF solid tantalum on the output will ensure stability”. **Note:** the BOM part is ceramic; the datasheet asks for tantalum/electrolytic with ESR < 0.5 Ω. Use a 22 µF tantalum if U3 is kept. |
| C12, C13 | 10 µF + 100 nF | *Practice choice:* local decoupling at U1 pin 19 (EXT_5V), same pattern as the U2 input. The DevKit also has its own caps. |
| R1 | 10 kΩ | Gate pull-down for Q1: at 12 V it sinks 1.2 mA and holds Vgs = −12 V. Any 10 k–100 k works. |
| Q1 | IPD50P04P4L11 | Infineon P-FET, −40 V, −50 A, RDS(on) 10.6 mΩ max at Vgs = −10 V, Vgs max +5/−16 V. Datasheet says “intended for reverse battery protection”. Ratings give large margin over 12 V / 2 A. |
| D1 | BZT52C12 | 12 V zener (Vz 11.4–12.6 V, 500 mW). Clamps Vgs below Q1's 16 V limit. With R1 = 10 kΩ the zener current is ~1.2 mA, power ≈ 14 mW. |
| F1 | T4A 5×20 mm | Simulation gives 1.88 A peak 12 V input current; 4 A time-lag gives about 2× margin and stays below the 5 A adapter rating. |
| J1 | 5.5×2.1 mm barrel jack | Matches the 12 V 5 A adapter plug. |
| U3 | AMS1117-3.3 | 3.3 V, 1 A LDO; dropout ~1.1 V at 0.8 A (datasheet). Input from the 5 V rail; worst case (5 − 3.3) V × 0.5 A = 0.85 W. |
| R5 | 330 Ω | *Practice choice:* WS2812 data-line series resistor, common value in WS2812 designs to reduce ringing and limit fault current. |
| J2, J3, J4 | 2.54 mm 1×3 headers | Standard headers for the WS2812 strip and the two servos. |
