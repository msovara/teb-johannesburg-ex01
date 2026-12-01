# Running the model

TEB-MSU is a single-column urban model. One run is one district and one weather record. It does not use MPI or a GPU. A year of hourly weather, four cases, takes a few minutes once the program has been compiled.

The weather in these runs is the Johannesburg ERA5 file shipped with the course, for 2019. No Copernicus download is required for that file.

## Google Colab

This is the route in the course notebook.

1. Open [Exercise 1](https://colab.research.google.com/github/mvarentsov/TEB-training-SAR-2026/blob/main/exercises/Ex01_Getting_started.ipynb).
2. Choose **Runtime → Change runtime type → CPU**.
3. Run the cells from the top. The first code cell downloads the course, installs `gfortran` and `make`, and compiles TEB-MSU. The first time takes several minutes.
4. Leave the weather cell on Johannesburg, `netcdf`, 1 January 2019 to 1 January 2020.
5. Edit the `district` dictionary if you want a different neighbourhood, then run the cells below it. The four cases are the control, a brighter roof, a narrower street, and natural ventilation.
6. Copy `/content/teb-work/` to Google Drive before the session ends. Colab deletes that folder when the runtime stops.

The notebook reports heating and cooling per square metre of building footprint. The tables in this repository divide those values by the roof height and report them per cubic metre.

## On this computer

The compiled model and the course files are already in WSL. From the repository directory:

```sh
wsl -d Ubuntu-22.04 -- bash run_districts.sh
```

That runs the northern suburb, the township, and the inner city, each with the four cases, and writes the per-cubic-metre figures.

| Command | What it runs |
| --- | --- |
| `run_districts.sh` | Three Johannesburg districts, twelve simulations, figures in kWh/m³ and W/m³ |
| `run_ex02.sh` | Toulouse tower evaluation: five aerodynamic options |
| `run_ex03a.sh` | Exercise 3a: three fixed Johannesburg districts over the full ERA5 record |
| `run_wsl.sh` | The course-default low-rise district only, and the two interactive HTML figures |
| `run_replot.sh` | Redraws the district figures from saved output. It does not run the model |

`run_ex01.py` is the course-default run. `run_districts.py` is the three-district run. `replot_volume.py` only reads files that a district run has already written. `python replot_ex03a.py` redraws the Exercise 3a figures from `outputs/ex03` without running the model.

## What the shell scripts point at

The scripts in this repository contain paths for this machine. On another computer, edit the `export` lines before running them.

| Variable | Role |
| --- | --- |
| `TEB_COURSE` | Course checkout, [TEB-training-SAR-2026](https://github.com/mvarentsov/TEB-training-SAR-2026). The Johannesburg NetCDF is under `data/ERA5/ZA-Johannesburg/` |
| `TEB_MODEL_ROOT` | A checkout of [TEB-MSU](https://github.com/mkolennikova/TEB-MSU). The runs here use revision `137fb776225a8a4df9ce7e6e08b873dcd92a67d8` |
| `TEB_EXE` | The compiled program, `TEB_offline_dev.exe`. If this is set, the script does not compile again |
| `TEB_EX01_OUT` | Where the tables and figures are written. Here that is the `outputs/` folder in this repository |
| `TEB_DISTRICT_RUNS` | Saved model folders used by `run_replot.sh` |

The Python scripts also use `TEB_SCHOOL_WORK` as the build and run directory. Keep that directory outside the TEB-MSU checkout. `run_districts.py` sets it to `~/teb-jhb-runs`.

If `TEB_MODEL_ROOT` and `TEB_EXE` are unset, the first code path asks GitHub for the latest TEB-MSU `main`, downloads it, and compiles it. Record the revision line that starts with `TEB-MSU revision`. To repeat a run with the same code, set `TEB_MODEL_REF` to that 40-character SHA before the setup step.

## A new Linux machine

Install Python 3.10 or newer, Git, GNU Make, and `gfortran`. From the course folder:

```sh
python -m pip install -r requirements.txt
python -m pip install "tzfpy>=1.0,<3"
```

`tzfpy` supplies the time zone. It is not listed in the course requirements file. Then set the variables above and run `python run_districts.py` from any working directory. The script finds the course through `TEB_COURSE`.

On Windows without WSL, the course expects MSYS2 UCRT64 at `C:/msys64`, or a different folder in `MSYS2_ROOT`, and a repository path with no spaces.

## Changing a district

The three districts are the `DISTRICTS` dictionary in `run_districts.py`. Heights, street ratio, cover fractions, albedos, wall layers, glazing, and thermostat temperatures are in `tebparams`.

- Building fraction must be between 0 and 1, and building fraction plus garden fraction must stay below 1. The remainder is paved road.
- Albedos and the glazing fraction must be between 0 and 1.
- The heating thermostat must be below the cooling thermostat. Both are in kelvin.
- Leave natural ventilation as `NONE` on the control. The ventilation case turns it on.
- Roof height is `urb_h_bld`. The street width is that height divided by `urb_h2w`. The narrower-street case doubles `urb_h2w` and does not change the height.
- The per-cubic-metre figures divide the model’s footprint demand by `urb_h_bld`.

After a change, run `run_districts.sh` again. Each finished case prints its name. The annual table is `outputs/districts/energy_kWh_m3.csv`.

## Where a case is stored

For the three districts, each simulation is a folder under `~/teb-jhb-runs/runs/districts/<district>/<case>/`:

| File | Contents |
| --- | --- |
| `params.nml` | District parameters actually passed to the model |
| `forcing.nml` | Dates, site, and forcing step |
| `input/Forc_*.txt` | The ten forcing series |
| `output/TEB_output_b1_c1.csv` | Hourly diagnostics, including `HVAC_HEAT` and `HVAC_COOL` in W/m² of footprint |
| `run.log` | The full model log |

A successful log ends with `TEB PROGRAM ENDS CORRECTLY`, and the output folder contains `completed.txt`. If the log stops earlier, the last lines of `run.log` are the error.

## Reading the figures

`outputs/figures/annual_energy.png` is the annual heating and cooling per cubic metre. `monthly_baselines.png` compares the three controls. Each district also has a warm week and a cold week, 18–24 October 2019 and 1–7 July 2019. Open the HTML files in `outputs/` in a browser for the course-default district. Those HTML files are still in W/m² of footprint.
