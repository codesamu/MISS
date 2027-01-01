# PSU / Power Distribution Board — Design Plan & Documentation

Project: `pcb/psu/psu.kicad_pro`

Target: 12 V in → 5 V (servos + WS2812 LED strip + ESP32), 2-layer PCB,
hand-solder friendly, EU/Austria sourceable parts. One main switch turns the
board on and off; each 5 V load branch has its own on/off switch. A 3-pin
UART header links the ESP32 to a Raspberry Pi. Five status LEDs show the
state of the rails. A 2×6 debug header exposes rails and signals. No 3.3 V
LDO (only 5 V is used).

> **Rev 5 switch change (current schematic + PCB):** the four 5 A slide switches are replaced by small `EG1218` SPDT slide switches (0.2 A 30 V DC) that control P-MOSFET high-side switches. `SW4` drives `Q2` (`IPD50P04P4L11ATMA2`, TO-252) for `VIN` → `VIN_SW`; `SW1`, `SW2`, `SW3` drive `Q3` (TO-252, `+5V` → `5V_SERVO`), `Q4` and `Q5` (`MMFTP3334K`, SOT-23, `+5V` → `5V_ESP` / `5V_LED`). Each gate has a 100 kΩ pull-up (`R11`–`R14`, 0603) to its source; switch pin 2 = GND, pin 1 = gate, pin 3 = NC. Status LEDs D2–D6 stay directly on their rails. DRC: 0 errors, 0 unconnected (only the two pre-existing library-mismatch notices). `psu_bom.csv` and `psu_bom_mouser.csv` are updated; the §4 table below now lists the rev 5 switch parts too. **Why this design:** see `DESIGN_NOTES_SWITCHES.md` (small switch only switches the MOSFET gate; Q1–Q3 are the large TO-252 part for 12 V / servo current; Q4/Q5 are the small SOT-23 part for ESP32 / LED strip). The switch is E-Switch `EG1218` (Mouser no. `612-EG1218`). The earlier `EG1218A` was dropped because the Mouser BOM tool did not match it by Mouser number or by MPN; `EG1218` has the same footprint and rating, only a shorter actuator.
>
> **Buck change (30 Dec 2026):** `U2` is now `AP64500SP-13` (same SO-8EP, 5 A; the part in the Mouser order). Pin 4 is `RT/CLK`, not `SS`: `C4` is now a 200 kΩ 1 % 0603 resistor (`RC0603FR-10200KL`, designator `C4` kept) from pin 4 to GND → **500 kHz**. Soft start is internal (4 ms). R4 47 kΩ + C5 2.2 nF are the AP64500 compensation for COUT ≈ 1 mF (V3 fixes, dated 1 Jan 2027; before: 15.8 kΩ + 2.7 nF); R2/R3 52.3 kΩ/10 kΩ give the same 4.98 V. `J1` now uses the project footprint `psu_footprints:PJ-002AH_Horizontal` (drawn from the PJ-002AH datasheet). `Q4`/`Q5` = Diotec Semiconductor `MMFTP3334K` (Mouser no. `637-MMFTP3334K`; pinout 1 = G, 2 = S, 3 = D, as on the board).

Status (rev 3 schematic, rev 4 PCB): **schematic, PCB layout, Gerbers and simulation are current.**
`psu.pdf` is the rendered schematic (rev 3). ERC: 0 errors (one
ERC is clean (0 violations; the old U2 library-mismatch warning is gone).
`psu.kicad_pcb` (96 × 64 mm, 2 layers, 4 × M3 mounting holes, DRC: 0 errors,
0 unconnected), `gerbers/` (9 files), `psu_jlcpcb_gerbers.zip` and
`psu_pcb_preview.png` are rev 4 (rev 3 schematic + new layout with all pin
headers at the board edge, see §5). `psu_bom.csv` is the bill of materials
(25 lines, 44 parts). All 42 part footprints have 3D models (see §4).
**Open before ordering:** verify the `J2` pin order (§7). `J1` now uses its own
PJ-002AH footprint (V3 fix). See `REVIEW_TODO.md` for the done fixes and the
open items for a later revision.

---

> **V3 fixes (1 Jan 2027, after the GPT Astra review of `535ae80`):** custom
> `psu_footprints:PJ-002AH_Horizontal` footprint for `J1` (the part in the BOM stays
> Same Sky `PJ-002AH`, Mouser `490-PJ-002AH`); parallel vias on the `+5V` and
> `5V_SERVO` F.Cu↔B.Cu transitions (main +5V 3 vias, Q3 source 3 vias, servo
> output 2 vias, servo bottom 3 vias); buck compensation R4 = 47 kΩ 1 % +
> C5 = 2.2 nF C0G (with the 1000 µF C9; was 15.8 kΩ + 2.7 nF) and a solid GND
> connection for C5.2; `C3`, `R4`, `C5` moved next to `U2`; simulation updated to
> the `AP64500` model (internal 4 ms soft start, MOSFET on-resistances in the
> load path). 1 oz copper (35 µm) is kept; no thicker PCB. `R1`/`R3` are from
> own stock, no BOM change. Done items and the later-revision items 7–10 are in
> `REVIEW_TODO.md`.

## 1. What this board does (decisions in short)

| Item | Decision |
|---|---|
| Input | 12 V DC, 5 A wall adapter, 5.5 × 2.1 mm barrel jack, centre positive (`J1`) |
| Input protection | 4 A time-lag fuse (`F1`) + P-channel MOSFET reverse-polarity protection (`Q1`) with 12 V gate zener (`D1`) |
| 5 V rail | **AP64500 synchronous 5 A buck** (`U2`), 12 V → 5 V, 500 kHz (RT = 200 kΩ at C4), external loop compensation |
| 5 V load budget | 2 servos + WS2812 strip (0.5 A) + ESP32 DevKit → ≈ 4.1 A absolute peak (both servos stalled), 1.9 A typical. The 5 A buck covers this. |
| 12 V input current | ≈ 1.9 A max at 5 V / 4.1 A (90 % eff.). The 4 A fuse and the main switch `SW4` are rated for this current. |
| 3.3 V rail | **Removed in rev 2.** `U3` (AMS1117-3.3), `C10`, `C11` and net `+3V3` were deleted. Only 5 V is used; the ESP32 DevKit makes its own 3.3 V. |
| Switches | Four SPDT **slide** switches (hardware slide switch, same part): `SW4` = main 12 V switch (`VIN` → `VIN_SW`), `SW1` (servos → `5V_SERVO`), `SW2` (ESP32 → `5V_ESP`), `SW3` (LED strip → `5V_LED`). Pin 2 = in, pin 1 = switched out, pin 3 = open (OFF position). Part E-Switch 500SSP1S1M2QEA (silver contacts, 5 A @ 120 V AC or 28 V DC, 2 A @ 250 V AC), footprint `psu_footprints:SW_Slide_SPDT_E-Switch_500SSP1S1M2QEA`. |
| ESP32 | Pre-built DevKit on 2 × 19-pin female headers (`U1`). Powered from `+5V` through **SW2** (`5V_ESP`) via pin 19 (EXT_5V), decoupled by C12/C13. Pin 1 (3V3) stays open. **No second supply.** |
| Servos | Driven by the **ESP32 PWM**: `IO26` (pin 10) → `SERVO1_SIG` → `J3.3`, `IO27` (pin 11) → `SERVO2_SIG` → `J4.3`. Servo 5 V power comes from `+5V` through **SW1** (`5V_SERVO`). |
| LED strip | **WS2812 type, 5 V**, on 3-pin header `J2` (`1 = 5V_LED`, `2 = DI`, `3 = GND`). Data from ESP32 `IO14` (pin 12) through series resistor `R5` (330 Ω). Strip 5 V comes from `+5V` through **SW3** (`5V_LED`). |
| UART link | 3-pin header `J5` (1 = GND, 2 = TX, 3 = RX) to the Raspberry Pi. Wired to ESP32 UART0: `TXD0` (pin 35) → `UART_TX` → J5.2, `RXD0` (pin 34) → `UART_RX` → J5.3. 3.3 V logic on both sides, cross TX/RX. |
| Servo bulk cap | `C9` = 1000 µF / 16 V low-ESR electrolytic at the servo headers. It stays on the unswitched `+5V` rail, so SW1 does not charge it. |
| Status LEDs | Five green 0805 LEDs (`D2`–`D6`) with 0805 series resistors (`R6`–`R10`): 12 V in (`VIN`, before `SW4`), 5 V (`+5V`), WS strip (`5V_LED`), servos (`5V_SERVO`, one LED for both), ESP32 (`5V_ESP`). About 2 mA each. **See §3.9 and §7.** |
| Debug header | `J6` 2×6 pin header (2.54 mm) for probing and add-on wires: GND, `+5V`, `VIN`, `VIN_SW`, `5V_SERVO`, `5V_ESP`, `5V_LED`, `GND`, `SERVO1_SIG`, `SERVO2_SIG`, `UART_TX`, `UART_RX`. **See §3.10.** |
| User parts reused | 10 kΩ 0805: `R1`. (The 1N4148 parts are not used in this revision.) |

### Parts removed to keep it simple
- `Q2`, `R5`, `R6`-as-100R, `D2`, `D3`, `J3` (old low-side MOSFET LED
  switch + flyback + supply-select jumper) — removed. The LED strip is
  now driven directly with a data line.
- `J6`, `R7`, `R8`, `D4`, `D5` (old external servo PWM input) — removed.
  The ESP32 drives the servos directly.
- `D6` (optional TVS), `C6` (optional COMP cap), `J8` (extra 5 V header)
  — removed.
- `U3` (AMS1117-3.3), `C10`, `C11` and `+3V3` — 3.3 V LDO removed in rev 2
  (only 5 V is used).

---

## 2. Block diagram

```
12V 5A --> J1 barrel --> F1 T4A --> Q1 P-FET rev.prot. --> VIN (12V)
                                                              |
                                                         SW4 (main switch)
                                                              |
                                                            VIN_SW
                                                              |
                   U2 AP64500 buck 12V->5V (5A, RT=200k, 500kHz), L1 3.3uH,
                   C6..C8 3x22uF, C9 1000uF (bulk, on +5V)
                                 |
                                +5V
                  +--------------+--------------+
                  |              |              |
                 SW1            SW2            SW3
                  |              |              |
              5V_SERVO        5V_ESP        5V_LED
                  |              |              |
           J3/J4 servo      C12/C13         J2 WS2812 strip
           headers          U1 ESP32        1 = 5V_LED
           SIG <- U1        pin 19 <- 5V_ESP 2 = DI <- R5 <- U1 IO14
           IO26/IO27        (EXT_5V)        3 = GND

UART to Raspberry Pi (3.3 V logic, cross TX/RX):
J5.1 = GND, J5.2 = TX (U1.35 TXD0), J5.3 = RX (U1.34 RXD0)

Debug header J6 (2x6):
1 GND, 2 +5V, 3 VIN, 4 VIN_SW, 5 5V_SERVO, 6 5V_ESP,
7 5V_LED, 8 GND, 9 SERVO1_SIG, 10 SERVO2_SIG, 11 UART_TX, 12 UART_RX

Status LEDs (green 0805, about 2 mA each; LED on = rail has power):
D2 12V -> VIN (after F1+Q1, before SW4)   D3 5V -> +5V (buck output)
D4 WS -> 5V_LED   D5 SERVO -> 5V_SERVO   D6 ESP32 -> 5V_ESP
```

Schematic text blocks (1–9):
1. 12V input + protection + main switch (`SW4`)
2. 5V buck (AP64500)
3. Switches (`SW4` main, `SW1` servos, `SW2` ESP32, `SW3` LED strip)
4. ESP32 DevKit (`U1`, powered from `5V_ESP` at pin 19)
5. Servo outputs (ESP32 PWM on `IO26` / `IO27`, power via `SW1`)
6. WS2812 LED strip (ESP32 data on `IO14`, pin 12, power via `SW3`)
7. UART to Raspberry Pi (`J5`)
8. Status LEDs (`D2`–`D6` with `R6`–`R10`, block title "STATUS LEDS")
9. Debug header (`J6`, 2×6)

---

## 3. Complete netlist (pin-to-pin)

### 3.1 Input, fuse, reverse-polarity protection

| Net | Pin A | Pin B | Notes |
|---|---|---|---|
| `RAW_12V` | J1.1 (centre pin) | F1.1 | Barrel jack pin 1 = centre positive |
| `VIN_F` | F1.2 | Q1.2 (Drain) | Fused, unprotected 12 V |
| `VIN` | Q1.3 (Source) | D1.1 (cathode, band), D2.2, SW4.2 | Protected 12 V rail; Q1 source; D2 = 12 V status LED; SW4 pin 2 = VIN in |
| `VIN_SW` | SW4.1 | C1.1, C2.1, U2.2 (VIN), U2.3 (EN) | Switched 12 V from the main switch to the buck (input caps, VIN, EN) |
| `GND` | R1.1 (10 kΩ) | GND | Gate pull-down: turns Q1 ON when input is positive (Vgs = -12 V) |
| `Q1_GATE` | Q1.1 (Gate) | R1.2 | Other end of gate pull-down |
| `Q1_GATE` | Q1.1 | D1.2 (anode) | 12 V zener clamps Vgs (Q1 max ±16 V); cathode to VIN/source |
| `VIN_SW` | SW4.1 | C1.1, C2.1 | Buck input caps |
| `VIN_SW` | C1.1, C2.1 | U2.2 (VIN) | — |
| `VIN_SW` | U2.2 | U2.3 (EN) | Enable tied high |
| `GND` | J1.2, J1.3 | GND | Sleeve + switch tied to ground |
| `GND` | C1.2, C2.2 | GND | Buck input cap return |

### 3.2 5 V buck converter (U2 = AP64500SP-13, SO-8EP)

U2 pinout: 1 BST, 2 VIN, 3 EN, 4 RT/CLK, 5 FB, 6 COMP, 7 GND, 8 SW,
9 exposed pad (EP).

| Net | Pin A | Pin B | Notes |
|---|---|---|---|
| `BST` | U2.1 (BST) | C3.1 (100 nF) | Bootstrap cap |
| `SW` | U2.8 (SW) | C3.2 (100 nF) | Other end of bootstrap cap |
| `SW` | U2.8 | L1.1 | Switching node → inductor |
| `+5V` | L1.2 | C6.1, C7.1, C8.1 | Output caps |
| `RT` | U2.4 (RT/CLK) | C4.1 (200 kΩ) | RT resistor sets 500 kHz; C4.2 = GND |
| `FB` | U2.5 (FB) | R2.2 (52.3 kΩ) | Feedback node |
| `FB` | U2.5 (FB) | R3.1 (10 kΩ) | Feedback node |
| `+5V` | R2.1 | — | 52.3 k top resistor to FB |
| `GND` | R3.2 | GND | 10 k bottom resistor |
| `COMP` | U2.6 (COMP) | R4.1 (47 kΩ) | Compensation |
| `COMP_RC` | R4.2 | C5.1 (2.2 nF) | Series RC |
| `GND` | C5.2 | GND | — |
| `GND` | U2.7, U2.9 (EP) | GND | Exposed pad to GND plane via thermal vias |

**Output voltage check:** Vfb = 0.8 V, Vout = 0.8 × (1 + 52.3/10) =
**4.98 V**.

**Inductor ripple:** ΔI_L = 5 × (12−5) / (12 × 3.3 µH × 500 kHz) =
**1.77 A peak-to-peak**. With 4 A load, I_peak ≈ 4.9 A (< 5 A limit).

### 3.3 Main switch and 5 V distribution (SW4, SW1–SW3)

> **Rev 5 update:** the text and table in this §3.3 describe the rev 4
> switch-only wiring. On the current board `SW4` pulls `Q2` (`/MAIN_GATE`) to
> GND, and `SW1`–`SW3` pull `Q3`–`Q5` (`/SERVO_GATE`, `/ESP_GATE`, `/LED_GATE`)
> to GND; the MOSFETs sit between the rails shown below. See the Rev 5 note at
> the top and `DESIGN_NOTES_SWITCHES.md`.

`U3` (AMS1117-3.3), `C10`, `C11` and net `+3V3` were removed in rev 2. Only
5 V is used.

All four switches are the same SPDT slide switch (`Switch:SW_SPDT`): pin 2 =
common (in), pin 1 = switched out, pin 3 = open (the other slide position =
OFF, no connect). `SW4` switches the whole 12 V supply to the buck; `SW1`,
`SW2` and `SW3` switch the 5 V load branches.

| Net | Pin A | Pin B | Notes |
|---|---|---|---|
| `VIN` | Q1.3, D1.1, D2.2, SW4.2 | — | Protected 12 V input; `SW4` pin 2 = in |
| `VIN_SW` | SW4.1 | C1.1, C2.1, U2.2, U2.3 | Switched 12 V to the buck (VIN + EN) |
| `+5V` | L1.2, C6.1, C7.1, C8.1 | C9.1 (+), R2.1, SW1.2, SW2.2, SW3.2, D3.2 | 5 V rail from the buck; C9 stays directly on +5V; D3 is the 5 V status LED |
| `5V_SERVO` | SW1.1 | J3.2, J4.2, D5.2 | Switched servo supply; D5 is the servo status LED (both servos) |
| `5V_ESP` | SW2.1 | C12.1, C13.1, U1.19, D6.2 | Switched ESP32 supply; D6 is the ESP32 status LED |
| `5V_LED` | SW3.1 | J2.1, D4.2 | Switched LED strip supply; D4 is the WS strip status LED |
| `GND` | C9.2 (−) | GND | Bulk cap return |

Note: `C9` (1000 µF) is on the unswitched `+5V` rail next to J3/J4. Closing
`SW1` therefore does not charge `C9`, so there is no inrush through the switch.
`C1`/`C2` sit behind `SW4` on `VIN_SW`; `SW4` carries the full input current
(about 1.75 A peak in the simulation), well inside its 5 A rating.
`U1.19` (EXT_5V) is a power input behind the passive switch `SW2`, so a
`PWR_FLAG` (`#FLG04`) is placed on `5V_ESP` for ERC. `VIN_SW` has its own
`PWR_FLAG` (`#FLG02`), because `SW4` separates it from `VIN`.

### 3.4 ESP32 DevKit (U1, existing symbol)

| Net | Pin A | Pin B | Notes |
|---|---|---|---|
| `5V_ESP` | U1.19 (EXT_5V) | C12.1 (10 µF), C13.1 (100 nF) | DevKit power input, fed from `+5V` via SW2 (its own onboard LDO makes 3.3 V) |
| `GND` | U1.14 (GND1), U1.32 (GND2), U1.38 (GND3) | GND | All three ground pins |
| `GND` | C12.2, C13.2 | GND | Decoupling |
| `LED_DATA` | U1.12 (IO14) | R5.1 (330 Ω) | WS2812 data out |
| `SERVO1_SIG` | U1.10 (IO26) | J3.3 | Servo 1 PWM (3.3 V logic) |
| `SERVO2_SIG` | U1.11 (IO27) | J4.3 | Servo 2 PWM (3.3 V logic) |
| `UART_TX` | U1.35 (TXD0) | J5.2 | UART0 TX → Raspberry Pi RX (GPIO15, pin 10) |
| `UART_RX` | U1.34 (RXD0) | J5.3 | UART0 RX ← Raspberry Pi TX (GPIO14, pin 8) |
| — | U1.1 (3V3) | **leave open** | Do not connect: DevKit already regulates 3.3 V |
| — | U1.2 (EN) and strapping pins | **leave open** | — |

### 3.5 WS2812 LED strip header (J2, 1×3)

| Net | Pin A | Pin B | Notes |
|---|---|---|---|
| `LED_DATA` | R5.1 (330 Ω) | U1.12 (IO14) | ESP32 data out |
| `LED_DI` | R5.2 | J2.2 (DI) | Data into strip (series resistor protects/limits ringing) |
| `5V_LED` | J2.1 | SW3.1 | Strip power through SW3 (counts in the 5 V budget) |
| `GND` | J2.3 | GND | Strip ground |

| J2 pin | Function |
|---|---|
| 1 | 5V_LED (switched +5V) |
| 2 | DI (data in) |
| 3 | GND |

> The ESP32 drives WS2812 DI with 3.3 V logic. This usually works on a
> short wire. If the strip flickers or shows wrong colours, add a 5 V
> level shifter (e.g. 74HCT125/74AHCT125) on the data line later.

### 3.6 Servo headers (driven by ESP32)

| Net | Pin A | Pin B | Notes |
|---|---|---|---|
| `GND` | J3.1, J4.1 | GND | Servo GND |
| `5V_SERVO` | J3.2, J4.2 | SW1.1 | Servo power through SW1 (C9 bulk cap is on the +5V side) |
| `SERVO1_SIG` | J3.3 | U1.10 (IO26) | ESP32 PWM 1 → servo 1 |
| `SERVO2_SIG` | J4.3 | U1.11 (IO27) | ESP32 PWM 2 → servo 2 |

> Servo header pin order is GND / +5V / SIG (brown/red/orange or
> black/red/white). Verify against your servo's connector.

### 3.7 UART header for Raspberry Pi (J5, 1×3)

| Net | Pin A | Pin B | Notes |
|---|---|---|---|
| `GND` | J5.1 | GND | Common ground with the Pi |
| `UART_TX` | J5.2 | U1.35 (TXD0) | ESP32 TX → Pi RX (Pi GPIO15, physical pin 10) |
| `UART_RX` | J5.3 | U1.34 (RXD0) | ESP32 RX ← Pi TX (Pi GPIO14, physical pin 8) |

| J5 pin | Function |
|---|---|
| 1 | GND |
| 2 | TX (ESP32 TXD0) |
| 3 | RX (ESP32 RXD0) |

Both sides use 3.3 V logic, so no level shifter is needed. Connect TX to RX
and RX to TX (crossed). J5 carries no power: never connect the Pi's 3.3 V or
5 V pins to J5.

### 3.8 Full GND list
J1.2, J1.3, R1.1, C1.2, C2.2, U2.7, U2.9, C4.2, R3.2, C5.2, C6.2, C7.2,
C8.2, C9.2, U1.14, U1.32, U1.38, J5.1, J6.1, J6.8, C12.2, C13.2, J3.1,
J4.1, J2.3, R6.2, R7.2, R8.2, R9.2, R10.2.

### 3.9 Status LEDs (`D2`–`D6`, `R6`–`R10`)

Five green 0805 LEDs show whether a rail has power. Each LED has its own
series resistor: anode to the rail, cathode to the resistor, resistor to
GND. The LED is on when its rail has voltage.

- `D2` is on `VIN`, after `F1` and `Q1` and **before** `SW4`. It lights when
  the board gets 12 V with the correct polarity (fuse OK, reverse protection
  OK), also when the main switch is off.
- `D3` is on `+5V`, directly at the buck output. It lights when `SW4` is on
  and the buck runs (no switch in front).
- `D4`, `D5`, `D6` are after the load switches, so they also show the switch
  state. `D5` is the only servo LED: both servos share `5V_SERVO`, so the
  LED shows the servo supply in general, not one single servo.

| Ref | Value | Rail (anode, pin 2) | Resistor | Current | Shows |
|---|---|---|---|---|---|
| `D2` | 12V | `VIN` | `R6` 4.7 kΩ | 2.1 mA | 12 V reaches the board (fuse + polarity OK, before SW4) |
| `D3` | 5V | `+5V` | `R7` 1.5 kΩ | 1.9 mA | 5 V buck output is present |
| `D4` | WS | `5V_LED` | `R8` 1.5 kΩ | 1.9 mA | `SW3` on, strip has 5 V |
| `D5` | SERVO | `5V_SERVO` | `R9` 1.5 kΩ | 1.8 mA | `SW1` on, both servos have 5 V |
| `D6` | ESP32 | `5V_ESP` | `R10` 1.5 kΩ | 1.9 mA | `SW2` on, ESP32 has 5 V |

Nodes: `Dx.2` (anode) = rail; `Dx.1` (cathode) = `Rx.1`, net
`Net-(D2-K)` … `Net-(D6-K)`; `Rx.2` = `GND`.

Current: I = (Vrail − Vf) / R, with Vf ≈ 2.1 V for a green LED.
12 V: (12 − 2.1) / 4.7 kΩ = 2.1 mA. 5 V: (5 − 2.1) / 1.5 kΩ = 1.9 mA.
Resistor power: 21 mW (12 V) and 6 mW (5 V); 0805 is rated 125 mW.
The LEDs add about 7.5 mA to the 5 V rail and 2 mA to VIN.

### 3.10 Debug header (`J6`, 2×6, 2.54 mm)

`J6` is a 2×6 pin header for probes and add-on wires. Every pin is a label
on the net of the same name; nothing else changes. It is in block 9 (bottom
of block 1 on the schematic).

| Pin | Net | Pin | Net |
|---|---|---|---|
| 1 | `GND` | 2 | `+5V` |
| 3 | `VIN` | 4 | `VIN_SW` |
| 5 | `5V_SERVO` | 6 | `5V_ESP` |
| 7 | `5V_LED` | 8 | `GND` |
| 9 | `SERVO1_SIG` | 10 | `SERVO2_SIG` |
| 11 | `UART_TX` | 12 | `UART_RX` |

Pin 1 is square on the footprint. `J6` pins 1 and 8 are the ground return for
probes; pin 2 (`+5V`) is the only supply pin that is always on when the buck
runs. `VIN` is live whenever 12 V is connected; `VIN_SW` only with `SW4` on.
Do not draw power for big loads from `J6`: it is for signals and small
loads only (header pins, about 3 A each, but the traces are thin).

---

## 4. Bill of Materials (EU sourceable) and footprints

All parts are standard EU-stocked items (Reichelt, Mouser EU, DigiKey EU,
TME, RS/Farnell). Verify live stock at order time. Footprints are already
assigned in `psu.kicad_sch`.

| Designator | Value | Footprint (KiCad) | Qty | MPN | EU supplier |
|---|---|---|---|---|---|
| U1 | ESP32-DevKitC 38-pin | `psu_footprints:ESP32-DevKitC_38Pin` (custom, see below) | 1 | existing user module | — |
| U2 | AP64500SP-13 | `Package_SO:SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.3mm_ThermalVias` | 1 | Diodes Incorporated AP64500SP-13 | Mouser EU, DigiKey |
| Q1, Q2, Q3 | IPD50P04P4L11ATMA2 | `Package_TO_SOT_SMD:TO-252-3_TabPin2` | 3 | Infineon IPD50P04P4L11ATMA2 | Mouser EU, DigiKey, RS |
| Q4, Q5 | MMFTP3334K | `Package_TO_SOT_SMD:SOT-23` | 2 | Diotec Semiconductor MMFTP3334K (Mouser no. 637-MMFTP3334K; pinout 1 = G, 2 = S, 3 = D) | Mouser EU, DigiKey |
| D1 | BZT52C12 (12 V zener) | `Diode_SMD:D_SOD-123` | 1 | Diodes BZT52C12-7-F | Mouser EU, DigiKey |
| L1 | SRP1038A-3R3M (3.3 µH) | `Inductor_SMD:L_Bourns_SRP1038C_10.0x10.0mm` | 1 | Bourns SRP1038A-3R3M | Mouser EU, DigiKey |
| F1 | 4 A time-lag SMD fuse 1206 (32 V DC) | `Fuse:Fuse_1206_3216Metric` | 1 | Polytronics SMFS1206P400 | Reichelt |
| J1 | DC barrel jack 5.5×2.1 | `psu_footprints:PJ-002AH_Horizontal` (custom, see notes) | 1 | Same Sky PJ-002AH (Mouser 490-PJ-002AH) | Mouser EU, DigiKey |
| J2 | WS2812 strip (5V/DI/GND) | `Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical` | 1 | generic 1×3 header | Reichelt, Mouser EU |
| J3, J4 | servo GND/+5V/SIG | `Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical` | 2 | generic 1×3 header | Reichelt, Mouser EU |
| J5 | UART GND/TX/RX | `Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical` | 1 | generic 1×3 header | Reichelt, Mouser EU |
| J6 | Debug header GND/+5V/VIN/… | `Connector_PinHeader_2.54mm:PinHeader_2x06_P2.54mm_Vertical` | 1 | generic 2×6 header | Reichelt, Mouser EU |
| SW1, SW2, SW3, SW4 | gate switch for Q3 / Q4 / Q5 / Q2 | `psu_footprints:SW_Slide_SPDT_E-Switch_EG1218` (custom) | 4 | E-Switch EG1218 (SPDT slide, 0.2 A 30 V DC; Mouser no. 612-EG1218) | Mouser EU |
| R11–R14 | 100 kΩ 1 % | `Resistor_SMD:R_0603_1608Metric` | 4 | Yageo RC0603FR-07100KL | Mouser EU |
| R1 | 10 kΩ | `Resistor_SMD:R_0805_2012Metric` | 1 | Yageo RC0805FR-0710KL | Reichelt, Mouser EU |
| R2 | 52.3 kΩ 1 % | `Resistor_SMD:R_0805_2012Metric` | 1 | Yageo RC0805FR-0752K3L | Mouser EU, DigiKey |
| R3 | 10 kΩ 1 % | `Resistor_SMD:R_0805_2012Metric` | 1 | Yageo RC0805FR-0710KL | Mouser EU, DigiKey |
| R4 | 47 kΩ 1 % | `Resistor_SMD:R_0805_2012Metric` | 1 | Yageo RC0805FR-0747KL | Mouser EU, DigiKey |
| R5 | 330 Ω | `Resistor_SMD:R_0805_2012Metric` | 1 | Yageo RC0805FR-07330RL | Mouser EU, DigiKey |
| R6 | 4.7 kΩ | `Resistor_SMD:R_0805_2012Metric` | 1 | Yageo RC0805FR-074K7L | Reichelt, Mouser EU |
| R7–R10 | 1.5 kΩ | `Resistor_SMD:R_0805_2012Metric` | 4 | Yageo RC0805FR-071K5L | Reichelt, Mouser EU |
| D2–D6 | Green LED 0805 (status LEDs, §3.9) | `LED_SMD:LED_0805_2012Metric` | 5 | Kingbright KP-2012SGC (alt. Würth 150080GS75000, Lite-On LTST-C170KGKT, JLCPCB basic KT-0805G) | Reichelt, Mouser EU, JLCPCB |
| C1, C2 | 10 µF 50 V X7R | `Capacitor_SMD:C_1206_3216Metric` | 2 | Samsung CL31B106KBHNNNE | Mouser EU, DigiKey |
| C3, C13 | 100 nF 50 V X7R | `Capacitor_SMD:C_0603_1608Metric` | 2 | Kemet C0603C104K5RACTU | Reichelt, Mouser EU |
| C4 | 200 kΩ 1 % 0603 (RT resistor) | `Resistor_SMD:R_0603_1608Metric` | 1 | Yageo RC0603FR-10200KL | Mouser EU, DigiKey |
| C5 | 2.2 nF 50 V C0G | `Capacitor_SMD:C_0603_1608Metric` | 1 | Murata GRM1885C1H222JA01D | Mouser EU, DigiKey |
| C6, C7, C8 | 22 µF 25 V X7R | `Capacitor_SMD:C_1210_3225Metric` | 3 | Samsung CL32B226KAJNNNE | Mouser EU, DigiKey |
| C9 | 1000 µF 16 V | `Capacitor_THT:CP_Radial_D10.0mm_P5.00mm` | 1 | Panasonic EEU-FR1C102 | Mouser EU, Reichelt |
| C12 | 10 µF 25 V X7R | `Capacitor_SMD:C_0805_2012Metric` | 1 | Samsung CL21B106KAFNNNE | Mouser EU, DigiKey |
| H1, H2 | 1×19 female header | `PinSocket_1x19_P2.54mm_Vertical` (2 pieces) | 2 | generic | Reichelt, Mouser EU |

Notes:
- **Rev 2 removals:** `U3` (AMS1117-3.3), `C10` and `C11` were removed with
  the 3.3 V rail. The earlier 3.3 V output header `J7` was already removed.
- **Rev 2 additions:** load switches `SW1`–`SW3`, UART header `J5`, and
  status LEDs `D2`–`D7` with resistors `R6`–`R11` (all 0805 SMD, cheap).
- **Rev 3 changes:** `SW1`–`SW3` changed from small slide switches to rated
  toggle switches (E-Switch 100SP1T2B4M7QE), new main switch `SW4` in the
  12 V path (`VIN` → `VIN_SW`), debug header `J6` added, `D6`/`R10` (servo 2
  LED) removed and `D7`/`R11` renumbered to `D6`/`R10` (five status LEDs).
- **Rev 4 switch update:** the four switches are now **slide** switches
  (E-Switch 500SSP1S1M2QEA, 5 A @ 120 V AC / 28 V DC, silver contacts; the
  gold-contact `500SSP1S1M2REA` is only 0.4 VA and must not be used).
  `SW1`–`SW4` keep their position and orientation; only the footprint and
  its 3D model changed.
- **Switch footprint:** `psu_footprints/SW_Slide_SPDT_E-Switch_500SSP1S1M2QEA.kicad_mod`
  is a project-local footprint taken from the E-Switch drawing T511008 rev E
  for `500SSP1S1M2QEA`: 3 THT pads in a row at 4.7 mm pitch (9.4 mm outer
  span, drawing holes Ø1.85 mm; footprint drill 1.9 mm, pad 2.8 mm),
  pads 1–2–3 (2 = common), body 12.7 × 6.6 mm, actuator (knob) 5.08 × 3.86
  mm, 5.08 mm high, 2.16 mm travel, pin 1 mark on the left edge. The pad
  centres are the same as the old toggle footprint, so the routing stayed.
  The larger pads touch the old `+5V` bus track above `SW1`/`SW3`, so that
  track and its two stubs moved 0.74 mm up (y 55.54 → 54.8 mm) and the
  copper pours were refilled. DRC is clean (0 errors, 0 unconnected).
- **U1 footprint:** `psu_footprints.pretty/ESP32-DevKitC_38Pin.kicad_mod`
  has two rows of 19 THT pads (2.54 mm pitch, **row spacing 25.4 mm**,
  1.53 mm pads, 1.02 mm drill, pin 1 square top-left, pin 38 top-right,
  pin 1/19 left, pin 20/38 right). It was corrected in rev 3 to the exact
  geometry of the old, known-good ESP32 board footprint
  (`pcb/esp32/esp32/lib/MODULE_ESP32-DEVKITC.kicad_mod`); the rev 1/2 PSU
  footprint had only 22.86 mm row spacing and was wrong. The module antenna
  end overhangs the top board edge and sits over a copper-free keep-out.
  Solder the two 1×19 female headers into these pads.
- **J1 footprint (V3 fix, 1 Jan 2027):** `psu_footprints.pretty/PJ-002AH_Horizontal.kicad_mod`
  is drawn from the Same Sky PJ-002AH datasheet Recommended PCB Layout (top
  view), so the part that is ordered (Mouser 490-PJ-002AH) matches the board.
  Origin at the centre of the front face, body 9.0 × 14.4 mm, placed at
  (13, 0): pin 1 centre pin slot 3.5 × 1.0 mm in a 4.3 × 1.8 mm pad at
  (13, 13.7) = `RAW_12V`; pin 2 slot 3.0 × 1.0 mm in a 3.8 × 1.8 mm pad at
  (13, 7.7) = `GND`; pin 3 slot 1.0 × 3.0 mm (vertical) in a 1.8 × 3.8 mm
  pad at (8.3, 10.7) = `GND`. `RAW_12V` runs F.Cu 1.2 mm from J1.1
  (13, 13.7) to F1.1 (23.1, 4.5). The 3D body is the official Same Sky
  PJ-002AH STEP model (`3dmodels/Same_Sky_PJ-002AH.step`, offset (0, 0, 6.5),
  rotate (270, 0, 270)); it matches this footprint: body 9.0 × 11.0 × 14.4 mm,
  barrel axis 6.5 mm above the PCB, three pins in the three slots.
- `psu_custom.kicad_sym` contains the AP64500 symbol (used) and the AP64501 symbol; `psu_custom` and
  `psu_footprints` are registered in the project `sym-lib-table` and
  `fp-lib-table`.

**BOM file:** `psu_bom.csv` (in `pcb/psu/`) lists every part by reference
with quantity, description, footprint, MPN, manufacturer and EU supplier.
It follows the table above: 25 lines, 44 parts (42 schematic parts plus the
two 1×19 female headers H1/H2 for U1). The simulation source `Vin1` is
marked `in_bom no` and is not in the BOM, the Gerbers or the board.
Mounting holes (`MH1`–`MH4`) are PCB features, not BOM parts.

**3D models (rev 4):** all 42 part footprints in `psu.kicad_pcb` have a 3D
model; 38 use the KiCad stock libraries and 4 use the closest available stock
model:
- `U1`, `J1` and `SW1`–`SW4`: project-local STEP models in `pcb/psu/3dmodels/`,
  referenced as `${KIPRJMOD}/3dmodels/…`. `ESP32-DEVKITC.step` is a real
  board model downloaded from GitHub (repo `dong-higenis/HS-ESP32-DevkitC-V4-USB-C`,
  `hardware/hg_esp32_devkit_v4_V1.step`, an Onshape AP242 export, 21 MB,
  no licence file in the repo): 38-pin ESP32-DevKitC V4 shape, 28 × 54.25 mm
  blue PCB with ESP32 module and shield can, PCB antenna, 2 × 19 header
  holes at 2.54 mm pitch and 25.4 mm row spacing, USB-C socket, EN/BOOT
  buttons, USB-UART chip, regulator, LEDs and passives. It is the USB-C
  clone variant (the classic DevKitC V4 has micro-USB), so the USB socket
  differs from the official board. It is aligned to the `U1` pads with
  offset (−14, −23.3, 0) mm.
  `SW_Slide_SPDT_E-Switch_EG1218.step` is a simple project drawing of the
  rev 5 slide switch (from the E-Switch EG1218 drawing P040040): black
  plastic body 11.6 × 4.0 × 5.4 mm (bottom lip 4.2 mm wide), black slide
  knob 2.0 × 2.0 × 2.0 mm (top at 7.4 mm above the board, 2.5 mm travel,
  drawn at the pin-1 end) and three pins 0.6 × 0.5 mm at 2.5 mm pitch,
  4.7 mm long. Check the real part height before you design the case.
  `SW_Slide_SPDT_E-Switch_500SSP1S1M2QEA.step` is the old rev 4 switch
  model (grey steel body 12.7 × 6.6 × 7.85 mm, red base, black slide knob
  5.08 × 3.86 mm, three pins at 4.7 mm pitch); it is no longer used.
- `L1` → `L_Bourns_SRP1050WA.step` (11 × 10 × 5.1 mm instead of 10 × 10 × 3.8 mm).
- `F1` → no 3D model (SMD 1206 fuse; body 3.2 × 1.6 × 1.1 mm on the
  stock footprint).
- `J1` → `Same_Sky_PJ-002AH.step`, the official Same Sky 3D model for the
  ordered part (from the PJ-002AH 3D model page, STEP AP214). Offset
  (0, 0, 6.5), rotate (270, 0, 270) (footprint origin at the front-face
  centre, placed at (13, 0)): the round barrel opening faces the top board
  edge and the three pins land in the three pads. The footprint is
  `psu_footprints:PJ-002AH_Horizontal`.
- `U2` → `SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.81mm.step` (same 3.9 × 4.9 mm
  body; exposed pad 3.81 mm instead of 3.3 mm).
- The four mounting holes have no 3D model (they are holes, not parts).

`psu_pcb_preview.png` is the KiCad 3D render of the board with these models.

---

## 5. PCB layout & routing checklist

> **Rev 4 layout (done, `psu.kicad_pcb` rev 4):** same schematic and board
> size (96 × 64 mm, 2 layers). Changes against rev 3: all pin headers sit
> at the board edge, the ESP32 moved left to free the right edge, the two
> power switches `SW2`/`SW4` moved to the left edge, and four M3 mounting
> holes were added.
> - Corners: 4 × `MountingHole_3.2mm_M3` (3.2 mm non-plated hole, no
>   copper, board-only footprints `MH1`–`MH4`, not in the schematic) at
>   (4, 4), (92, 4), (4, 60), (92, 60) mm; each screw head has 6.4 mm clear
>   around it.
> - Top-left: `J1` → `F1` → `Q1` → buck (`U2`, `C1`/`C2`, `C3`, `C4`, `L1`,
>   `C6`–`C8`, `R2`–`R4`, `C5`) in the top-left quadrant; `D1`/`R1` next to
>   the switch node; `D2` + `R6` at the top edge.
> - Left edge: slide switches `SW4` (MAIN) and `SW2` (ESP32), vertical, with
>   names `MAIN` and `ESP32`. Bottom edge, left: `SW3` (LED) and `SW1`
>   (SERVO) with names below them.
> - Bottom edge, from left to right: `C9` (4.9 mm from `J3`), `J3` (SERVO1),
>   `J4` (SERVO2), `R5`, `J2` (WS2812). All three headers lie along the
>   bottom edge (pins at y 61.5 mm, 1.65 mm from the edge) with readable
>   pin names above (`GND 5V SIG`, `5V_LED DI GND`) and a name label
>   (`SERVO1`, `SERVO2`, `WS2812`).
> - Right edge: `J5` (UART, pins at x 93.2 mm) with readable pin names
>   `GND`, `TX`, `RX` to its left.
> - Right: `U1` (ESP32) at x 74 mm, antenna over the top edge with a
>   copper-free keep-out (x 64–84 mm, y 0–3.6 mm, both layers).
> - Middle: `J6` (debug, 2×6) at (54.5, 27) mm, vertical, with a readable
>   pin table on the silkscreen to its left, one line per pin pair:
>   `1 GND 2 +5V`, `3 VIN 4 VIN_SW`, `5 5V_SERVO 6 5V_ESP`, `7 5V_LED 8 GND`,
>   `9 SERVO1 10 SERVO2`, `11 TX 12 RX`.
> - Status LEDs `D3`–`D6` + `R7`–`R10` in a row above the bottom switches;
>   `C12`/`C13` next to `U1` pin 19 (about 4 mm).
> - Routing was done with Freerouting and checked in KiCad. DRC: 0 errors,
>   0 unconnected (only the two library-mismatch notices in §7).

### 5.1 Board stack and ground
- [x] 2 layers, 1 oz (35 µm) copper, 1.6 mm. Top = components + power;
      Bottom = continuous GND plane.
- [x] Keep bottom layer as an unbroken GND pour under U2/L1.
- [x] Add top GND pour (both pours connect through the THT pads; no extra
      stitching vias were added).
- [x] Thermal vias under U2's exposed pad (the chosen footprint already
      has thermal vias; keep them).

### 5.2 Buck converter
- [x] Place C1/C2 → U2 → L1 → C6/C7/C8 in one tight cluster (rev 4: cluster
      at the top-left, x 10–52 mm, y 15–35 mm).
- [ ] C1/C2 within 3–5 mm of U2 VIN (pin 2) and GND.
- [ ] SW node U2.8 → L1.1: short, wide (1.5–2.0 mm), small copper area.
- [ ] FB trace from +5V side of C6..C8, away from SW/L1, R2/R3 at U2 pin 5.
- [ ] R4/C5 directly at U2 pin 6; C3 across pins 1 and 8; C4 at pin 4.
- [ ] Keep L1 and SW copper ≥ 20 mm from ESP32 antenna.
- [ ] U2 exposed pad to GND plane with thermal vias.

### 5.3 Trace widths (1 oz copper) — values used in rev 3
Net classes in `psu.kicad_pro`: Default 0.3 mm (clearance 0.2 mm, via
0.6/0.3 mm); Power12 1.2 mm; Power5 1.5 mm; PowerAux 0.8 mm (all with
0.25 mm clearance, via 0.8/0.4 mm).

| Net / path | Current | Rev 3 width | Net class |
|---|---|---|---|
| `RAW_12V` (J1 → F1) | ≤ 2.0 A | 1.2 mm | Power12 |
| `VIN_F` (F1 → Q1) | ≤ 2.0 A | 1.2 mm | Power12 |
| `VIN` (Q1 → D2, SW4, J6) | ≤ 2.0 A | 1.2 mm | Power12 |
| `SW` (U2.8 → L1.1) | 4 A pulses | 1.2 mm | Power12 |
| `VIN_SW` (SW4 → C1/C2 → U2) | ≤ 2.0 A | 1.5 mm (one 0.6 mm neck at U2) | Power5 |
| `+5V` (L1 → C6–C8 → C9 → SW1–SW3) | 3.8 A peak, 1.9 A nominal | 1.5 mm + F.Cu pour | Power5 |
| `5V_SERVO` (SW1 → J3/J4, D5) | 2–3 A peak | 1.5 mm | Power5 |
| `5V_ESP` (SW2 → C12/C13 → U1.19) | ≤ 0.5 A | 0.8 mm | PowerAux |
| `5V_LED` (SW3 → J2.1, D4) | ≤ 0.6 A | 0.8 mm | PowerAux |
| Buck control (`BST`, `FB`, `COMP`, `RT`, `COMP_RC`) | mA | 0.3 mm | Default |
| WS2812 DI, servo signals, UART | mA | 0.3 mm | Default |
| Status LED branches (rail → Dx → Rx → GND) | ≈ 2 mA | 0.3 mm | Default |
| `GND` | full current | F.Cu + B.Cu pour (0.3 mm clearance) | — |

### 5.4 Star power routing and separation
- [x] Star point: +5V node at C9 (+) / C6..C8 output.
- [x] Thick branch +5V → SW1 → J3/J4 (1.5 mm); 5V_ESP and 5V_LED at 0.8 mm.
- [x] Servo return goes to the GND pour; C9 (−) is solid-connected to it.
- [x] C9 within 5 mm of J3/J4 (C9 at (43, 58) mm; `C9.2` is 4.9 mm from
      `J3.1`; `J3`/`J4`/`J2` sit on the bottom edge right of `C9`).
- [x] ESP32 antenna overhangs the top board edge and has a copper-free
      keep-out (x 64–84 mm, y 0–3.6 mm, both layers, no tracks/vias/pour).
- [x] Buck section ≥ 20 mm from the antenna (buck at x 5–50 mm, antenna at
      x 65–83 mm).
- [x] Servo signals and LED data do not cross the SW node or L1.
- [x] C12/C13 within ~5 mm of U1 pin 19 (C12/C13 at x 57.5 mm, U1.19 at
      (61.3, 50.4) mm).

### 5.5 Connector and assembly notes
- [x] J1 barrel jack at the top-left board edge; F1 next to J1, 1.2 mm
      traces from J1 to F1 to Q1.
- [x] All pin headers at the board edge (rev 4): `J3`, `J4`, `J2` on the
      bottom edge; `J5` on the right edge. `J6` (debug) is in the middle
      at (54.5, 27) mm with a readable pin table beside it (left).
- [x] Silkscreen in rev 4: `+12V IN` at J1, `T4A` at F1, pin names above
      `J3`/`J4` (`GND 5V SIG`) and `J2` (`5V_LED DI GND`) with name labels
      `SERVO1`, `SERVO2`, `WS2812`; `GND`/`TX`/`RX` left of `J5`; 6-line
      horizontal pin table left of `J6` (`1 GND 2 +5V` … `11 TX 12 RX`);
      switch names `MAIN` and `ESP32` at the left-edge switches, `LED` and
      `SERVO` below the bottom switches; LED names `12V`, `5V`, `WS`,
      `SERVO`, `ESP32` at `D2`–`D6`. Pin labels are 0.55–0.65 mm high; the
      project rule `min_text_height` is set to 0.5 mm for that.
      Pin 1 is the square pad on J1, J2–J6, SW1–SW4 and U1.
- [ ] SMD parts are hand-solder friendly: 0805/1206, SOD-123, SOT-23 no
      longer used, SOT-223, TO-252, SO-8EP, 1210, headers. Only U2 has a
      thermal pad; use hot air or heat from below through vias.

### 5.6 Pre-fabrication checks
- [x] Run KiCad ERC and PCB DRC. ERC: 0 errors (1 library-mismatch warning).
      DRC: 0 errors, 0 unconnected, 0 courtyard overlaps; only 2
      `lib_footprint_mismatch` notices (U2 as in rev 1; U1 because the
      antenna silk lines outside the board edge were removed). The four
      mounting holes are board-only footprints and do not show in schematic
      parity.
- [x] Mounting holes: 4 × 3.2 mm (M3), at (4, 4), (92, 4), (4, 60),
      (92, 60) mm, 4 mm from each edge, no copper connected.
- [ ] Check the case standoff height and screw head diameter (6.4 mm clear
      around each hole; the ESP32 rests on 8.5 mm headers above the board).
- [x] Check U2 thermal pad = GND; U1 GND pins 14/32/38 = GND; J1 pin 1
      = +12 V (checked in the netlist and in the board nets).
- [x] U1 footprint pad numbering and geometry match the old ESP32 board
      footprint (see §4); J1 uses the project PJ-002AH footprint (`psu_footprints:PJ-002AH_Horizontal`).
- [x] `SW1`–`SW4` footprint (4.7 mm pitch, 1.9 mm drill, pad order 1–2–3)
      and rating checked against the E-Switch drawing T511008 rev E for
      `500SSP1S1M2QEA` (5 A @ 120 V AC or 28 V DC).
- [ ] Verify J2 pin order against the WS2812 strip.
- [ ] Print 1:1 and check barrel jack, fuse, servo headers,
      DevKit headers.

---

## 6. Implementation status

1. Schematic symbols and wiring — **done, rev 3** (`psu.kicad_sch`; rev 2:
   LDO removed, `SW1`–`SW3`, `J5`, status LEDs; rev 3: `SW1`–`SW3` to rated
   toggle switches, main switch `SW4`, debug header `J6`, `D5`/`D6` merged
   into one servo LED, `D7`/`R11` → `D6`/`R10`).
2. Net labels and block text annotations — **done, rev 3** (blocks 1–9).
3. Footprints — **assigned for all 42 components** on the board (+ `Vin1`
   sim source); project libraries `psu_custom.kicad_sym` and
   `psu_footprints.pretty` are in `pcb/psu/` (includes the slide switch
   footprint).
4. Board outline — **done** (96 × 64 mm, unchanged since rev 1); the rev 4
   placement fits: all parts are inside the outline, only the ESP32 antenna
   overhangs the top edge. Four M3 mounting holes at the corners (board
   only, `MH1`–`MH4`).
5. Placement and routing — **done, rev 4** (2 layers, 0.3 mm minimum track,
   1.2 mm 12 V / SW traces, 1.5 mm +5V / VIN_SW / 5V_SERVO traces, 0.8 mm
   5V_ESP / 5V_LED traces, GND pours on top and bottom, antenna keep-out,
   all pin headers at the board edge, readable silk pin table at `J6`,
   DRC 0 errors, 0 unconnected). All 42 schematic footprints are placed
   and connected, plus 4 mounting holes.
6. Gerbers produced — **rev 4** (`gerbers/` 9 files and
   `psu_jlcpcb_gerbers.zip`, JLC 2-layer 1.6 mm, ≤100 × 100 mm tier; drill
   file `psu.drl` includes the four 3.2 mm non-plated mounting holes).
   `psu_pcb_preview.png` is the rev 4 top render. Bring-up test — after
   assembly.
7. 3D models and BOM — **done, rev 4**: all 42 part footprints have 3D
   models (stock models, 4 nearest stock stand-ins, `U1` and `SW1`–`SW4`
   project models in `3dmodels/`); `psu_bom.csv` has 25 lines (44 parts).
   Slide switch change (footprint, pads, 3D model, moved +5V bus track,
   refilled pours): DRC 0 errors, 0 unconnected, 0 schematic parity
   differences (only the 2 known `lib_footprint_mismatch` notices); Gerbers,
   zip, schematic PDF and preview regenerated.
   Rev 5: `SW1`–`SW4` use the new `EG1218` switch footprint with the
   project model `3dmodels/SW_Slide_SPDT_E-Switch_EG1218.step`; the
   `500SSP1S1M2QEA` model is no longer referenced.

---

## 7. Open points / notes

- **PCB, Gerbers and preview are rev 4** (`psu.kicad_pcb`, `gerbers/`,
  `psu_jlcpcb_gerbers.zip`, `psu_pcb_preview.png`). They match the rev 3
  schematic (42 footprints + 4 mounting holes, 0 unconnected). Before
  ordering, check the open items below (J2 pin order) and `REVIEW_TODO.md`.
  `psu_bom.csv` (rev 4) and the 3D models are current. Four 3D models are
  nearest stock stand-ins, the slide switch steps are simple project
  drawings, and the downloaded `U1` board model is the USB-C clone variant
  (see §4); use them for viewing only, not as mechanical drawings for the
  case. The `J1` model is rotated 180° (offset −9 mm in Y in the PJ-002AH
  footprint, origin at the front-face centre) so its barrel opening faces the
  top board edge, in line with the `+12V IN` label.
- **U1 footprint corrected in rev 3:** the rev 1/2 PSU footprint had
  22.86 mm row spacing, which does not fit the ESP32-DevKitC 38-pin module.
  It now uses the geometry of the verified old ESP32 board footprint
  (`pcb/esp32/esp32/lib/MODULE_ESP32-DEVKITC.kicad_mod`): 25.4 mm row
  spacing, 1.53 mm pads, 1.02 mm drill, pin 1 square. The old ESP32 board
  and this PSU board now use the same pad geometry.
- **Routing:** placement was done by hand, routing with Freerouting 2.6
  (Specctra DSN/SES), then fixed in KiCad: solid GND connections for the
  pads whose thermal relief was starved (J2.3, J4.1, J6.1, J6.8, C9.2,
  C13.2, R3.2), one GND stitching via at (51.1, 6.6) mm that joins the top
  GND pour strip above the input section to the bottom GND plane (this
  fixed the last unconnected item), reference text positions, silk labels,
  antenna keep-out, and the GND pours refilled. DRC: 0 errors, 0
  unconnected. Two `lib_footprint_mismatch` notices remain: U2 (already in
  rev 1; board copy differs from the library copy) and U1 (antenna silk
  lines outside the board edge were removed in the board copy).
- **Header placement (rev 4):** all pin headers were moved to the board
  edge: `J3`/`J4` (servos) and `J2` (WS2812) on the bottom edge, `J5`
  (UART) on the right edge. The debug header `J6` stays in the middle so
  its 6-line pin table can sit on the silk to its left, horizontal and
  readable. `C9` sits left of `J3`/`J4` on the bottom edge. `U1` moved
  from x 80.5 mm to x 74 mm so the right edge is free for `J5` and the
  top-right mounting hole; the buck, input section and switches were
  re-arranged around it. `SW4` (MAIN) and `SW2` (ESP32) are on the left
  edge; `SW3` (LED) and `SW1` (SERVO) are on the bottom edge, left of `C9`.
- **Main switch `SW4`:** it sits in the 12 V line after `F1` and `Q1` and
  before the buck (`VIN` → `VIN_SW`). It carries the full input current
  (about 0.87 A nominal, 1.75 A peak in the simulation), so the 5 A switch
  has margin. `D2` (12 V LED) is in front of `SW4`: it is on as soon as 12 V
  reaches the board, also with `SW4` off. `D3` (5 V LED) is on only when
  `SW4` is on and the buck runs.
- **Switches (rated, hardware slide):** `SW1`–`SW4` are E-Switch
  500SSP1S1M2QEA SPDT slide switches with silver contacts: 5 A with
  resistive load @ 120 V AC **or 28 V DC**, 2 A @ 250 V AC; 30,000 cycles.
  All are real mechanical slide switches: no MOSFET, nothing in software.
  `SW1` (servos, up to 3 A) and `SW4` (main, up to 1.75 A) are the stressed
  ones; 28 V DC rating covers both rails. The order code must end in
  `...QEA` (Q = silver). The `...REA` version has gold contacts rated only
  0.4 VA / 20 V and must not be used. The footprint
  `psu_footprints:SW_Slide_SPDT_E-Switch_500SSP1S1M2QEA` and its pad
  positions (4.7 mm pitch, 1.9 mm drill, pad 1 left, pad 2 centre = common,
  pad 3 right) match drawing T511008 rev E. The actuator slides along the
  board: left/right for `SW1`/`SW3`, up/down for `SW2`/`SW4`. On the board
  the `+5V` bus track near `SW1`/`SW3` sits at y 54.8 mm (moved from
  55.54 mm) to clear the larger pads.
- **Status LEDs:** five green 0805 LEDs (`D2`–`D6`), Vf ≈ 2.1 V, about 2 mA
  each. Any LED colour works; red/yellow have a lower Vf (about 1.8–2.0 V),
  so the current rises to about 2–2.2 mA. The LED names on the schematic
  (`12V`, `5V`, `WS`, `SERVO`, `ESP32`) are the LED `Value` field; the part
  is always the green 0805 LED in §4. `D5` covers both servos because both
  sit on the same `5V_SERVO` rail; there is no per-servo LED.
- **Debug header `J6`:** 2×6 pin header (2.54 mm) in block 9. It only breaks
  out nets by label (no series parts); signals are 3.3 V logic. Do not use it
  to feed the 5 V branches; the servo/LED strip supply must still come from
  `J3`/`J4`/`J2` through `SW1`/`SW3`.
- **Switch SPICE model:** `SW_SPDT_KICAD` models only the ON position
  (pin 1–2 closed, 50 mΩ; pin 3 open). It does not simulate switching or
  the OFF state. The LED model (`LED_GREEN`) and the switch model are in
  `sim/psu_kicad.lib` and are attached to the symbols with `Sim.*` fields.
  The same model is used for `SW4` and `SW1`–`SW3`.
- **UART:** `TXD0`/`RXD0` (pins 35/34) are shared with the on-board
  USB-serial chip of the DevKit, and UART0 prints the boot log. Unplug the
  DevKit USB cable (or ignore the CP2102) while the Raspberry Pi drives
  `UART_RX`. If this is a problem, move the header to UART2 on `IO16`/`IO17`
  (pins 27/28, currently free).
- **Raspberry Pi wiring:** Pi GPIO14 (physical pin 8, TXD) → J5.3 `RX`;
  Pi GPIO15 (physical pin 10, RXD) → J5.2 `TX`; Pi GND (e.g. pin 6) →
  J5.1 `GND`. Both sides are 3.3 V, cross TX/RX, and do not connect Pi
  power pins to J5.
- **LED data pin:** the schematic uses `IO14` (pin 12) for `LED_DATA`
  (schematic block 6 text). Earlier plan revisions said `IO25` (pin 9);
  `IO14` is free and not a strapping pin, so it is kept.
- ESP32 supply: connect only pin 19 (`EXT_5V`) to the switched `5V_ESP`
  rail (from `+5V` via SW2). Pin 1 (3V3) is left open. Do not connect USB
  and the PCB 5 V at the same time unless the DevKit has protection diodes.
- WS2812 data is 3.3 V from the ESP32 through R5 (330 Ω). For short
  wires this usually works. If flicker appears, add a 74HCT125/74AHCT125
  level shifter powered from 5 V.
- The 5 V budget includes the WS2812 strip (0.5 A). For long strips with
  many LEDs, check peak current and add local capacitance at J2.
- J2 pin order is assumed `1 = +5V, 2 = DI, 3 = GND`; verify against the
  actual strip connector before soldering.
- Servo PWM is 3.3 V logic; typical hobby servos accept it.
- J1 footprint is the project footprint `psu_footprints:PJ-002AH_Horizontal`
  drawn from the PJ-002AH datasheet (see §4).
- U1 footprint is project-local (2×19 THT pads, 2.54 mm pitch, 25.4 mm row
  spacing, 1.53 mm pads, 1.02 mm drill), identical to the old ESP32 board
  footprint. Check pad 1 orientation against your DevKit (pin 1 = square
  pad, top-left, antenna side up).
- ERC is clean (0 violations). The old mismatch warning on U2 is gone: the
  schematic symbol and `psu_custom.kicad_sym` now agree.
- The U2 values follow the Diodes Inc. AP64500 datasheet (RT = 200 kΩ →
  500 kHz, internal 4 ms soft start). COMP = R4 47 kΩ + C5 2.2 nF follows
  datasheet eq. 17/18 for COUT ≈ 1 mF (3×22 µF + 1000 µF) at 5 A; the
  analytic loop model gives fc ≈ 2.3–3.6 kHz and phase margin 73–118° over
  the Rc9 / Cc / Ro tolerances (the old 15.8 kΩ + 2.7 nF gave ≈ 1.7 kHz and
  only 45–48° with the 1000 µF bulk cap).

---

## 8. Simulation results (rev 3, V3 fixes: 12 V in → Q1/Q2 → AP64500 5 V → Q3/Q4/Q5 → loads, 5 status LEDs)

Run `ngspice -b -o sim.log psu_sim.cir` in `pcb/psu/sim/` (see
`pcb/psu/sim/README.md`). `sim/psu_sim.cir` is a separate testbench with
averaged behavioral models for `U2` (`AP64500_AVG`: internal 4 ms soft-start,
gm = 0.15 mS, current loop 11.24 A/V, 2 µs lag, RT pin not modelled) and the
LED model (`LED_GREEN`). The load-path switches are the MOSFET on-resistances:
Q1/Q2 10.6 mΩ, Q3 17.2 mΩ, Q4/Q5 105 mΩ. The four EG1218 slide switches
(`SW_SPDT_KICAD` in the schematic) only pull the MOSFET gates to GND and carry
no load current, so they are not in the load path.
It does not model switching ripple. The schematic also simulates in KiCad:
`Sim.*` fields on `U2`, `F1`, `Q1`, `SW1`–`SW4` and `D2`–`D6` point to
`sim/psu_kicad.lib`.

Assumed loads: `5V_SERVO` 1.0 A nominal (2 servos) → 3.0 A peak
(20–25 ms); `5V_ESP` 0.4 A constant; `5V_LED` 0.5 A constant. Total 5 V
current: 1.9 A nominal, 3.8 A at the servo pulse. 12 V source rise 0.5 ms.

| Quantity | Result |
|---|---|
| `+5V` nominal | 4.984 V |
| `+5V` startup peak / time to 4.9 V | 5.027 V / 3.94 ms (internal 4 ms soft-start) |
| `+5V` trough at servo pulse (3.85 A) | 4.911 V, recovers to 4.984 V |
| `5V_SERVO` nominal / at 3 A pulse | 4.967 V / 4.861 V (peak avg 4.933 V) |
| `5V_ESP` nominal / min at pulse | 4.942 V / 4.870 V |
| `5V_LED` nominal / min at pulse | 4.932 V / 4.860 V |
| 12 V input current nominal / peak | 0.868 A / 1.772 A |
| 5 V output current nominal / peak | 1.890 A / 3.850 A |
| Status LED currents D2 / D3 / D4 / D5 / D6 | 2.10 / 1.94 / 1.90 / 1.90 / 1.91 mA |

The drops are the MOSFET on-resistances at the branch current (Q3: 52 mV at
3 A; Q4: 42 mV at 0.4 A; Q5: 52 mV at 0.5 A; Q1 + Q2: 18 mV at 0.87 A,
37 mV at 1.77 A). The 4 A fuse gives margin over the 1.77 A peak input
current.

The SPICE netlist exported from the schematic
(`kicad-cli sch export netlist --format spice`) contains `LED_GREEN` for
`D2`–`D6` and `SW_SPDT_KICAD` for `SW1`–`SW4`, and includes
`sim/psu_kicad.lib`. Run in ngspice (renamed nodes, `.tran`): VIN = 12.000 V,
VIN_SW = 11.9996 V, +5V = 4.984 V, branches 4.9839 V, 12 V input current
5.7 mA (buck bias + the five status LEDs, no external loads).

**Schematic fix during simulation (rev 1):** `R1` was connected from `VIN`
to `Q1_GATE`, which kept the P-FET off (body diode only). It now connects
`Q1_GATE` to `GND` as a gate pull-down; `D1` clamps `Vgs` to 12 V. Q1
turns on with ~15 mΩ on-resistance.

### 8.1 KiCad simulation models

The schematic has SPICE simulation fields so KiCad's simulator can run a
transient analysis directly. A `.tran 5u 35m 0 10u uic` text directive is in
the schematic. Models are in `pcb/psu/sim/psu_kicad.lib` and are assigned via
`Sim.Device`, `Sim.Library`, `Sim.Name` and `Sim.Pins`:

| Symbol | Model | Notes |
|---|---|---|
| U2 | `AP64500_KICAD` (averaged AP64500 buck: internal 4 ms soft-start, gm 0.15 mS, loop 11.24 A/V, feedback R2/R3 = 4.984 V; RT pin not modelled) | subckt |
| F1 | `FUSE_4A` | 20 mΩ series resistance |
| Q1 | `PMOS_REVPROT` | 15 mΩ on-resistance |
| SW1–SW4 | `SW_SPDT_KICAD` | SPDT slide switch (EG1218), ON position: pin 1–2 closed 50 mΩ, pin 3 open; only drives the Q2–Q5 gates (about 0.05–0.12 mA), not the load current |
| D2–D6 | `LED_GREEN` | green LED diode model, Vf ≈ 2.05 V at 2 mA |
| Vin1 | built-in DC voltage source 12 V | — |
| R6–R10 | built-in resistor (value = resistance) | e.g. `4.7k`, `1.5k` |
| C1–C9, C12, C13 | built-in capacitor (`Sim.Params` `c=…`) | hidden value without the voltage rating |

Excluded from simulation (`exclude_from_sim`): `U1`, `J1`–`J6`, `D1`, `R5`
(connectors/ESP32, and gate/LED-data parts not needed for the power path).
Capacitors with a rating in their visible value (e.g. `22uF/25V`) have
hidden `Sim.Params` values (`c=22u`) for valid SPICE numbers.

Unloaded transient (no external loads, only the status LEDs): +5V = 4.984 V,
VIN ≈ 12.0 V. Add load resistors or use `sim/psu_sim.cir` for load-step
tests. On macOS the KiCad simulator may show harmless `spinit` / `CMdevNum`
/ `ivlng` messages; the `.tran` directive makes the job run.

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
| U2 AP64500SP-13 (5 V buck) | [AP64500 datasheet](https://www.diodes.com/assets/Datasheets/AP64500.pdf) · [AP64501 datasheet (older alt.)](https://www.diodes.com/assets/Datasheets/AP64501.pdf) · [AP64501SP-EVM user guide (5 V table & BOM, COMP values)](https://www.diodes.com/assets/Evaluation-Boards/AP64501SP-EVM-User-Guide.pdf) |
| SW1–SW4 slide switch | E-Switch EG series (EG1218): [EG datasheet](https://configured-product-images.s3.amazonaws.com/Datasheets/EG.pdf) · [product page](https://www.e-switch.com/product/eg-series-subminiature-slide-switch/) · [EG1218 2D drawing](https://configured-product-images.s3.amazonaws.com/2D/specs/EG1218.pdf); Mouser no. 612-EG1218. Earlier part: EG1218A (same footprint, longer actuator; dropped because the Mouser BOM tool did not match it). Rev 4 part: E-Switch 500 series (500SSP1S1M2QEA), drawing T511008 rev E |
| Q2, Q3, Q4, Q5 switch P-FETs | Q2/Q3 = Infineon IPD50P04P4L11ATMA2 (same as Q1, see above); Q4/Q5 = Diotec Semiconductor MMFTP3334K, −30 V, −4 A SOT-23, pinout 1 = G, 2 = S, 3 = D ([Diotec datasheet](https://diotec.com/tl_files/diotec/files/pdf/datasheets/mmftp3334k.pdf)); Mouser no. 637-MMFTP3334K |
| Q1 IPD50P04P4L11ATMA2 (P-FET) | [Infineon datasheet](https://www.infineon.com/assets/row/public/documents/10/49/infineon-ipd50p04p4l-11-datasheet-en.pdf) · [product page](https://www.infineon.com/part/IPD50P04P4L-11) |
| D1 BZT52C12 (12 V zener) | [BZT52Cxx datasheet (Diodes)](https://www.diodes.com/datasheet/download/BZT52Cxx.pdf) |
| L1 SRP1038A-3R3M (3.3 µH) | [Bourns SRP1038A datasheet](https://www.bourns.com/docs/Product-Datasheets/SRP1038A.pdf) |
| F1 4 A time-lag SMD fuse | Polytronics SMFS1206P400 (1206, 32 V DC, 4 A slow-blow), Reichelt product 431967; search `SMFS1206P400` on reichelt.com |
| J1 barrel jack | Same Sky PJ-002AH datasheet, search the part number on sameskydevices.com |
| U1 ESP32-DevKitC | [Espressif DevKitC docs](https://docs.espressif.com/projects/esp-idf/en/latest/esp32/hw-reference/esp32/get-started-devkitc.html) |
| WS2812 LED strip | [WS2812B datasheet (Worldsemi)](https://www.world-semi.com/downloads/datasheets/en/ws2812b-v7-1.0.pdf) |
| D2–D6 green 0805 LED | Kingbright KP-2012SGC (or Würth 150080GS75000 / Lite-On LTST-C170KGKT), search the part number on the supplier page; Vf ≈ 2.1 V |
| Ceramic caps (Samsung) | each MPN has a page in the [Samsung MLCC library](https://product.samsungsem.com/mlcc/CL31B106KBHNNN.do), e.g. C1/C2 = CL31B106KBHNNNE |

### 9.3 Where each value comes from

| Ref | Value | Source of the value |
|---|---|---|
| U2 | AP64500SP-13 | 3.8–40 V input, 5 A synchronous buck, 500 kHz with RT = 200 kΩ on pin 4. Picked to make 5 V from 12 V with ≥ 4 A peak load. |
| R2, R3 | 52.3 kΩ / 10 kΩ | Feedback divider. Datasheet VFB = 0.8 V → Vout = 0.8 × (1 + 52.3/10) = **4.984 V**. The same 4.96 V ratio appears in the AP64500 Figure 1 (115 k / 22.1 k) and the AP64501 datasheet 5.0 V row (52.3 k / 10 k). |
| L1 | 3.3 µH | Ripple formula from the datasheet: ΔIL = Vout·(1 − Vout/Vin)/(L·fsw) = 5·(1 − 5/12)/(3.3 µH·500 kHz) = **1.77 A p-p** (≈ 35 % of 5 A). The AP64500 Figure 1 / AP64501 EVM 5 V row uses 3.6 µH; 3.3 µH is a standard value close to it. Bourns SRP1038A-3R3M: 11 A Irms, 20 A Isat, 11.8 mΩ max DCR → fits 5 A + ripple. |
| C1, C2 | 2× 10 µF 50 V X7R 1206 | Datasheet Figure 1 / Table 1 and EVM BOM: 2× 10 µF 50 V X7R 1206. 50 V rating gives margin on the 12 V (max 40 V) input. |
| C3 | 100 nF | Datasheet pin 1 (BST): “A 100nF capacitor is recommended from BST to SW”. |
| C4 | 200 kΩ | AP64500 pin 4 (RT/CLK): RT = 200 kΩ (±1 %) sets fsw = 500 kHz (450–550 kHz). C4 keeps its old designator but is now a resistor to GND. |
| R4, C5 | 47 kΩ, 2.2 nF | AP64500 datasheet eq. 17/18 for COUT ≈ 1 mF (3×22 µF + 1000 µF) and IOUT = 5 A; analytic loop check: fc ≈ 2.3–3.6 kHz, phase margin 73–118°. |
| C6–C8 | 3× 22 µF 25 V X7R 1210 | Datasheet Table 1 / EVM BOM: 3× 22 µF output. 25 V rating instead of the EVM's 16 V for more margin. |
| C9 | 1000 µF 16 V | *Practice choice:* bulk capacitor for servo current pulses. Not required by the U2 datasheet. 16 V is the next standard rating above the 5 V rail. |
| C12, C13 | 10 µF + 100 nF | *Practice choice:* local decoupling at U1 pin 19 (EXT_5V), same pattern as the U2 input. The DevKit also has its own caps. |
| R1 | 10 kΩ | Gate pull-down for Q1: at 12 V it sinks 1.2 mA and holds Vgs = −12 V. Any 10 k–100 k works. |
| Q1 | IPD50P04P4L11 | Infineon P-FET, −40 V, −50 A, RDS(on) 10.6 mΩ max at Vgs = −10 V, Vgs max +5/−16 V. Datasheet says “intended for reverse battery protection”. Ratings give large margin over 12 V / 2 A. |
| D1 | BZT52C12 | 12 V zener (Vz 11.4–12.6 V, 500 mW). Clamps Vgs below Q1's 16 V limit. With R1 = 10 kΩ the zener current is ~1.2 mA, power ≈ 14 mW. |
| F1 | 4 A time-lag SMD 1206 | Simulation gives 1.88 A peak 12 V input current; 4 A time-lag gives about 2× margin and stays below the 5 A adapter rating. SMFS1206P400 is rated 32 V DC (input is 12 V). |
| J1 | 5.5×2.1 mm barrel jack (Same Sky PJ-002AH) | Matches the 12 V 5 A adapter plug; footprint `psu_footprints:PJ-002AH_Horizontal` from the datasheet layout. |
| R5 | 330 Ω | *Practice choice:* WS2812 data-line series resistor, common value in WS2812 designs to reduce ringing and limit fault current. |
| J2, J3, J4, J5 | 2.54 mm 1×3 headers | Standard headers for the WS2812 strip, the two servos and the UART link to the Raspberry Pi. |
| J6 | 2.54 mm 2×6 header | *Practice choice:* debug/probe header: all rails, servo PWM and UART at one 2×6 connector (cheap, 2.54 mm jumper wires fit). |
| SW1–SW4 | EG1218 SPDT slide, 0.2 A 30 V DC | *Rev 5 practice choice:* the switch only pulls a MOSFET gate to GND (0.12 mA on `SW4`, 0.05 mA on `SW1`–`SW3`), so a small cheap switch is enough. Footprint `psu_footprints:SW_Slide_SPDT_E-Switch_EG1218`; see `DESIGN_NOTES_SWITCHES.md`. |
| Q2, Q3 | IPD50P04P4L11ATMA2 | *Rev 5:* high-side switch for the main 12 V (`Q2`, up to ≈ 2 A, sees 12 V → −40 V part) and the servo 5 V (`Q3`, 2–3 A peak). Same TO-252 part as `Q1` (3 pcs total). |
| Q4, Q5 | MMFTP3334K | *Rev 5:* high-side switch for the ESP32 (`Q4`, ≤ 0.5 A) and WS2812 strip (`Q5`, 0.5–0.6 A) on the 5 V rail. Diotec MMFTP3334K: −30 V, −4 A, RDS(on) ≤ 71 mΩ at Vgs = −10 V and ≤ 105 mΩ at −4.5 V; at 5 V the drop at 0.6 A is under 65 mV. Pinout 1 = G, 2 = S, 3 = D. |
| R11–R14 | 100 kΩ 1 % 0603 | *Rev 5:* gate pull-up from gate to source for `Q2`–`Q5`. Keeps the P-MOSFET off when the switch is open; gate current in the switch ≈ 0.05–0.12 mA. |
| J5 | 3-pin UART header | *Practice choice:* 3.3 V UART0 TX/RX + GND to a Raspberry Pi with jumper cables. TX/RX crossed on the cable. |
| D2–D6 | Green 0805 LED | *Practice choice:* cheap common SMD indicator LED (JLCPCB basic KT-0805G or Kingbright KP-2012SGC). Green, Vf ≈ 2.1 V. |
| R6 | 4.7 kΩ | 12 V LED series resistor: (12 − 2.1) V / 4.7 kΩ = **2.1 mA**; 21 mW in 0805. |
| R7–R10 | 1.5 kΩ | 5 V LED series resistor: (5 − 2.1) V / 1.5 kΩ = **1.9 mA**; 6 mW in 0805. |
