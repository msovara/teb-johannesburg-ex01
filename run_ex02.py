"""Evaluate TEB-MSU against the CAPITOUL tower in Toulouse.

Runs the Exercise 2 control (canyon wind DEF) and the Wang canyon-wind
profile over the full Urban-PLUMBER FR-Capitole record, then writes the
flux scores and figures.
"""

import os
import shutil
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

COURSE = Path(os.environ.get("TEB_COURSE", Path.home() / "TEB-training-SAR-2026"))
OUT = Path(os.environ.get("TEB_EX01_OUT", Path.home() / "teb-ex01-outputs")) / "ex02"
os.environ["TEB_SCHOOL_WORK"] = str(Path.home() / "teb-jhb-runs")

os.chdir(COURSE / "exercises")
sys.path.insert(0, str(COURSE / "exercises"))

from helpers.analysis import flux_metrics, intervals
from helpers.model import DIAGNOSTICS, run_case, setup
from helpers.urban_plumber import tower_inputs, tower_period

WORK, EXE = setup(
    repo=os.environ.get("TEB_MODEL_ROOT"),
    executable=os.environ.get("TEB_EXE"),
)

DATA = COURSE / "data"
SITE = "FR-Capitole"
site_dir = DATA / "Urban-PLUMBER" / SITE
start, evaluation_start, end = tower_period(site_dir)
weather, obs, site, site_nml = tower_inputs(site_dir, start, end)
site_params = site_nml["tebparams"]
print(SITE, site, "forcing nodes", len(weather), flush=True)
print(f"Simulation (UTC): {start} to {end}", flush=True)
print(f"Evaluation interval ends (UTC): after {evaluation_start} through {end}", flush=True)

configurations = {
    "default": {"teb_ctype_wind": "DEF"},
    "wang": {"teb_ctype_wind": "WANG"},
}
RUNS_DIR = WORK / "runs" / "fromUrbanPLUMBER" / SITE
runs = {}
for name, changes in configurations.items():
    print(f"running {name}", flush=True)
    runs[name] = run_case(
        WORK, EXE, name, weather, site,
        opts={**site_nml["tebopts"], **changes},
        params=site_params,
        columns=[*DIAGNOSTICS, "USTAR_TOWN"],
        runs_dir=RUNS_DIR,
        quiet=True,
    )

fluxes = ["H_TOWN", "LE_TOWN"]
scores = pd.concat(
    {name: flux_metrics(model, obs, evaluation_start, end).loc[fluxes] for name, model in runs.items()},
    names=["configuration", "flux"],
)
OUT.mkdir(parents=True, exist_ok=True)
scores.to_csv(OUT / "flux_scores.csv")
for name in runs:
    case = Path(runs[name].attrs["case"])
    for filename in ("params.nml", "forcing.nml"):
        shutil.copy(case / filename, OUT / f"{name}_{filename}")

keys = ["urb_h_bld", "urb_h2w", "urb_fr_bld", "fr_garden",
        "urb_alb_rf_so", "urb_alb_wl_so", "urb_alb_rd_so"]
settings = {key: site_params.get(key) for key in keys}
settings["height_above_roof_m"] = site["height"]
settings["utc"] = site["utc"]
pd.Series(settings, name="value").to_csv(OUT / "site_settings.csv", header=True)

plot_fields = [*fluxes, "USTAR_TOWN"]
plot_index = intervals(weather, start, end).index
paired = {
    name: ((model[plot_fields] + model[plot_fields].shift(1)) / 2).loc[plot_index]
    for name, model in runs.items()
}
paired["tower"] = obs[plot_fields].reindex(plot_index)
daily = pd.concat({name: frame.resample("D").mean() for name, frame in paired.items()}, axis=1)
daily.to_csv(OUT / "daily_means.csv")

evaluated = paired["default"].loc[paired["default"].index > evaluation_start]
difference = (evaluated["H_TOWN"] - paired["wang"]["H_TOWN"].reindex(evaluated.index)).abs()
contrast_day = difference.resample("D").mean().idxmax()
contrast_end = contrast_day + pd.Timedelta(days=2)
(OUT / "contrast_interval.txt").write_text(
    f"{contrast_day:%Y-%m-%d} to {contrast_end - pd.Timedelta(days=1):%Y-%m-%d} UTC\n",
    encoding="utf-8",
)

plt.rcParams.update({"font.size": 11, "axes.titlesize": 12, "axes.labelsize": 11})


def style_axes(ax):
    ax.grid(True, alpha=0.3)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


labels = {"default": "Control (DEF)", "wang": "Wang wind", "tower": "Tower"}
colors = {"default": "#222222", "wang": "#e6550d", "tower": "#2b8cbe"}
fields = [
    ("H_TOWN", "Sensible heat flux (W/m²)"),
    ("LE_TOWN", "Latent heat flux (W/m²)"),
    ("USTAR_TOWN", "Friction velocity (m/s)"),
]
figure_dir = OUT / "figures"
figure_dir.mkdir(parents=True, exist_ok=True)

fig, axes = plt.subplots(3, 1, figsize=(9.2, 8.2), sharex=True)
for ax, (field, ylabel) in zip(axes, fields):
    for name in ("tower", "default", "wang"):
        part = daily[name][field]
        style = dict(color=colors[name], lw=1.3, label=labels[name])
        if name == "tower":
            ax.plot(part.index, part, marker="o", ms=2.2, **style)
        else:
            ax.plot(part.index, part, **style)
    ax.set_ylabel(ylabel, fontsize=9)
    style_axes(ax)
axes[0].legend(frameon=False, ncol=3, fontsize=9)
axes[0].set_title("Toulouse CAPITOUL tower, daily means, UTC")
fig.autofmt_xdate()
fig.tight_layout()
fig.savefig(figure_dir / "daily_fluxes.png", bbox_inches="tight")
plt.close(fig)

window = slice(contrast_day, contrast_end)
fig, axes = plt.subplots(3, 1, figsize=(9.2, 8.2), sharex=True)
for ax, (field, ylabel) in zip(axes, fields):
    for name in ("tower", "default", "wang"):
        part = paired[name].loc[window, field]
        style = dict(color=colors[name], lw=1.2, label=labels[name])
        if name == "tower":
            ax.plot(part.index, part, marker="o", ms=2.5, lw=0, **{k: v for k, v in style.items() if k != "lw"})
        else:
            ax.plot(part.index, part, **style)
    ax.set_ylabel(ylabel, fontsize=9)
    style_axes(ax)
axes[0].legend(frameon=False, ncol=3, fontsize=9)
axes[0].set_title(
    f"Toulouse, {contrast_day:%d %b %Y} to {contrast_end - pd.Timedelta(days=1):%d %b %Y} UTC"
)
fig.autofmt_xdate()
fig.tight_layout()
fig.savefig(figure_dir / "contrast_interval.png", bbox_inches="tight")
plt.close(fig)

score_plot = scores.reset_index()
fig, axes = plt.subplots(1, 2, figsize=(8.4, 4.0))
for ax, metric, title in zip(axes, ["bias", "rmse"], ["Bias, model minus tower", "Root-mean-square error"]):
    pivot = score_plot.pivot(index="flux", columns="configuration", values=metric).loc[fluxes]
    pivot = pivot.rename(index={"H_TOWN": "Sensible", "LE_TOWN": "Latent"})
    pivot[["default", "wang"]].plot.bar(
        ax=ax, color=[colors["default"], colors["wang"]], rot=0, width=0.75,
    )
    ax.set_title(title)
    ax.set_xlabel("")
    ax.set_ylabel("W/m²")
    ax.legend(["Control (DEF)", "Wang wind"], frameon=False, fontsize=8)
    ax.axhline(0, color="#888888", lw=0.8)
    style_axes(ax)
fig.tight_layout()
fig.savefig(figure_dir / "flux_scores.png", bbox_inches="tight")
plt.close(fig)

print(scores.round(2).to_string())
print("contrast", contrast_day.date())
print("saved", OUT)
