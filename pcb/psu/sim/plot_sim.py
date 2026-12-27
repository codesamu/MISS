#!/usr/bin/env python3
"""Plot ngspice output from psu_sim_data.txt (run psu_sim.cir first)."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Columns written by ngspice wrdata:
# time  v(out5)  v(out3)  i(Vin1)  i(Vsen5)
d = np.loadtxt("psu_sim_data.txt", skiprows=1)
t_ms = d[:, 0] * 1e3
v5 = d[:, 1]
v3 = d[:, 2]
i12 = -d[:, 3]      # sign: ngspice reports negative when source delivers current
i5 = d[:, 4]

fig, ax = plt.subplots(2, 2, figsize=(12, 7.5), dpi=150)
fig.suptitle("PSU simulation: 12 V in, 5 V buck, 3.3 V LDO (averaged models)", fontsize=12)

# 1) Startup
m = t_ms <= 5
ax[0, 0].plot(t_ms[m], v5[m], label="+5V")
ax[0, 0].plot(t_ms[m], v3[m], label="+3.3V")
ax[0, 0].set_title("Startup (0-5 ms)")
ax[0, 0].set_xlabel("Time (ms)")
ax[0, 0].set_ylabel("Voltage (V)")
ax[0, 0].set_ylim(0, 5.6)
ax[0, 0].grid(True, alpha=0.3)
ax[0, 0].legend()

# 2) Load-step zoom
m = (t_ms >= 15) & (t_ms <= 28)
ax[0, 1].plot(t_ms[m], v5[m], color="tab:blue", label="+5V")
ax[0, 1].set_title("Load transient (15-28 ms): +5V")
ax[0, 1].set_xlabel("Time (ms)")
ax[0, 1].set_ylabel("+5V (V)", color="tab:blue")
ax[0, 1].set_ylim(4.90, 5.02)
ax[0, 1].grid(True, alpha=0.3)
ax2 = ax[0, 1].twinx()
ax2.plot(t_ms[m], v3[m], color="tab:orange", label="+3.3V")
ax2.set_ylabel("+3.3V (V)", color="tab:orange")
ax2.set_ylim(3.24, 3.34)
ax[0, 1].axvspan(20, 25, color="grey", alpha=0.12, label="5V load peak")
ax[0, 1].axvspan(18, 20, color="red", alpha=0.08, label="3.3V load peak")
ax[0, 1].legend(loc="lower left", fontsize=8)

# 3) Load currents
m = (t_ms >= 15) & (t_ms <= 28)
ax[1, 0].plot(t_ms[m], i5[m], label="+5V output current")
ax[1, 0].plot(t_ms[m], i12[m], label="12 V input current")
ax[1, 0].set_title("Currents during load pulses")
ax[1, 0].set_xlabel("Time (ms)")
ax[1, 0].set_ylabel("Current (A)")
ax[1, 0].set_ylim(0, 4.6)
ax[1, 0].grid(True, alpha=0.3)
ax[1, 0].legend()

# 4) Full run
ax[1, 1].plot(t_ms, i12, label="12 V input current")
ax[1, 1].set_title("12 V input current, full run")
ax[1, 1].set_xlabel("Time (ms)")
ax[1, 1].set_ylabel("Current (A)")
ax[1, 1].set_ylim(0, 2.2)
ax[1, 1].grid(True, alpha=0.3)
ax[1, 1].legend()

plt.tight_layout(rect=[0, 0, 1, 0.96])
plt.savefig("psu_sim_plot.png")
print("saved psu_sim_plot.png")
