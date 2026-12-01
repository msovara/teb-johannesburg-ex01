"""Run TEB-MSU Exercise 1 for the course Johannesburg district and save the outputs.

Uses the hypothetical low-rise residential namelist shipped in
Ex01_Getting_started.ipynb, hourly ERA5 for 2019, and the four course cases:
baseline, brighter roof, narrower street, and natural ventilation.
"""

import os
import shutil
import sys
from pathlib import Path

import pandas as pd

COURSE = Path(os.environ.get("TEB_COURSE", Path.home() / "TEB-training-SAR-2026"))
OUT = Path(os.environ.get("TEB_EX01_OUT", Path.home() / "teb-ex01-outputs"))
os.environ.setdefault("TEB_SCHOOL_WORK", str(Path.home() / "teb-jhb-work"))

os.chdir(COURSE / "exercises")
sys.path.insert(0, str(COURSE / "exercises"))

from helpers.analysis import HVAC, intervals
from helpers.model import DIAGNOSTICS, run_case, setup
from helpers.sites import era5_city_file, read_city, site_from_coordinates

WORK, EXE = setup()

from output_utils import compare_experiments_plotly, preview_output_plotly

DATA = COURSE / "data"
WEATHER = {
    **read_city(DATA, "ZA-Johannesburg"),
    "source": "netcdf",
    "start": "2019-01-01",
    "end": "2020-01-01",
}
START = pd.Timestamp(WEATHER["start"])
END = pd.Timestamp(WEATHER["end"])
site = site_from_coordinates(WEATHER["lat"], WEATHER["lon"])
offset = pd.Timedelta(site["utc"], unit="h")
RUNS_DIR = WORK / "runs" / "fromERA5" / WEATHER["site_id"]

from forcing_ERA5 import point_forcing

point_file = era5_city_file(DATA, WEATHER["site_id"])
weather = point_forcing(point_file, START, END, latitude=site["lat"], longitude=site["lon"])
print(WEATHER["city"], point_file, site, "nodes", len(weather))

district = {
    "tebopts": {
        "teb_lgarden": True,
        "teb_ctype_natvent": "NONE",
    },
    "tebparams": {
        "urb_h_bld": 6.0,
        "urb_h2w": 0.40,
        "urb_fr_bld": 0.35,
        "fr_garden": 0.25,
        "urb_alb_rf_so": 0.25,
        "urb_alb_wl_so": 0.30,
        "urb_alb_rd_so": 0.10,
        "urb_d_wl": [0.001, 0.098, 0.132, 0.098, 0.001],
        "urb_hcap_wl": 1.58e6,
        "urb_hcap_rf": 1.58e6,
        "urb_hcon_wl": 1.15,
        "urb_hcon_rf": 1.15,
        "teb_frac_gz": 0.20,
        "teb_theat_target": 292.15,
        "teb_tcool_target": 298.15,
        "teb_bem_cop": 2.5,
    },
}
params = district["tebparams"]

cases = {
    "baseline": ({}, {}),
    "brighter_roof": ({}, {"urb_alb_rf_so": min(1.0, params["urb_alb_rf_so"] + 0.40)}),
    "narrower_street": ({}, {"urb_h2w": 2 * params["urb_h2w"]}),
    "natural_ventilation": ({"teb_ctype_natvent": "AUTO"}, {}),
}
columns = [
    *DIAGNOSTICS, "TI_BLD", "T_ROOF1", "T_WALLA1", "T_WALLB1",
    "U_CAN_PED", "U_CAN_10M", "WIND_TOP", "MRT_ROOF", "Forc_TA", "Forc_WIND",
]
runs = {}
for name, (options, changes) in cases.items():
    print(f"running {name}", flush=True)
    runs[name] = run_case(
        WORK, EXE, name, weather, site,
        opts={**district["tebopts"], **options},
        params={**params, **changes},
        columns=columns,
        runs_dir=RUNS_DIR,
        quiet=True,
    )

rows = {}
for name, run in runs.items():
    samples = run[HVAC]
    power = (samples + samples.shift(1)) / 2
    power.iloc[0] = samples.iloc[0]
    hourly_power = intervals(power, START, END)
    rows[name] = hourly_power.sum() / 1000
energy = pd.DataFrame(rows).T
energy["total"] = energy.sum(axis=1)
energy.index.name = "configuration"
change = energy.subtract(energy.loc["baseline"])

OUT.mkdir(parents=True, exist_ok=True)
energy.to_csv(OUT / "01_energy_kWh_m2.csv")
change.to_csv(OUT / "01_energy_change_kWh_m2.csv")

monthly_rows = []
for name, run in runs.items():
    local = run[["T_CANYON", "H_TOWN", "HVAC_HEAT", "HVAC_COOL"]].copy()
    local["T_CANYON"] = local["T_CANYON"] - 273.15
    local = local.shift(freq=offset)
    grouped = local.groupby(local.index.month).mean()
    grouped.insert(0, "configuration", name)
    grouped.index.name = "month"
    monthly_rows.append(grouped.reset_index())
pd.concat(monthly_rows, ignore_index=True).to_csv(OUT / "01_monthly_means.csv", index=False)

case_dir = Path(runs["baseline"].attrs["case"])
for filename in ("params.nml", "forcing.nml"):
    shutil.copy(case_dir / filename, OUT / f"baseline_{filename}")
(OUT / "teb_revision.txt").write_text(
    f"executable: {EXE}\nbaseline case: {case_dir}\n",
    encoding="utf-8",
)

control_output = runs["baseline"].shift(freq=offset)
temperature_columns = [
    name for name in control_output
    if name.startswith(("T_", "MRT_")) or name in ("TI_BLD", "Forc_TA")
]
control_output[temperature_columns] = control_output[temperature_columns].sub(273.15)
control_fig = preview_output_plotly(control_output)
control_fig.update_yaxes(
    title_text="Temperature (°C)", selector=lambda axis: axis.title.text == "Temperature (K)",
)
control_fig.update_layout(legend_itemclick="toggle", legend_itemdoubleclick="toggleothers")
control_fig.update_xaxes(title_text=f"Local standard time (UTC{site['utc']:+g})")
control_fig.write_html(OUT / "baseline_preview.html", include_plotlyjs="cdn")

comparison_columns = ["T_CANYON", "H_TOWN", "HVAC_HEAT", "HVAC_COOL"]
experiments = {
    ("Control" if name == "baseline" else name.replace("_", " ").capitalize()):
        run[comparison_columns].assign(T_CANYON=run["T_CANYON"] - 273.15).shift(freq=offset)
    for name, run in runs.items()
}
comparison_fig = compare_experiments_plotly(
    experiments,
    subplots_config=[
        {"variables": ["T_CANYON"], "title": "Canyon air temperature", "ylabel": "Temperature (°C)"},
        {"variables": ["H_TOWN"], "title": "Sensible heat flux", "ylabel": "W/m² of district"},
        {"variables": ["HVAC_HEAT"], "title": "Heating power", "ylabel": "W/m² of building footprint"},
        {"variables": ["HVAC_COOL"], "title": "Cooling power", "ylabel": "W/m² of building footprint"},
    ],
)
comparison_fig.update_xaxes(title_text=f"Local standard time (UTC{site['utc']:+g})")
comparison_fig.write_html(OUT / "comparison.html", include_plotlyjs="cdn")

print(energy.round(2).to_string())
print(change.round(2).to_string())
print("saved", OUT)
