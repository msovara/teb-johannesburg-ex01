"""Redraw the Exercise 3a figures from the saved summary tables."""

import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

OUT = Path(os.environ.get("TEB_EX01_OUT", Path(__file__).resolve().parent / "outputs")) / "ex03"
annual_all = pd.read_csv(OUT / "annual.csv")
cycles = pd.read_csv(OUT / "monthly_cycle.csv")
periods = pd.read_csv(OUT / "period_means.csv")
if "month" not in cycles.columns:
    cycles = cycles.rename(columns={cycles.columns[0]: "month"})
    cycles.to_csv(OUT / "monthly_cycle.csv", index=False)

DISTRICTS = {
    "northern-suburb": "Northern suburb",
    "township": "Township",
    "inner-city": "Inner city",
}
DISTRICT_COLOR = {
    "northern-suburb": "#2b8cbe",
    "township": "#e6550d",
    "inner-city": "#6a51a3",
}
month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
figure_dir = OUT / "figures"
figure_dir.mkdir(exist_ok=True)
plt.rcParams.update({"font.size": 11, "axes.titlesize": 12, "axes.labelsize": 11})

fig, axes = plt.subplots(3, 1, figsize=(9.2, 8.4), sharex=True)
cycle_all = cycles[cycles.window == "all"]
for ax, field, ylabel in zip(
    axes,
    ("HVAC_HEAT_m3", "HVAC_COOL_m3", "T_forcing_C"),
    ("Heating (kWh/m³)", "Cooling (kWh/m³)", "ERA5 air temperature (°C)"),
):
    if field == "T_forcing_C":
        frame = cycle_all[cycle_all.district == "northern-suburb"]
        ax.plot(frame["month"], frame[field], color="#825021", marker="o", ms=3.5, lw=1.3, label="ERA5 air temperature")
    else:
        for district_id, title in DISTRICTS.items():
            frame = cycle_all[cycle_all.district == district_id]
            ax.plot(frame["month"], frame[field], color=DISTRICT_COLOR[district_id], marker="o", ms=3.5, lw=1.3,
                    label=title)
    ax.set_ylabel(ylabel, fontsize=9)
    ax.legend(frameon=False, fontsize=8, ncol=3)
axes[0].set_title("Mean annual cycle, 1981–2024")
axes[-1].set_xticks(range(1, 13), month_names)
axes[-1].set_xlabel("Month")
fig.tight_layout()
fig.savefig(figure_dir / "monthly_cycle.png", bbox_inches="tight")
plt.close(fig)

fig, axes = plt.subplots(2, 1, figsize=(9.2, 6.2), sharex=True)
for ax, field, ylabel in zip(
    axes,
    ("HVAC_HEAT_m3", "HVAC_COOL_m3"),
    ("Heating change (kWh/m³)", "Cooling change (kWh/m³)"),
):
    for district_id, title in DISTRICTS.items():
        early = cycles[(cycles.district == district_id) & (cycles.window == "early")].set_index("month")
        late = cycles[(cycles.district == district_id) & (cycles.window == "late")].set_index("month")
        ax.plot(early.index, (late[field] - early[field]).to_numpy(), color=DISTRICT_COLOR[district_id],
                marker="o", ms=3.5, lw=1.3, label=title)
    ax.axhline(0, color="#bdbdbd", lw=0.8)
    ax.set_ylabel(ylabel, fontsize=9)
    ax.legend(frameon=False, fontsize=8, ncol=3)
axes[0].set_title(f"Later minus earlier month, {periods.late.iloc[0]} minus {periods.early.iloc[0]}")
axes[-1].set_xticks(range(1, 13), month_names)
axes[-1].set_xlabel("Month")
fig.tight_layout()
fig.savefig(figure_dir / "monthly_change.png", bbox_inches="tight")
plt.close(fig)
print("wrote", figure_dir)
