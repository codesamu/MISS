# PSU simulation (12 V → 5 V → 3.3 V)

## Run in KiCad (schematic simulation)

1. Open `pcb/psu/psu.kicad_sch`.
2. Start the Simulator and click Run (the `.tran 5u 35m 0 10u uic` directive is
   already in the schematic). If you use the analysis dialog, choose Transient
   with stop time 35 ms.
3. Probe `/ +5V` and `/ +3V3` (shown as `/+5V` and `/+3V3` in the SPICE netlist).

With no external loads the simulation gives **4.984 V** on +5V and **3.300 V**
on +3V3. Add a load resistor between +5V and GND, or between +3V3 and GND, to
test loading. For example, 2.78 Ω on +5V ≈ 1.8 A; 33 Ω on +3V3 ≈ 0.1 A.

### KiCad simulation models

`psu_kicad.lib` (in this folder) is attached to the schematic symbols with the
`Sim.Device`, `Sim.Library`, `Sim.Name` and `Sim.Pins` fields:

| Symbol | Model | Notes |
|---|---|---|
| U2 | `AP64501_KICAD` | averaged 5 V buck; feedback divider R2/R3 gives 4.984 V |
| U3 | `AMS1117_33_KICAD` | averaged 3.3 V LDO |
| F1 | `FUSE_4A` | 20 mΩ series resistance |
| Q1 | `PMOS_REVPROT` | 15 mΩ on-resistance (gate network not simulated) |
| Vin1 | built-in DC source | 12 V DC |

The schematic uses `(exclude_from_sim yes)` on `U1`, `J1`, `J2`, `J3`, `J4`,
`D1` and `R5`, because they are connectors/loads/antenna or are not
needed for the power-output simulation. Capacitors whose visible value has a
voltage rating (for example `22uF/25V`) have hidden `Sim.Params` values
(`c=22u`) so the SPICE netlist gets a valid number.

> On macOS, KiCad's simulator may print messages about `spinit`, `CMdevNum` and
> `ivlng.so`/`ivlng.vpi`. This is a known KiCad macOS bundle issue and does not
> stop analog simulation. The real error was "No job defined", caused by the
> missing `.tran` directive and missing models. They are now added.

### Model limits

These are simplified averaged models, **not** vendor switching models. They
verify DC regulation, soft-start, feedback divider, load steps and approximate
input current. They do not model switching ripple, EMI, cycle-by-cycle current
limit, or exact loop stability. `Q1`'s gate/zener and `D1` are simplified out.

## Standalone ngspice testbench with load steps

Run from this folder:

```sh
ngspice -b -o sim.log psu_sim.cir
python3 plot_sim.py          # needs numpy + matplotlib; writes psu_sim_plot.png
```

Files:
- `psu_sim.cir`: standalone testbench with assumed loads and load pulses.
- `psu_models.lib`: averaged models used by the standalone testbench.
- `psu_kicad.lib`: models used by the KiCad schematic.
- `psu_sim_plot.png`: startup, load-step and current plots.
- `psu_sim_data.txt`: raw waveform data.
- `sim.log`: ngspice log and measured values.

## Assumed loads in the standalone testbench

| Rail | Nominal | Peak pulse |
|---|---|---|
| `+5V` (buck output, incl. LDO input) | 1.9 A | 4.09 A (20–25 ms) |
| `+3V3` (LDO output) | 0.1 A | 0.5 A (18–25 ms) |

## Results (ngspice, 35 ms transient with load pulses)

| Quantity | Value |
|---|---|
| `+5V` nominal | **4.984 V** |
| `+5V` startup peak | 5.001 V |
| `+5V` trough at 4.09 A load step | 4.961 V, recovers to 4.984 V |
| `+5V` startup time to 4.9 V | 1.57 ms |
| `+3V3` nominal at 0.1 A | **3.297 V** |
| `+3V3` trough at 0.5 A load step | 3.285 V, stays ~3.285 V at 0.5 A |
| `+3V3` startup time to 3.2 V | 1.35 ms |
| 12 V input current nominal / peak | 0.869 A / 1.878 A |
| 5 V output current nominal / peak | 1.898 A / 4.088 A |

The 4 A fuse gives margin over the 1.88 A peak input current.

## Schematic note

`R1` (10 kΩ, Q1 gate resistor) is connected from `Q1_GATE` to `GND` as a
pull-down; `D1` clamps `Vgs` to 12 V. Without the pull-down, Q1 would stay OFF
(only its body diode would conduct).
