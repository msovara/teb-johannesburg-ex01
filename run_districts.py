"""Run three Johannesburg districts through the Exercise 1 cases.

Each district uses the same 2019 ERA5 city point. Within a district the four
course cases change one thing at a time: control, brighter roof, narrower
street, and natural ventilation.

Heating and cooling leave the model in W per m² of building footprint. The
reported energy divides that value by the roof height, giving W and kWh per
m³ of building. Sensible heat flux stays in W per m² of district.
"""

import os
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

COURSE = Path(os.environ.get("TEB_COURSE", Path.home() / "TEB-training-SAR-2026"))
OUT = Path(os.environ.get("TEB_EX01_OUT", Path.home() / "teb-ex01-outputs"))
os.environ["TEB_SCHOOL_WORK"] = str(Path.home() / "teb-jhb-runs")

os.chdir(COURSE / "exercises")
sys.path.insert(0, str(COURSE / "exercises"))

from helpers.analysis import HVAC, intervals
from helpers.model import DIAGNOSTICS, run_case, setup
from helpers.sites import era5_city_file, read_city, site_from_coordinates

WORK, EXE = setup(
    repo=os.environ.get("TEB_MODEL_ROOT"),
    executable=os.environ.get("TEB_EXE"),
)

from forcing_ERA5 import point_forcing

DATA = COURSE / "data"
CITY = read_city(DATA, "ZA-Johannesburg")
START = pd.Timestamp("2019-01-01")
END = pd.Timestamp("2020-01-01")
site = site_from_coordinates(CITY["lat"], CITY["lon"])
offset = pd.Timedelta(site["utc"], unit="h")
point_file = era5_city_file(DATA, CITY["site_id"])
weather = point_forcing(point_file, START, END, latitude=site["lat"], longitude=site["lon"])
print(CITY["city"], site, "nodes", len(weather), flush=True)

COLUMNS = [
    *DIAGNOSTICS, "TI_BLD", "T_ROOF1", "T_WALLA1", "T_WALLB1",
    "U_CAN_PED", "U_CAN_10M", "WIND_TOP", "MRT_ROOF", "Forc_TA", "Forc_WIND",
]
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

THERMOSTAT = {
    "teb_theat_target": 292.15,
    "teb_tcool_target": 298.15,
    "teb_bem_cop": 2.5,
}
DISTRICTS = {
    "northern-suburb": {
        "title": "Northern suburb",
        "subtitle": "Open low-rise",
        "assumptions": (
            "Two storeys and a planted garden. Street width about 20 m. "
            "Plastered cavity brick walls and a concrete-tile roof."
        ),
        "tebopts": {"teb_lgarden": True, "teb_ctype_natvent": "NONE"},
        "tebparams": {
            "urb_h_bld": 6.0,
            "urb_h2w": 0.30,
            "urb_fr_bld": 0.28,
            "fr_garden": 0.42,
            "urb_alb_rf_so": 0.30,
            "urb_alb_wl_so": 0.40,
            "urb_alb_rd_so": 0.10,
            "urb_d_wl": [0.015, 0.110, 0.050, 0.110, 0.015],
            "urb_hcap_wl": 1.52e6,
            "urb_hcap_rf": 1.58e6,
            "urb_hcon_wl": 0.84,
            "urb_hcon_rf": 1.15,
            "teb_frac_gz": 0.15,
            **THERMOSTAT,
        },
    },
    "township": {
        "title": "Township",
        "subtitle": "Compact low-rise",
        "assumptions": (
            "Single storey. Street width about 8 m. Brick walls and a lighter roof. "
            "Small gardens, with most of the remainder paved."
        ),
        "tebopts": {"teb_lgarden": True, "teb_ctype_natvent": "NONE"},
        "tebparams": {
            "urb_h_bld": 4.0,
            "urb_h2w": 0.50,
            "urb_fr_bld": 0.48,
            "fr_garden": 0.12,
            "urb_alb_rf_so": 0.35,
            "urb_alb_wl_so": 0.30,
            "urb_alb_rd_so": 0.10,
            "urb_d_wl": [0.015, 0.110, 0.020, 0.110, 0.015],
            "urb_hcap_wl": 1.52e6,
            "urb_hcap_rf": 0.50e6,
            "urb_hcon_wl": 0.90,
            "urb_hcon_rf": 1.15,
            "teb_frac_gz": 0.10,
            **THERMOSTAT,
        },
    },
    "inner-city": {
        "title": "Inner city",
        "subtitle": "Compact mid-rise",
        "assumptions": (
            "Eight storeys, about 24 m, on a street about 16 m wide. "
            "Concrete walls and a flat concrete roof, with little planted ground."
        ),
        "tebopts": {"teb_lgarden": True, "teb_ctype_natvent": "NONE"},
        "tebparams": {
            "urb_h_bld": 24.0,
            "urb_h2w": 1.50,
            "urb_fr_bld": 0.55,
            "fr_garden": 0.05,
            "urb_alb_rf_so": 0.25,
            "urb_alb_wl_so": 0.30,
            "urb_alb_rd_so": 0.08,
            "urb_d_wl": [0.015, 0.020, 0.150, 0.020, 0.015],
            "urb_hcap_wl": 2.02e6,
            "urb_hcap_rf": 2.02e6,
            "urb_hcon_wl": 1.40,
            "urb_hcon_rf": 1.40,
            "teb_frac_gz": 0.30,
            **THERMOSTAT,
        },
    },
}


def case_changes(params):
    return {
        "baseline": ({}, {}),
        "brighter_roof": ({}, {"urb_alb_rf_so": min(1.0, params["urb_alb_rf_so"] + 0.40)}),
        "narrower_street": ({}, {"urb_h2w": 2 * params["urb_h2w"]}),
        "natural_ventilation": ({"teb_ctype_natvent": "AUTO"}, {}),
    }


def annual_kwh(run):
    samples = run[HVAC]
    power = (samples + samples.shift(1)) / 2
    power.iloc[0] = samples.iloc[0]
    return intervals(power, START, END).sum() / 1000


def local_frame(run):
    frame = run[["T_CANYON", "H_TOWN", "HVAC_HEAT", "HVAC_COOL"]].copy()
    frame["T_CANYON"] = frame["T_CANYON"] - 273.15
    frame.index = frame.index + offset
    return frame


def style_axes(ax):
    ax.grid(True, alpha=0.3)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


plt.rcParams.update({"font.size": 11, "axes.titlesize": 12, "axes.labelsize": 11})

energy_rows = []
monthly_rows = []
stored = {}
for district_id, district in DISTRICTS.items():
    params = district["tebparams"]
    runs_dir = WORK / "runs" / "districts" / district_id
    stored[district_id] = {}
    for case_id, (options, changes) in case_changes(params).items():
        print(f"running {district_id} {case_id}", flush=True)
        result = run_case(
            WORK, EXE, case_id, weather, site,
            opts={**district["tebopts"], **options},
            params={**params, **changes},
            columns=COLUMNS,
            runs_dir=runs_dir,
            quiet=True,
        )
        totals = annual_kwh(result)
        height = params["urb_h_bld"]
        energy_rows.append({
            "district": district_id,
            "case": case_id,
            "height_m": height,
            "HVAC_HEAT": totals["HVAC_HEAT"],
            "HVAC_COOL": totals["HVAC_COOL"],
            "total": totals.sum(),
            "HVAC_HEAT_kWh_m3": totals["HVAC_HEAT"] / height,
            "HVAC_COOL_kWh_m3": totals["HVAC_COOL"] / height,
            "total_kWh_m3": totals.sum() / height,
        })
        local = local_frame(result)
        local["HVAC_HEAT_Wm3"] = local["HVAC_HEAT"] / height
        local["HVAC_COOL_Wm3"] = local["HVAC_COOL"] / height
        stored[district_id][case_id] = local
        grouped = local.groupby(local.index.month).mean()
        grouped.insert(0, "district", district_id)
        grouped.insert(1, "case", case_id)
        grouped.index.name = "month"
        monthly_rows.append(grouped.reset_index())

energy = pd.DataFrame(energy_rows)
monthly = pd.concat(monthly_rows, ignore_index=True)
district_dir = OUT / "districts"
figure_dir = OUT / "figures"
district_dir.mkdir(parents=True, exist_ok=True)
figure_dir.mkdir(parents=True, exist_ok=True)
energy.to_csv(district_dir / "energy_kWh_m2.csv", index=False)
energy[["district", "case", "height_m", "HVAC_HEAT_kWh_m3", "HVAC_COOL_kWh_m3", "total_kWh_m3"]].to_csv(
    district_dir / "energy_kWh_m3.csv", index=False)
monthly.to_csv(district_dir / "monthly_means.csv", index=False)

parameter_rows = []
for district_id, district in DISTRICTS.items():
    row = {"district": district_id, "title": district["title"], "assumptions": district["assumptions"]}
    row.update(district["tebparams"])
    row["urb_d_wl"] = " ".join(f"{value:.3f}" for value in district["tebparams"]["urb_d_wl"])
    row["street_width_m"] = district["tebparams"]["urb_h_bld"] / district["tebparams"]["urb_h2w"]
    row["paved_fraction"] = 1 - district["tebparams"]["urb_fr_bld"] - district["tebparams"]["fr_garden"]
    parameter_rows.append(row)
pd.DataFrame(parameter_rows).to_csv(district_dir / "parameters.csv", index=False)

forcing_local = weather["Forc_TA"].copy()
forcing_local.index = forcing_local.index + offset
daily = forcing_local.resample("D").mean() - 273.15
rolling = daily.rolling("7D").mean()
hot_end = rolling.idxmax()
cold_end = rolling.idxmin()
weeks = {
    "hot": (hot_end - pd.Timedelta(days=6), hot_end + pd.Timedelta(days=1)),
    "cold": (cold_end - pd.Timedelta(days=6), cold_end + pd.Timedelta(days=1)),
}
(district_dir / "contrast_weeks.txt").write_text(
    "\n".join(f"{name}: {start:%Y-%m-%d} to {end - pd.Timedelta(days=1):%Y-%m-%d}" for name, (start, end) in weeks.items())
    + "\n",
    encoding="utf-8",
)

district_ids = list(DISTRICTS)
x = np.arange(len(district_ids))
width = 0.18
fig, axes = plt.subplots(1, 2, figsize=(10.8, 4.4), sharey=False)
for ax, column, title in zip(axes, ["HVAC_HEAT_kWh_m3", "HVAC_COOL_kWh_m3"], ["Heating", "Cooling"]):
    for i, case_id in enumerate(CASE_ORDER):
        values = [
            energy.loc[(energy.district == district_id) & (energy.case == case_id), column].iloc[0]
            for district_id in district_ids
        ]
        ax.bar(
            x + (i - 1.5) * width, values, width,
            label=CASE_LABELS[case_id], color=CASE_COLOR[case_id],
        )
    ax.set_xticks(x)
    ax.set_xticklabels([DISTRICTS[key]["title"] for key in district_ids])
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
                color=DISTRICT_COLOR[district_id], label=DISTRICTS[district_id]["title"])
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
    for week_name, (week_start, week_end) in weeks.items():
        fig, axes = plt.subplots(4, 1, figsize=(9.2, 8.4), sharex=True)
        for ax, (field, ylabel) in zip(axes, week_fields):
            for case_id in CASE_ORDER:
                part = stored[district_id][case_id].loc[week_start:week_end]
                ax.plot(part.index, part[field], lw=1.2, color=CASE_COLOR[case_id], label=CASE_LABELS[case_id])
            ax.set_ylabel(ylabel, fontsize=9)
            style_axes(ax)
            if field.startswith("HVAC"):
                ax.set_ylim(bottom=0)
        axes[0].legend(frameon=False, ncol=4, fontsize=8)
        title = DISTRICTS[district_id]["title"]
        axes[0].set_title(f"{title}, {week_start:%d %b} to {week_end - pd.Timedelta(days=1):%d %b %Y}")
        fig.autofmt_xdate()
        fig.tight_layout()
        fig.savefig(figure_dir / f"{district_id}_{week_name}_week.png", bbox_inches="tight")
        plt.close(fig)

print(energy[["district", "case", "HVAC_HEAT_kWh_m3", "HVAC_COOL_kWh_m3", "total_kWh_m3"]].round(2).to_string(index=False))
print("hot week", weeks["hot"][0].date(), weeks["cold"][0].date())
print("saved", figure_dir)
