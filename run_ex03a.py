"""Exercise 3a. Fixed Johannesburg districts over the ERA5 record.

Each control district from Exercise 1 is held fixed, including equipment and
thermostats. The weather is the supplied Johannesburg hourly ERA5 file. Annual
energy follows the course notebook: trapezoidal integration of hourly power,
complete UTC years only, in kWh per m² of building footprint. Dividing by roof
height gives the same integrals per m³.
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
OUT = Path(os.environ.get("TEB_EX01_OUT", Path.home() / "teb-ex01-outputs")) / "ex03"
os.environ["TEB_SCHOOL_WORK"] = str(Path.home() / "teb-jhb-runs")

os.chdir(COURSE / "exercises")
sys.path.insert(0, str(COURSE / "exercises"))

from helpers.model import run_case, setup
from helpers.sites import era5_city_file, read_city, site_from_coordinates

WORK, EXE = setup(
    repo=os.environ.get("TEB_MODEL_ROOT"),
    executable=os.environ.get("TEB_EXE"),
)

from forcing_ERA5 import point_forcing

DATA = COURSE / "data"
CITY = read_city(DATA, "ZA-Johannesburg")
site = site_from_coordinates(CITY["lat"], CITY["lon"])
point_file = era5_city_file(DATA, CITY["site_id"])

import xarray as xr

with xr.open_dataset(point_file, engine="netcdf4") as ds:
    time = ds["valid_time"]
    START = pd.Timestamp(time[0].values)
    END = pd.Timestamp(time[-1].values) - pd.Timedelta(hours=1)

weather = point_forcing(point_file, START, END, latitude=site["lat"], longitude=site["lon"])
print(CITY["city"], point_file, site, flush=True)
print(f"Simulation (UTC): {START} to {END} | Hourly intervals: {len(weather) - 1:,}", flush=True)

THERMOSTAT = {
    "teb_theat_target": 292.15,
    "teb_tcool_target": 298.15,
    "teb_bem_cop": 2.5,
}
DISTRICTS = {
    "northern-suburb": {
        "title": "Northern suburb",
        "height_m": 6.0,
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
        "height_m": 4.0,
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
        "height_m": 24.0,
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
DISTRICT_COLOR = {
    "northern-suburb": "#2b8cbe",
    "township": "#e6550d",
    "inner-city": "#6a51a3",
}
RUNS_DIR = Path.home() / "teb-jhb-runs" / "runs" / "fromERA5" / CITY["site_id"]
COLUMNS = ["HVAC_HEAT", "HVAC_COOL", "T_CANYON", "Forc_TA"]
HVAC = ["HVAC_HEAT", "HVAC_COOL"]


def annual_and_monthly(outputs, weather, height_m):
    step = weather.index[1] - weather.index[0]
    to_kwh = step.total_seconds() / 3_600_000
    power = outputs[HVAC]
    hourly = ((power + power.shift()) / 2).iloc[1:]
    hourly["Forc_TA"] = outputs.Forc_TA.iloc[1:]
    hourly.index = hourly.index - step

    first_snapshot, last_snapshot = outputs.index[[0, -1]]
    first_year = first_snapshot.year + int(first_snapshot > pd.Timestamp(first_snapshot.year, 1, 1))
    last_year = last_snapshot.year - 1
    if first_year > last_year:
        raise ValueError("No complete calendar year.")
    start = pd.Timestamp(first_year, 1, 1)
    stop = pd.Timestamp(last_year + 1, 1, 1)
    samples = power.loc[start:stop]
    if not samples.index.equals(pd.date_range(start, stop, freq=step)):
        raise ValueError(f"Expected complete hourly snapshots from {start} through {stop} UTC.")
    if samples.isna().any().any():
        raise ValueError("Annual integration requires heating and cooling at every snapshot.")

    by_year = hourly.loc[start:stop - step].resample("YS")
    annual = by_year[HVAC].sum() * to_kwh
    annual["total"] = annual.sum(axis=1)
    annual["T_forcing_C"] = by_year.Forc_TA.mean() - 273.15
    annual.index = pd.Index(annual.index.year, dtype="int64", name="year")
    for field in ("HVAC_HEAT", "HVAC_COOL", "total"):
        annual[f"{field}_m3"] = annual[field] / height_m

    energy = hourly[HVAC] * to_kwh
    energy["T_forcing_C"] = hourly.Forc_TA - 273.15
    grouped = energy.resample("MS")
    monthly = grouped.agg({"HVAC_HEAT": "sum", "HVAC_COOL": "sum", "T_forcing_C": "mean"})
    expected = (monthly.index + pd.offsets.MonthBegin() - monthly.index) / step
    monthly = monthly.loc[grouped.size() == expected].copy()
    for field in HVAC:
        monthly[f"{field}_m3"] = monthly[field] / height_m
    return annual, monthly


def decade_slope(years, values):
    slope, intercept = np.polyfit(years - years[0], values, 1)
    return float(slope * 10), float(intercept)


runs = {}
for district_id, district in DISTRICTS.items():
    print(f"running {district_id}", flush=True)
    runs[district_id] = run_case(
        WORK, EXE, f"history-{district_id}", weather, site,
        opts=district["tebopts"], params=district["tebparams"],
        columns=COLUMNS, quiet=True, runs_dir=RUNS_DIR,
    )
    print(f"finished {district_id}: {len(runs[district_id]):,} snapshots", flush=True)

annual_frames = []
monthly_frames = []
trend_rows = []
period_rows = []
cycle_rows = []
for district_id, district in DISTRICTS.items():
    annual, monthly = annual_and_monthly(runs[district_id], weather, district["height_m"])
    annual = annual.copy()
    annual.insert(0, "district", district_id)
    monthly = monthly.copy()
    monthly.insert(0, "district", district_id)
    annual_frames.append(annual.reset_index())
    monthly_frames.append(monthly.reset_index().rename(columns={"index": "month"}))

    years = annual.index.to_numpy()
    early, late = annual.iloc[:20], annual.iloc[-20:]
    fields = {
        "heating_m2": "HVAC_HEAT",
        "cooling_m2": "HVAC_COOL",
        "total_m2": "total",
        "heating_m3": "HVAC_HEAT_m3",
        "cooling_m3": "HVAC_COOL_m3",
        "total_m3": "total_m3",
        "T_forcing_C": "T_forcing_C",
    }
    trend = {"district": district_id, "first_year": int(years[0]), "last_year": int(years[-1]),
             "n_years": int(len(years)),
             "early": f"{early.index[0]}-{early.index[-1]}",
             "late": f"{late.index[0]}-{late.index[-1]}"}
    period = {"district": district_id, "early": trend["early"], "late": trend["late"]}
    for name, field in fields.items():
        per_decade, _ = decade_slope(years, annual[field].to_numpy())
        trend[f"{name}_per_decade"] = per_decade
        trend[f"{name}_std"] = float(annual[field].std(ddof=1))
        period[f"{name}_early"] = float(early[field].mean())
        period[f"{name}_late"] = float(late[field].mean())
        period[f"{name}_change"] = period[f"{name}_late"] - period[f"{name}_early"]
    trend_rows.append(trend)
    period_rows.append(period)

    for label, part in (("all", annual), ("early", early), ("late", late)):
        part_months = monthly[monthly.index.year.isin(part.index)]
        cycle = part_months.groupby(part_months.index.month)[["HVAC_HEAT", "HVAC_COOL", "HVAC_HEAT_m3", "HVAC_COOL_m3", "T_forcing_C"]].mean()
        cycle = cycle.reindex(range(1, 13))
        cycle.index.name = "month"
        cycle.insert(0, "district", district_id)
        cycle.insert(1, "window", label)
        cycle_rows.append(cycle.reset_index())

    print(district["title"], trend["early"], trend["late"], flush=True)
    print(
        f"  per decade m2: heat {trend['heating_m2_per_decade']:+.3f} "
        f"cool {trend['cooling_m2_per_decade']:+.3f} total {trend['total_m2_per_decade']:+.3f}",
        flush=True,
    )
    print(
        f"  per decade m3: heat {trend['heating_m3_per_decade']:+.3f} "
        f"cool {trend['cooling_m3_per_decade']:+.3f} total {trend['total_m3_per_decade']:+.3f}",
        flush=True,
    )
    print(
        f"  20-year change m2: heat {period['heating_m2_change']:+.3f} "
        f"cool {period['cooling_m2_change']:+.3f} total {period['total_m2_change']:+.3f} "
        f"T {period['T_forcing_C_change']:+.3f}",
        flush=True,
    )

OUT.mkdir(parents=True, exist_ok=True)
figure_dir = OUT / "figures"
figure_dir.mkdir(exist_ok=True)
annual_all = pd.concat(annual_frames, ignore_index=True)
monthly_all = pd.concat(monthly_frames, ignore_index=True)
trends = pd.DataFrame(trend_rows)
periods = pd.DataFrame(period_rows)
cycles = pd.concat(cycle_rows, ignore_index=True)
annual_all.to_csv(OUT / "annual.csv", index=False)
monthly_all.to_csv(OUT / "monthly.csv", index=False)
trends.to_csv(OUT / "trends.csv", index=False)
periods.to_csv(OUT / "period_means.csv", index=False)
cycles.to_csv(OUT / "monthly_cycle.csv", index=False)

plt.rcParams.update({"font.size": 11, "axes.titlesize": 12, "axes.labelsize": 11})
month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
month_col = "month" if "month" in cycles.columns else cycles.columns[0]

fig, axes = plt.subplots(3, 1, figsize=(9.2, 8.4), sharex=True)
panels = (
    ("HVAC_HEAT_m3", "Heating (kWh/m³)"),
    ("HVAC_COOL_m3", "Cooling (kWh/m³)"),
    ("T_forcing_C", "ERA5 air temperature (°C)"),
)
for ax, (field, ylabel) in zip(axes, panels):
    if field == "T_forcing_C":
        frame = annual_all[annual_all.district == "northern-suburb"]
        ax.plot(frame.year, frame[field], color="#825021", lw=1.3, label="ERA5 air temperature")
        per_decade, intercept = decade_slope(frame.year.to_numpy(), frame[field].to_numpy())
        x = frame.year.to_numpy()
        ax.plot(x, intercept + (per_decade / 10) * (x - x[0]), color="#825021", lw=1.1, ls="--", label="Linear fit")
    else:
        for district_id, district in DISTRICTS.items():
            frame = annual_all[annual_all.district == district_id]
            color = DISTRICT_COLOR[district_id]
            ax.plot(frame.year, frame[field], color=color, lw=1.3, label=district["title"])
            per_decade, intercept = decade_slope(frame.year.to_numpy(), frame[field].to_numpy())
            x = frame.year.to_numpy()
            ax.plot(x, intercept + (per_decade / 10) * (x - x[0]), color=color, lw=1.0, ls="--")
    ax.set_ylabel(ylabel, fontsize=9)
    ax.legend(frameon=False, fontsize=8, ncol=3)
axes[0].set_title("Johannesburg, complete UTC years, dashed lines are linear fits")
axes[-1].set_xlabel("Year")
fig.tight_layout()
fig.savefig(figure_dir / "annual_trends.png", bbox_inches="tight")
plt.close(fig)

fig, axes = plt.subplots(3, 1, figsize=(9.2, 8.4), sharex=True)
cycle_all = cycles[cycles.window == "all"]
for ax, field, ylabel in zip(
    axes,
    ("HVAC_HEAT_m3", "HVAC_COOL_m3", "T_forcing_C"),
    ("Heating (kWh/m³)", "Cooling (kWh/m³)", "ERA5 air temperature (°C)"),
):
    if field == "T_forcing_C":
        frame = cycle_all[cycle_all.district == "northern-suburb"]
        ax.plot(frame[month_col], frame[field], color="#825021", marker="o", ms=3.5, lw=1.3, label="ERA5 air temperature")
    else:
        for district_id, district in DISTRICTS.items():
            frame = cycle_all[cycle_all.district == district_id]
            ax.plot(frame[month_col], frame[field], color=DISTRICT_COLOR[district_id], marker="o", ms=3.5, lw=1.3,
                    label=district["title"])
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
    for district_id, district in DISTRICTS.items():
        early = cycles[(cycles.district == district_id) & (cycles.window == "early")].set_index(month_col)
        late = cycles[(cycles.district == district_id) & (cycles.window == "late")].set_index(month_col)
        ax.plot(early.index, (late[field] - early[field]).to_numpy(), color=DISTRICT_COLOR[district_id],
                marker="o", ms=3.5, lw=1.3, label=district["title"])
    ax.axhline(0, color="#bdbdbd", lw=0.8)
    ax.set_ylabel(ylabel, fontsize=9)
    ax.legend(frameon=False, fontsize=8, ncol=3)
early_label = periods.early.iloc[0]
late_label = periods.late.iloc[0]
axes[0].set_title(f"Later minus earlier month, {late_label} minus {early_label}")
axes[-1].set_xticks(range(1, 13), month_names)
axes[-1].set_xlabel("Month")
fig.tight_layout()
fig.savefig(figure_dir / "monthly_change.png", bbox_inches="tight")
plt.close(fig)

print("wrote", OUT, flush=True)
