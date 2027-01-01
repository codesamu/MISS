# PSU simulation (rev 3 / V3 fixes: 12 V → Q1/Q2 → AP64500 5 V, Q3/Q4/Q5 load switches, 5 status LEDs)

## Run in KiCad (schematic simulation)

1. Open `pcb/psu/psu.kicad_sch`.
2. Start the Simulator and click Run (the `.tran 5u 35m 0 10u uic` directive is
   already in the schematic). If you use the analysis dialog, choose Transient
   with stop time 35 ms.
3. Probe `/ +5V`, `/ 5V_SERVO`, `/ 5V_ESP`, `/ 5V_LED`, `/ VIN` and
   `/ VIN_SW` (shown with a leading `/` in the SPICE netlist).

With no external loads (only the status LEDs) the simulation gives **4.984 V**
on +5V and about 12.0 V on VIN and VIN_SW. Add a load resistor between a 5 V
branch and GND to test loading. For example 5 Ω on `5V_SERVO` ≈ 1 A,
12.5 Ω on `5V_ESP` ≈ 0.4 A, 10 Ω on `5V_LED` ≈ 0.5 A.

### KiCad simulation models

`psu_kicad.lib` (in this folder) is attached to the schematic symbols with the
`Sim.Device`, `Sim.Library`, `Sim.Name` and `Sim.Pins` fields:

| Symbol | Model | Notes |
|---|---|---|
| U2 | `AP64500_KICAD` | averaged AP64500 5 V buck: internal 4 ms soft start, gm = 0.15 mS, current loop 11.24 A/V (2 µs lag); feedback divider R2/R3 gives 4.984 V; RT/CLK pin (C4 = 200 kΩ) is not modelled |
| F1 | `FUSE_4A` | 20 mΩ series resistance |
| Q1 | `PMOS_REVPROT` | 15 mΩ on-resistance (gate network not simulated) |
| SW1–SW4 | `SW_SPDT_KICAD` | EG1218 slide switch, **ON position only**: pin 1–2 closed 50 mΩ, pin 3 open (1 GΩ). On the board the switches only pull the Q2–Q5 gates to GND (R11–R14 = 100 kΩ, about 0.05–0.12 mA); they carry no load current |
| D2–D6 | `LED_GREEN` | green status LED diode model, Vf ≈ 2.05 V at 2 mA |
| R6–R10 | built-in resistor | value = resistance (`4.7k`, `1.5k`) |
| Vin1 | built-in DC source | 12 V DC |

The schematic uses `(exclude_from_sim yes)` on `U1`, `J1`–`J6`, `D1` and `R5`,
because they are connectors/loads/antenna or are not needed for the
power-output simulation. Capacitors whose visible value has a voltage rating
(for example `22uF/25V`) have hidden `Sim.Params` values (`c=22u`) so the SPICE
netlist gets a valid number.

Check of the exported netlist (`kicad-cli sch export netlist --format spice`,
then ngspice with `.tran 5u 35m 0 10u uic` and node names without `/`):
VIN ≈ 12.0 V, +5V = 4.984 V, branches ≈ 4.984 V, 12 V input current 5.7 mA
(buck bias + the five status LEDs).

> On macOS, KiCad's simulator may print messages about `spinit`, `CMdevNum` and
> `ivlng.so`/`ivlng.vpi`. This is a known KiCad macOS bundle issue and does not
> stop analog simulation.

### Model limits

These are simplified averaged models, **not** vendor switching models. They
verify DC regulation, soft-start, feedback divider, load steps, switch drops
and LED currents. They do not model switching ripple, EMI, cycle-by-cycle
current limit, the OFF state of the switches, or exact loop stability. `Q1`'s
gate/zener and `D1` are simplified out.

## Standalone ngspice testbench with load steps

Run from this folder:

```sh
ngspice -b -o sim.log psu_sim.cir
python3 plot_sim.py          # needs numpy + matplotlib; writes psu_sim_plot.png
```

Files:
- `psu_sim.cir`: standalone testbench with assumed loads, load pulse, MOSFET
  switches and LEDs.
- `psu_models.lib`: averaged models used by the standalone testbench
  (`AP64500_AVG`, `LED_GREEN`, `SW_SPDT_KICAD`).
- `psu_kicad.lib`: models used by the KiCad schematic.
- `psu_sim_plot.png`: startup, load-step, current and LED-current plots.
- `psu_sim_data.txt`: raw waveform data.
- `sim.log`: ngspice log and measured values.

## Assumed loads in the standalone testbench (rev 3)

| Branch | Nominal | Peak pulse | Notes |
|---|---|---|---|
| `5V_SERVO` (Q3, 17.2 mΩ) | 1.0 A | 3.0 A (20–25 ms) | 2 servos |
| `5V_ESP` (Q4, 105 mΩ) | 0.4 A | 0.4 A | ESP32 DevKit |
| `5V_LED` (Q5, 105 mΩ) | 0.5 A | 0.5 A | WS2812 strip |
| Total +5V (buck output) | 1.9 A | 3.85 A | incl. about 8 mA of status LEDs |

## Model (V3 fixes)

- `U2` = `AP64500_AVG`: internal 4 ms soft start (no external SS cap; C4 is the
  200 kΩ RT resistor and is not modelled), gm = 0.15 mS, current loop
  11.24 A/V (0.089 V/A), 2 µs lag, input current = power balance × 1.10.
- Loop compensation: R4 = 47 kΩ, C5 = 2.2 nF (was 15.8 kΩ / 2.7 nF).
- Load path: F1 20 mΩ, Q1 and Q2 (IPD50P04P4L11ATMA2) 10.6 mΩ each, Q3 17.2 mΩ,
  Q4/Q5 (MMFTP3334K) 105 mΩ. The EG1218 switches only drive the gates and are
  not in the load path.
- C9 = 1000 µF, ESR 50 mΩ; C6–C8 = 3 × 22 µF, ESR 5 mΩ each.

## Results (ngspice, 35 ms transient with load pulse)

| Quantity | Value |
|---|---|
| `+5V` nominal | **4.984 V** |
| `+5V` startup peak / time to 4.9 V | 5.027 V / 3.94 ms (4 ms internal soft start) |
| `+5V` trough at servo pulse (3.85 A) | 4.911 V, recovers to 4.984 V |
| `5V_SERVO` nominal / at 3 A pulse | 4.967 V / 4.861 V (peak avg 4.933 V) |
| `5V_ESP` nominal / min at pulse | 4.942 V / 4.870 V |
| `5V_LED` nominal / min at pulse | 4.932 V / 4.860 V |
| 12 V input current nominal / peak | 0.868 A / 1.772 A |
| 5 V output current nominal / peak | 1.890 A / 3.850 A |
| Status LED currents D2 / D3 / D4 / D5 / D6 | 2.10 / 1.94 / 1.90 / 1.90 / 1.91 mA |

The drop on each switched branch is the MOSFET on-resistance at the branch
current (Q3: 52 mV at 3 A; Q4: 42 mV at 0.4 A; Q5: 52 mV at 0.5 A; Q1 + Q2:
18 mV at 0.87 A, 37 mV at 1.77 A). The 4 A fuse gives margin over the 1.77 A
peak input current.

## Schematic note

`R1` (10 kΩ, Q1 gate resistor) is connected from `Q1_GATE` to `GND` as a
pull-down; `D1` clamps `Vgs` to 12 V. Without the pull-down, Q1 would stay OFF
(only its body diode would conduct). `D2` (12 V LED) is in front of the main
switch `Q2`; `D5` is one LED for both servos on `5V_SERVO`.
