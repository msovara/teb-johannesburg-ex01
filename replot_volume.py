"""Redraw the district figures in W and kWh per m³ from the saved TEB output.

The model values are W per m² of building footprint. Dividing by the roof
height converts heating and cooling to a building volume. Canyon temperature
and the district sensible-heat flux are left unchanged.
"""

import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

OUT = Path(os.environ.get("TEB_EX01_OUT", Path.home() / "teb-ex01-outputs"))
RUNS = Path(os.environ.get(
    "TEB_DISTRICT_RUNS",
    Path.home() / "teb-jhb-runs" / "runs" / "districts",
))
HEIGHT = {"northern-suburb": 6.0, "township": 4.0, "inner-city": 24.0}
TITLES = {"northern-suburb": "Northern suburb", "township": "Township", "inner-city": "Inner city"}
CASE_ORDER = ["baseline", "brighter_roof", "narrower_street", "natural_ventilation"]
CASE_LABELS = {
    "baseline": "Control",
    "brighter_roof": "Brighter roof",
    "narrower_street": "Narrower street",
    "natural_ventilation": "Natural ventilation",
}
CASE_COLOR = {
    "baseline": "#222222",
    "brighter_roof": "#e6550d",
    "narrower_street": "#6a51a3",
    "natural_ventilation": "#31a354",
}
DISTRICT_COLOR = {
    "northern-suburb": "#2b8cbe",
    "township": "#e6550d",
    "inner-city": "#6a51a3",
}
OFFSET = pd.Timedelta(2, unit="h")
WEEKS = {
    "hot": (pd.Timestamp("2019-10-18"), pd.Timestamp("2019-10-25")),
    "cold": (pd.Timestamp("2019-07-01"), pd.Timestamp("2019-07-08")),
}


def style_axes(ax):
    ax.grid(True, alpha=0.3)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


def load_case(district_id, case_id):
    path = RUNS / district_id / case_id / "output" / "TEB_output_b1_c1.csv"
    frame = pd.read_csv(path, sep=";", usecols=["time", "T_CANYON", "H_TOWN", "HVAC_HEAT", "HVAC_COOL"])
    frame["time"] = pd.to_datetime(frame["time"]) + OFFSET
    frame = frame.set_index("time")
    height = HEIGHT[district_id]
    frame["T_CANYON"] = frame["T_CANYON"] - 273.15
    frame["HVAC_HEAT_Wm3"] = frame["HVAC_HEAT"] / height
    frame["HVAC_COOL_Wm3"] = frame["HVAC_COOL"] / height
    return frame


plt.rcParams.update({"font.size": 11, "axes.titlesize": 12, "axes.labelsize": 11})
district_dir = OUT / "districts"
figure_dir = OUT / "figures"
figure_dir.mkdir(parents=True, exist_ok=True)

energy = pd.read_csv(district_dir / "energy_kWh_m2.csv")
energy["height_m"] = energy["district"].map(HEIGHT)
for column in ("HVAC_HEAT", "HVAC_COOL", "total"):
    energy[f"{column}_kWh_m3"] = energy[column] / energy["height_m"]
energy[["district", "case", "height_m", "HVAC_HEAT_kWh_m3", "HVAC_COOL_kWh_m3", "total_kWh_m3"]].to_csv(
    district_dir / "energy_kWh_m3.csv", index=False)

monthly = pd.read_csv(district_dir / "monthly_means.csv")
monthly["height_m"] = monthly["district"].map(HEIGHT)
monthly["HVAC_HEAT_Wm3"] = monthly["HVAC_HEAT"] / monthly["height_m"]
monthly["HVAC_COOL_Wm3"] = monthly["HVAC_COOL"] / monthly["height_m"]
monthly.to_csv(district_dir / "monthly_means.csv", index=False)

district_ids = list(HEIGHT)
x = np.arange(len(district_ids))
width = 0.18
fig, axes = plt.subplots(1, 2, figsize=(10.8, 4.4), sharey=False)
for ax, column, title in zip(axes, ["HVAC_HEAT_kWh_m3", "HVAC_COOL_kWh_m3"], ["Heating", "Cooling"]):
    for i, case_id in enumerate(CASE_ORDER):
        values = [
            energy.loc[(energy.district == district_id) & (energy.case == case_id), column].iloc[0]
            for district_id in district_ids
        ]
        ax.bar(x + (i - 1.5) * width, values, width, label=CASE_LABELS[case_id], color=CASE_COLOR[case_id])
    ax.set_xticks(x)
    ax.set_xticklabels([TITLES[key] for key in district_ids])
    ax.set_title(title)
    ax.set_ylabel("kWh/m³ of building")
    style_axes(ax)
axes[0].legend(frameon=False, fontsize=8, loc="upper left")
fig.suptitle("Johannesburg 2019 building energy per cubic metre", y=1.02)
fig.tight_layout()
fig.savefig(figure_dir / "annual_energy.png", bbox_inches="tight")
plt.close(fig)

month_labels = ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"]
month_fields = [
    ("T_CANYON", "Canyon air temperature (°C)"),
    ("H_TOWN", "Sensible heat flux (W/m² of district)"),
    ("HVAC_HEAT_Wm3", "Heating power (W/m³ of building)"),
    ("HVAC_COOL_Wm3", "Cooling power (W/m³ of building)"),
]
fig, axes = plt.subplots(4, 1, figsize=(8.2, 9.2), sharex=True)
for ax, (field, ylabel) in zip(axes, month_fields):
    for district_id in district_ids:
        part = monthly[(monthly.district == district_id) & (monthly.case == "baseline")]
        ax.plot(part["month"], part[field], marker="o", ms=3.5, lw=1.8,
                color=DISTRICT_COLOR[district_id], label=TITLES[district_id])
    ax.set_ylabel(ylabel, fontsize=9)
    style_axes(ax)
    if field.startswith("HVAC"):
        ax.set_ylim(bottom=0)
axes[0].legend(frameon=False, ncol=3, fontsize=9)
axes[-1].set_xticks(range(1, 13))
axes[-1].set_xticklabels(month_labels)
axes[0].set_title("Control districts, monthly means, local standard time")
fig.tight_layout()
fig.savefig(figure_dir / "monthly_baselines.png", bbox_inches="tight")
plt.close(fig)

week_fields = [
    ("T_CANYON", "Canyon air temperature (°C)"),
    ("H_TOWN", "Sensible heat flux (W/m²)"),
    ("HVAC_HEAT_Wm3", "Heating power (W/m³)"),
    ("HVAC_COOL_Wm3", "Cooling power (W/m³)"),
]
for district_id in district_ids:
    cases = {case_id: load_case(district_id, case_id) for case_id in CASE_ORDER}
    for week_name, (week_start, week_end) in WEEKS.items():
        fig, axes = plt.subplots(4, 1, figsize=(9.2, 8.4), sharex=True)
        for ax, (field, ylabel) in zip(axes, week_fields):
            for case_id in CASE_ORDER:
                part = cases[case_id].loc[week_start:week_end]
                ax.plot(part.index, part[field], lw=1.2, color=CASE_COLOR[case_id], label=CASE_LABELS[case_id])
            ax.set_ylabel(ylabel, fontsize=9)
            style_axes(ax)
            if field.startswith("HVAC"):
                ax.set_ylim(bottom=0)
        axes[0].legend(frameon=False, ncol=4, fontsize=8)
        axes[0].set_title(
            f"{TITLES[district_id]}, {week_start:%d %b} to {week_end - pd.Timedelta(days=1):%d %b %Y}"
        )
        fig.autofmt_xdate()
        fig.tight_layout()
        fig.savefig(figure_dir / f"{district_id}_{week_name}_week.png", bbox_inches="tight")
        plt.close(fig)

print(energy[["district", "case", "HVAC_HEAT_kWh_m3", "HVAC_COOL_kWh_m3", "total_kWh_m3"]].round(2).to_string(index=False))
print("saved", figure_dir)
