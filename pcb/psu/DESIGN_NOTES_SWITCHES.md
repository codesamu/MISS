# PSU board — switch design notes (Rev 5, 30 Dec 2026)

Why the board no longer uses four big 5 A slide switches.
Read this first if you come back to the switch part of the board.

## In one paragraph

The four 5 A slide switches (E-Switch `500SSP1S1M2QEA`) cost about €12.76 together
— 44 % of the Mouser basket — and are big. Rev 5 replaces them with four cheap
small slide switches (`EG1218`, 0.2 A 30 V DC) that only switch a P-channel
MOSFET gate on and off. The MOSFET carries the load current. The new switch
channels cost about €7.4 in total (≈ €5.4 cheaper). Prices are estimates; Mouser
live prices could not be checked from this machine.

## The circuit (per channel)

| Switch | MOSFET | Path | Gate net | Pull-up |
|---|---|---|---|---|
| `SW4` | `Q2` | `VIN` → `VIN_SW` | `/MAIN_GATE` | `R11` to `VIN` |
| `SW1` | `Q3` | `+5V` → `5V_SERVO` | `/SERVO_GATE` | `R12` to `+5V` |
| `SW2` | `Q4` | `+5V` → `5V_ESP` | `/ESP_GATE` | `R13` to `+5V` |
| `SW3` | `Q5` | `+5V` → `5V_LED` | `/LED_GATE` | `R14` to `+5V` |

Each P-channel MOSFET sits in the positive line (high-side switch):
source to the rail, drain to the load. A 100 kΩ resistor from gate to source
pulls the gate up to the source when the switch is open, so Vgs = 0 V and the
MOSFET is off. The slide switch connects the gate to GND (pin 2 = GND, pin 1 =
gate, pin 3 = no connect). With the gate at GND, Vgs = −rail voltage, so the
MOSFET is fully on.

Why this works with a tiny switch:

- The switch only carries the gate pull-down current: 12 V / 100 kΩ = 0.12 mA
  (Q2) or 5 V / 100 kΩ = 0.05 mA (Q3–Q5). The 0.2 A switch rating is far more
  than needed.
- The load current goes through the MOSFET (source → drain), not through the
  switch.
- The pull-up resistor keeps the gate from floating when the switch is open.
  Nothing turns on by itself during power-up.
- The 100 kΩ pull-up plus the gate capacitance makes the switch-on a bit slow
  (soft start). This lowers the inrush current into the load.

## Why Q1, Q2 and Q3 are the big TO-252 part (3 pcs)

The big part is `IPD50P04P4L11ATMA2` (Infineon P-MOSFET, −40 V, −50 A,
RDS(on) 10.6 mΩ max at Vgs = −10 V, TO-252, Vgs max +5/−16 V).

- `Q1` was already there: reverse-polarity protection in the 12 V input.
- `Q2` (main switch) switches the 12 V input to the buck: up to about 2 A at
  12 V. It sees 12 V, so it needs the −40 V part; −30 V would be too close for
  a 12 V input with spikes.
- `Q3` (servo switch) carries the servo peak current: 2–3 A at 5 V.
- Using the same part for Q1, Q2 and Q3 means one part number, 3 pcs, and very
  low voltage drop and heat.

## Why Q4 and Q5 are the small SOT-23 part

`Q4` (ESP32) and `Q5` (LED strip) only see 5 V and each carries under 1 A:
ESP32 about 0.5 A max, WS2812 strip 0.5–0.6 A. The small `MMFTP3334K` (Diotec Semiconductor
P-MOSFET, −30 V, −4 A, SOT-23, pinout 1 = G, 2 = S, 3 = D) is cheap and small, and 5 V gives enough margin on its
−30 V rating. The big TO-252 part is not needed here.

## What stayed the same

- `D2`–`D6` status LEDs are not switched. They draw about 2 mA each and stay
  directly on their rails (12 V, `+5V`, and the three switched 5 V rails).
- `SW3` is only for the WS2812 strip on `J2` (`5V_LED`).
- `C9` (1000 µF) stays on the unswitched `+5V` rail, so the servo switch does
  not charge it.
- The slides still work like normal hardware switches. No software is involved.

## Why not other options

- Keep the four 5 A switches: about €12.76 and big. They were 44 % of the
  basket.
- Small switch alone without a MOSFET: the 0.2 A rating is too small for the
  servo, strip or main current. The contacts would wear out or burn.
- Toggle switches: more expensive than the small slide switches.
- N-MOSFET on the low side (in the ground line): it breaks the common ground
  and needs a gate voltage above the source (charge pump or level shifter).
  A P-MOSFET on the high side is simpler and needs no driver.
- The P-channel MOSFET body diode blocks here: source is at the + rail, drain
  is at the load, so the diode (anode at drain, cathode at source) is
  reverse-biased when the MOSFET is off.

## Parts for the switch channels (Rev 5)

| Ref | Part | Qty | Note |
|---|---|---|---|
| SW1–SW4 | E-Switch `EG1218` SPDT slide switch | 4 | 0.2 A 30 V DC, THT, 2.5 mm pitch; footprint `psu_footprints:SW_Slide_SPDT_E-Switch_EG1218` (body 11.6 × 5.4 mm). `EG1218` is the standard version; `EG1218A` is the same switch with a longer actuator (same body and pins, so the same footprint). |
| Q1–Q3 | Infineon `IPD50P04P4L11ATMA2` P-MOSFET | 3 | −40 V TO-252; Q1 reverse polarity, Q2 main 12 V, Q3 servos |
| Q4, Q5 | Diotec Semiconductor `MMFTP3334K` P-MOSFET (Mouser no. `637-MMFTP3334K`) | 2 | −30 V, −4 A SOT-23; pinout 1 = G, 2 = S, 3 = D (matches board symbol `Q_PMOS_GSD`); Q4 ESP32, Q5 WS2812 strip |
| R11–R14 | Yageo `RC0603FR-07100KL` 100 kΩ 1 % 0603 | 4 | gate pull-up, one per MOSFET |

## Ordering note (30 Dec 2026)

- Mouser data from E-Switch's distributor stock feed (oemsecrets), read on
  30 Dec 2026. The Mouser site blocks automated access from this machine;
  check the cart.
  - `612-EG1218` (MPN `EG1218`, E-Switch): 8,730 in stock, MOQ 1, US$0.72
    at 1 pc. **This is the part on the board and in the BOMs now.**
  - `612-EG1218A` (MPN `EG1218A`): 1,985 in stock, MOQ 1, US$0.81 at 1 pc.
- **Why the part changed:** the Mouser BOM tool did not match the switch with
  Mouser no. `612-EG1218A` (test 1: "No Match Found For 612-EG1218A"), nor
  with only the MPN `EG1218A` + Mfr `E-Switch` (test 2: "No Match Found For
  N/A N/A"). So `EG1218A` was replaced by `EG1218`: same body, same 3 pins,
  same 2.5 mm pitch, same 0.2 A 30 V DC rating, same footprint; only the
  actuator is shorter (the `A` suffix means a longer actuator). `EG1218` is
  the current standard part (the E-Switch 2D drawing is `EG1218`), costs less
  and has more than 4× the stock.
- `psu_bom_mouser.csv` now has **Mouser Part Number `612-EG1218`**,
  **Mfr Part Number `EG1218`**, **Mfr Name `E-Switch`**. If the Mouser BOM
  tool still does not match it, Mouser EU probably does not carry the E-Switch
  EG series. Buy the switch elsewhere (DigiKey `EG1218`: 42,065 in stock;
  Heilind Europe: 5,245; Farnell UK: 54,783; all from the same stock feed) or
  tell me and I can pick another small SPDT slide switch.
- The 30 Dec 2026 Mouser BOM check matched 22 of 22 lines (€22.62 merchandise
  total). `MMFTP3334K` matched **Diotec Semiconductor** `637-MMFTP3334K`
  (−30 V, −4 A, SOT-23), not onsemi; its pinout is 1 = G, 2 = S, 3 = D, the
  same as the board symbol and footprint. `U2` = `AP64500SP-13` with `C4` =
  200 kΩ 1 % 0603 (`RC0603FR-10200KL`) — now also on the board.

## State of the files

- Schematic `psu.kicad_sch` and PCB `psu.kicad_pcb` match this description
  (Rev 5, plus `U2` = `AP64500SP-13` and `C4` = 200 kΩ). ERC: 0 violations.
  DRC: 0 errors, 0 unconnected, 0 parity; only the two old footprint
  library-mismatch notices (U1, U2) remain.
- Docs: `DESIGN_PLAN.md` (Rev 5 note at the top), `PARTS_RESEARCH.md` (Rev 5
  note), `psu_bom.csv`, `psu_bom_mouser.csv`.
- The board has not been built or tested yet. Check on the real board: the
  switch ON/OFF direction matches the silkscreen, the voltage drop across
  Q2/Q3 at load, the temperature of Q2/Q3 at full servo load, and that each
  switched rail is 0 V when off.
