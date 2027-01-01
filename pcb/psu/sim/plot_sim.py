#!/usr/bin/env python3
"""Plot ngspice output from psu_sim_data.txt (run psu_sim.cir first)."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Columns written by ngspice wrdata:
# time  v(out5)  v(out_servo)  v(out_esp)  v(out_led)  i(Vin1)  i(Vsen5)
# i(Vd2)  i(Vd3)  i(Vd4)  i(Vd5)  i(Vd6)
d = np.loadtxt("psu_sim_data.txt", skiprows=1)
t_ms = d[:, 0] * 1e3
v5 = d[:, 1]
v_srv = d[:, 2]
v_esp = d[:, 3]
v_led = d[:, 4]
i12 = -d[:, 5]      # sign: ngspice reports negative when source delivers current
i5 = d[:, 6]
i_leds = [d[:, 7], d[:, 8], d[:, 9], d[:, 10], d[:, 11]]
led_names = ["D2 12V", "D3 5V", "D4 WS", "D5 SERVO", "D6 ESP32"]

fig, ax = plt.subplots(2, 2, figsize=(12, 7.5), dpi=150)
fig.suptitle("PSU simulation (rev 3, V3 fixes): 12 V in, Q1/Q2 main, AP64500 5 V buck (R4 47k, C5 2.2nF), Q3/Q4/Q5 load switches, 5 status LEDs (averaged models)", fontsize=11)

# 1) Startup
m = t_ms <= 5
ax[0, 0].plot(t_ms[m], v5[m], label="+5V")
ax[0, 0].plot(t_ms[m], v_srv[m], label="5V_SERVO (Q3)")
ax[0, 0].plot(t_ms[m], v_esp[m], label="5V_ESP (Q4)")
ax[0, 0].plot(t_ms[m], v_led[m], label="5V_LED (Q5)")
ax[0, 0].set_title("Startup (0-5 ms)")
ax[0, 0].set_xlabel("Time (ms)")
ax[0, 0].set_ylabel("Voltage (V)")
ax[0, 0].set_ylim(0, 5.6)
ax[0, 0].grid(True, alpha=0.3)
ax[0, 0].legend(fontsize=8)

# 2) Load-step zoom
m = (t_ms >= 15) & (t_ms <= 28)
ax[0, 1].plot(t_ms[m], v5[m], color="tab:blue", label="+5V")
ax[0, 1].set_title("Load transient (15-28 ms): +5V and 5V_SERVO")
ax[0, 1].set_xlabel("Time (ms)")
ax[0, 1].set_ylabel("+5V (V)", color="tab:blue")
ax[0, 1].set_ylim(4.90, 5.02)
ax[0, 1].grid(True, alpha=0.3)
ax2 = ax[0, 1].twinx()
ax2.plot(t_ms[m], v_srv[m], color="tab:orange", label="5V_SERVO")
ax2.set_ylabel("5V_SERVO (V)", color="tab:orange")
ax2.set_ylim(4.80, 5.02)
ax[0, 1].axvspan(20, 25, color="grey", alpha=0.12, label="servo load peak")
ax[0, 1].legend(loc="lower left", fontsize=8)

# 3) Load currents
m = (t_ms >= 15) & (t_ms <= 28)
ax[1, 0].plot(t_ms[m], i5[m], label="+5V output current")
ax[1, 0].plot(t_ms[m], i12[m], label="12 V input current")
ax[1, 0].set_title("Currents during load pulse")
ax[1, 0].set_xlabel("Time (ms)")
ax[1, 0].set_ylabel("Current (A)")
ax[1, 0].set_ylim(0, 4.6)
ax[1, 0].grid(True, alpha=0.3)
ax[1, 0].legend()

# 4) Status LED currents
m = (t_ms >= 15) & (t_ms <= 28)
for cur, nm in zip(i_leds, led_names):
    ax[1, 1].plot(t_ms[m], -cur[m] * 1e3, label=nm)
ax[1, 1].set_title("Status LED currents")
ax[1, 1].set_xlabel("Time (ms)")
ax[1, 1].set_ylabel("LED current (mA)")
ax[1, 1].set_ylim(0, 3.5)
ax[1, 1].grid(True, alpha=0.3)
ax[1, 1].legend(fontsize=8)

plt.tight_layout(rect=[0, 0, 1, 0.96])
plt.savefig("psu_sim_plot.png")
print("saved psu_sim_plot.png")
