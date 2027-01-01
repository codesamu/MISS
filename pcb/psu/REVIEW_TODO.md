# PSU V3 review todo (GPT Astra review of commit `535ae80`)

Date: 1 Jan 2027. Board: `pcb/psu/psu.kicad_pcb` / `psu.kicad_sch`.
Scope agreed: fix J1 footprint (keep the ordered part), parallel vias on the
5 V paths, check/fix the buck loop with C9 1000 µF, update the simulation to
the AP64500, move some parts closer to U2, write items 7–10 for a later
revision. 1 oz copper (35 µm) stays — no thicker PCB (cost). `R1`/`R3` are
from own stock, no BOM change.

## Done now (V3 fixes)

1. **J1 footprint for the ordered part.** New project footprint
   `psu_footprints/PJ-002AH_Horizontal.kicad_mod`, drawn from the Same Sky
   PJ-002AH datasheet Recommended PCB Layout (top view): origin at the
   front-face centre, body 9.0 × 14.4 mm, placed at (13, 0).
   - pin 1 (centre pin, `RAW_12V`): slot 3.5 × 1.0 mm, pad 4.3 × 1.8 mm, at (13, 13.7)
   - pin 2 (`GND`): slot 3.0 × 1.0 mm, pad 3.8 × 1.8 mm, at (13, 7.7)
   - pin 3 (`GND`): slot 1.0 × 3.0 mm (vertical), pad 1.8 × 3.8 mm, at (8.3, 10.7)
   - `RAW_12V` re-routed F.Cu 1.2 mm: `(13, 13.7) → (22.3, 4.5) → (23.1, 4.5)` F1.1.
   - Schematic `J1` Footprint property, BOM (`psu_bom.csv` / `psu_bom_mouser.csv`),
     `DESIGN_PLAN.md` §4/§7/§8/§9 updated. Ordered part stays Same Sky `PJ-002AH`
     (Mouser `490-PJ-002AH`).
   - 3D body: the official Same Sky PJ-002AH STEP model, saved as
     `3dmodels/Same_Sky_PJ-002AH.step` (same Sky 3D model page, STEP AP214,
     downloaded 2027-01-01). Body 9.0 × 11.0 × 14.4 mm, barrel axis 6.5 mm
     above the PCB, pins at (13, 13.7), (13, 7.7), (8.3, 10.7). Model
     transform: offset (0, 0, 6.5), rotate (270, 0, 270) (the STEP has X
     along the depth, Z across the width, Y up).

2. **Parallel vias on the 5 V paths** (new vias 0.8 / 0.4 mm, with short
   1.5 mm copper stubs on the same net):
   - main `+5V` F.Cu→B.Cu transition (was one via at 39.2376, 24.6706, which
     carried the whole +5V load): +2 vias at (40.3534, 22.7) and
     (40.3534, 23.75), B.Cu stubs up to the F.Cu corner → 3 vias in parallel.
   - `+5V` → Q3 source (was one via at 33.5, 42.28): +2 vias at (33.5, 41.25)
     and (33.5, 43.15), F.Cu/B.Cu stubs → 3 vias in parallel.
   - `/5V_SERVO` Q3 → B.Cu (was one via at 40.2, 43.9): +1 via at (41.2, 43.9)
     with F.Cu/B.Cu stubs → 2 vias.
   - `/5V_SERVO` B.Cu → F.Cu bottom (was one via at 40.2, 60.01): +2 vias at
     (41.2, 60.01) and (40.2, 61.15) with B.Cu stubs → 3 vias.
   - Not changed: the `/5V_SERVO` via (27.813, 60.013) feeds only the D5 LED
     branch (0.4 mm B.Cu loop to the LED), not the servo current; the via at
     (33.5, 42.28) was already counted above; the single +5V via to R2
     (30.4737, 30.5268) carries only the divider current.

3. **Buck loop with C9 1000 µF (R4 / C5).** Analytic type-II loop model
   (calibrated to the datasheet example; gm = 0.15 mS, β = 0.8/5, current loop
   1/RT = 11.24 A/V): with C9 = 1000 µF, ESR 35–50 mΩ the old R4 = 15.8 kΩ /
   C5 = 2.7 nF gives fc ≈ 1.7 kHz and only **45–48° phase margin** (marginal).
   New: **R4 = 47 kΩ 1 % 0805** (`RC0805FR-0747KL`), **C5 = 2.2 nF 50 V C0G
   0603** (`GRM1885C1H222JA01D`) → matches the AP64500 datasheet eq. 17/18 for
   COUT ≈ 1045 µF, IOUT 5 A. Model check: fc 2.3–3.6 kHz, phase margin
   **73–118°** over Rc9 20–60 mΩ, Cc 25–66 µF (ceramic C6–C8 tolerance/bias) and
   Ro 1–10 Ω. Updated in schematic, PCB, BOMs, `DESIGN_PLAN.md`, `PARTS_RESEARCH.md`.

4. **Simulation updated to the AP64500** (`sim/psu_models.lib`,
   `sim/psu_kicad.lib`, `sim/psu_sim.cir`, `sim/README.md`, schematic U2
   `Sim.Name` = `AP64500_KICAD`): internal 4 ms soft start (no external SS cap;
   C4 = 200 kΩ RT pin not modelled), gm = 0.15 mS, current loop 11.24 A/V
   (was 1 mS / 25 A/V), R4 47 k / C5 2.2 n. Load path now uses the real MOSFET
   on-resistances: Q1/Q2 IPD50P04P4L11ATMA2 10.6 mΩ, Q3 17.2 mΩ (Vgs −5 V),
   Q4/Q5 MMFTP3334K 105 mΩ (Vgs −5 V). The EG1218 switch contact is removed
   from the load path — the switches only pull gates (0.05–0.12 mA).
   Result: +5V 4.984 V, startup to 4.9 V in 3.94 ms, peak 5.027 V, trough at
   the 3.85 A servo pulse 4.911 V; plot and data regenerated.

5. **Parts moved closer to U2** (and C3 across BST/SW):
   - C3 → (19.6455, 17.2), rot 0 (was 24, 16.5); `/BST` and `/SW` re-routed.
   - R4 → (21.9, 26.4), rot 270 (was 22.5, 29.5).
   - C5 → (22.3, 29.0), rot 0 (was 22.5, 34); `/COMP`, `/COMP_RC`, `/FB`
     re-routed; C5.2 (GND) set to solid zone connection (starved thermal).
   - Not moved: C1/C2, R2/R3 (moving them would re-route `/RT`, `/FB`, `+5V`
     and the GND pour for little gain; open for a later revision).

6. **Copper weight and stock parts.** 1 oz (35 µm), no change. `R1`/`R3`
   (10 kΩ) from own stock.

## Later revision (items 7–10)

7. **Q2 gate clamp.** Q2 (IPD50P04P4L11ATMA2, source at `VIN` 12 V) has its
   gate pulled to GND by SW4 → Vgs = −12 V, inside the ±16 V rating but with
   no clamp. Like D1 on Q1, add a 12 V zener (BZT52C12) gate-source at Q2 and
   a small series resistor (e.g. 100 Ω) in the gate lead, plus a gate-source
   resistor (100 kΩ R12 already present) so input spikes cannot exceed Vgs.
   Optional: same RC/slow-down check for Q3–Q5 (Vgs = −5 V is safe).

8. **Backfeed rule.** Write down and enforce: do not feed 5 V from USB (ESP32
   DevKit) or a servo while the board 5 V is off; if that must be allowed, add
   an ideal-diode/backfeed protection on `+5V` (e.g. P-FET or Schottky) or
   split `5V_ESP` so USB cannot back-feed Q4/Q5 and C9. Also check backfeed
   through Q1/Q2 body diodes when the input is shorted/reversed.

9. **WS2812 3.3 V data buffer (optional).** ESP32 IO14 drives WS2812 DI with
   3.3 V logic through R5 (330 Ω). If the strip flickers, add a 74AHCT125
   level shifter powered from 5 V (or a 74HCT125) on `LED_DATA`/`LED_DI`.

10. **F1 T4A fuse check.** Simulation shows 1.77 A peak input current
    (1.9 A nominal 5 V load, 3.85 A pulse) and the 1206 slow-blow 32 V fuse
    (SMFS1206P400) is 4 A. On a later revision check the time-current curve
    against the input cap inrush (C1/C2) and the servo pulse, and decide
    between T3.15 A and T4 A (or a PPTC); verify the 32 V DC rating with the
    adapter voltage and the fuse's interrupt rating.

## Checks done / open

- DRC (`kicad-cli pcb drc` on `pcb/psu/psu.kicad_pcb`): 0 errors, 0 unconnected,
  0 schematic parity differences; only the 2 known `lib_footprint_mismatch`
  notices (U1, U2).
- ERC: clean (see report).
- Zones refilled with KiCad 10 `pcbnew.ZONE_FILLER`.
- Exports regenerated: `gerbers/`, `psu_jlcpcb_gerbers.zip`, `psu.pdf`,
  `psu_pcb_preview.png`.
- Simulation: `ngspice -b -o sim.log psu_sim.cir` → log, data, plot updated.
- **To check by hand:** J2 pin order (still open). J1 3D body checked with
  `kicad-cli pcb render` (top, front, right views); check it in the KiCad 3D
  viewer when you open the project.
