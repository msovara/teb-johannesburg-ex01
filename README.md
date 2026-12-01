# Johannesburg TEB-MSU, Exercise 1

Offline TEB-MSU run of the course Exercise 1 case: a hypothetical low-rise residential district in Johannesburg, driven by hourly ERA5 for 2019.

This is the same case as [Ex01_Getting_started.ipynb](https://github.com/mvarentsov/TEB-training-SAR-2026/blob/main/exercises/Ex01_Getting_started.ipynb). The model is [TEB-MSU](https://github.com/mkolennikova/TEB-MSU) revision `137fb776225a8a4df9ce7e6e08b873dcd92a67d8`. The course checkout is `a76c660`.

The district is the notebook default, not a surveyed neighbourhood: 6 m roofs, street height-to-width 0.40, building fraction 0.35, garden fraction 0.25, roof albedo 0.25. Heating target 19 °C, cooling target 25 °C, natural ventilation off in the control. Weather is the supplied city point (−26.2041, 28.0473), local standard time UTC+2.

## 2019 energy use

Kilowatt-hours per square metre of building footprint. The change table is each case minus the control.

| Configuration | Heating | Cooling | Total | Heating change | Cooling change |
| --- | ---: | ---: | ---: | ---: | ---: |
| Control | 21.99 | 8.69 | 30.68 | 0 | 0 |
| Brighter roof | 38.76 | 2.43 | 41.19 | +16.77 | −6.26 |
| Narrower street | 30.85 | 9.76 | 40.62 | +8.86 | +1.07 |
| Natural ventilation | 22.00 | 5.89 | 27.89 | +0.00 | −2.80 |

The brighter roof cuts annual cooling the most. It also raises heating by more than the cooling it saves, so total building energy use goes up. Natural ventilation is the only change that lowers total energy, and it does so by cutting cooling with almost no change in heating.

January is the warm contrast and July the cold one. In January the brighter roof lowers mean cooling power from 3.02 to 1.17 W/m² and sensible heat flux from 92 to 64 W/m², while canyon air temperature stays near 22.2 °C. In July heating rises from 15.0 to 23.8 W/m² and the canyon stays near 11.2 °C. Natural ventilation mainly reduces cooling in the warm months and leaves the winter heating unchanged.

## Files

- `outputs/01_energy_kWh_m2.csv` and `outputs/01_energy_change_kWh_m2.csv`
- `outputs/01_monthly_means.csv` — monthly mean canyon temperature (°C), sensible heat flux, and heating and cooling power
- `outputs/baseline_preview.html` — control year, open in a browser
- `outputs/comparison.html` — four cases on one figure, open in a browser
- `outputs/baseline_params.nml` and `outputs/baseline_forcing.nml`

## Run again

The run needs the course repository, GNU Fortran, GNU Make, and the Python packages in the course `requirements.txt`. From the WSL environment used for this run:

```sh
bash run_wsl.sh
```

`run_ex01.py` reads `TEB_COURSE`, writes the build to `TEB_SCHOOL_WORK`, and writes this `outputs/` folder to `TEB_EX01_OUT`.
