# Johannesburg TEB-MSU, Exercise 1

Three Johannesburg districts, driven by the same hourly ERA5 record for 2019, plus the course default low-rise case. The model is [TEB-MSU](https://github.com/mkolennikova/TEB-MSU) revision `137fb776225a8a4df9ce7e6e08b873dcd92a67d8`. The exercise notebook is [Ex01_Getting_started.ipynb](https://github.com/mvarentsov/TEB-training-SAR-2026/blob/main/exercises/Ex01_Getting_started.ipynb), course checkout `a76c660`.

Weather is the supplied city point (−26.2041, 28.0473), local standard time UTC+2. Every district uses the same thermostat, 19 °C heating and 25 °C cooling, and a cooling coefficient of performance of 2.5. The districts are teaching descriptions inside the Stewart and Oke local-climate-zone ranges. They are not measured surveys of particular neighbourhoods.

Within each district, three changes are applied one at a time. A brighter roof adds 0.40 to the roof albedo. A narrower street doubles the height-to-width ratio and leaves the roof height unchanged. Natural ventilation switches the building control from `NONE` to `AUTO`.

## Method

TEB writes heating and cooling in watts per square metre of building footprint. That footprint value is divided by the roof height to report the demand per cubic metre of building:

**kWh/m³ = kWh/m² of footprint ÷ roof height**, and the same division converts W/m² to W/m³.

The roof heights are 6 m, 4 m and 24 m. The full height is treated as the conditioned volume above each square metre of footprint. Canyon air temperature stays in °C. Sensible heat flux stays in W/m² of district, because it is a surface flux rather than energy used inside the building. The footprint integrals are kept in `outputs/districts/energy_kWh_m2.csv`.

## Three districts

| | Northern suburb | Township | Inner city |
| --- | --- | --- | --- |
| Form | Open low-rise, two storeys | Compact low-rise, one storey | Compact mid-rise, eight storeys |
| Roof height | 6 m | 4 m | 24 m |
| Street width | 20 m | 8 m | 16 m |
| Height / width | 0.30 | 0.50 | 1.50 |
| Buildings | 0.28 | 0.48 | 0.55 |
| Gardens | 0.42 | 0.12 | 0.05 |
| Paved | 0.30 | 0.40 | 0.40 |
| Roof albedo | 0.30, concrete tile | 0.35, lighter roof | 0.25, concrete |
| Wall albedo | 0.40, light plaster | 0.30 | 0.30 |
| Road albedo | 0.10 | 0.10 | 0.08 |
| Glazing | 0.15 | 0.10 | 0.30 |
| Wall | Plastered cavity brick, effective conductivity 0.84 W/m/K | Plastered brick, 0.90 W/m/K | Plastered concrete, 0.22 m, 1.40 W/m/K |

The township roof heat capacity is set to 0.50 MJ/m³/K as a lightweight-roof stand-in. Roof layer thickness stays at the model default, so a real corrugated roof is only partly represented.

## Annual building energy, 2019

Kilowatt-hours per cubic metre of building.

![Annual heating and cooling per cubic metre](outputs/figures/annual_energy.png)

| District | Case | Heating | Cooling | Total |
| --- | --- | ---: | ---: | ---: |
| Northern suburb | Control | 4.98 | 1.01 | 5.99 |
| Northern suburb | Brighter roof | 9.03 | 0.19 | 9.22 |
| Northern suburb | Narrower street | 6.65 | 0.96 | 7.61 |
| Northern suburb | Natural ventilation | 4.98 | 0.65 | 5.63 |
| Township | Control | 11.98 | 1.69 | 13.67 |
| Township | Brighter roof | 18.54 | 0.39 | 18.93 |
| Township | Narrower street | 14.41 | 2.19 | 16.60 |
| Township | Natural ventilation | 11.99 | 1.46 | 13.45 |
| Inner city | Control | 1.34 | 1.86 | 3.20 |
| Inner city | Brighter roof | 1.99 | 1.24 | 3.23 |
| Inner city | Narrower street | 3.30 | 3.22 | 6.52 |
| Inner city | Natural ventilation | 1.34 | 1.62 | 2.96 |

Change from each district’s own control, still in kWh/m³:

| District | Case | Heating | Cooling | Total |
| --- | --- | ---: | ---: | ---: |
| Northern suburb | Brighter roof | +4.05 | −0.82 | +3.22 |
| Northern suburb | Narrower street | +1.66 | −0.05 | +1.62 |
| Northern suburb | Natural ventilation | 0.00 | −0.36 | −0.36 |
| Township | Brighter roof | +6.56 | −1.30 | +5.26 |
| Township | Narrower street | +2.43 | +0.50 | +2.93 |
| Township | Natural ventilation | +0.01 | −0.23 | −0.21 |
| Inner city | Brighter roof | +0.65 | −0.62 | +0.03 |
| Inner city | Narrower street | +1.96 | +1.36 | +3.32 |
| Inner city | Natural ventilation | 0.00 | −0.24 | −0.24 |

Per cubic metre, the township uses the most heating and the most total energy. The inner city uses the least of both. Cooling is much closer across the controls than a footprint comparison suggests: 1.01, 1.69 and 1.86 kWh/m³. The inner city’s large footprint cooling is the energy for 24 m of height.

A brighter roof cuts cooling in every district and raises heating by more, so total energy per cubic metre rises. In the inner city the two changes nearly cancel. Natural ventilation is the only change that lowers total energy in all three districts, and it does so by cutting cooling with no change in heating. Narrowing the inner-city street from 16 m to 8 m raises its total from 3.20 to 6.52 kWh/m³. The same change is a smaller penalty in the suburb and the township.

## Control districts through the year

![Monthly canyon temperature, sensible heat, and heating and cooling per cubic metre](outputs/figures/monthly_baselines.png)

Canyon air temperature stays close across the three controls. In January the means are 22.0 °C in the suburb, 22.6 °C in the township and 22.3 °C in the inner city. In July they are 10.7 °C, 11.7 °C and 11.9 °C. January sensible heat flux, per square metre of district, is 75, 88 and 141 W/m². July values are 7, 27 and 66 W/m².

Heating and cooling in this figure are per cubic metre. July heating averages 3.3 W/m³ in the suburb, 5.8 W/m³ in the township and 0.92 W/m³ in the inner city. January cooling averages 0.40, 0.53 and 0.52 W/m³.

## Warm and cold weeks

The weeks are the warmest and coldest seven-day stretches of the ERA5 2 m air temperature in 2019: 18–24 October and 1–7 July. Times are local standard time. Heating and cooling on these figures are W/m³. Sensible heat flux remains W/m² of district.

### Northern suburb

![Northern suburb, 18–24 October 2019](outputs/figures/northern-suburb_hot_week.png)

![Northern suburb, 1–7 July 2019](outputs/figures/northern-suburb_cold_week.png)

In the October week, cooling follows the daylight and heating stays off. The brighter roof is the lowest cooling curve. In the July week, heating is on through the cold nights, and the brighter roof sits above the control.

### Township

![Township, 18–24 October 2019](outputs/figures/township_hot_week.png)

![Township, 1–7 July 2019](outputs/figures/township_cold_week.png)

The township has the same seasonal split. The brighter roof lowers October cooling and raises July heating. The narrower street raises both the daytime sensible heat flux and the July heating peaks.

### Inner city

![Inner city, 18–24 October 2019](outputs/figures/inner-city_hot_week.png)

![Inner city, 1–7 July 2019](outputs/figures/inner-city_cold_week.png)

October afternoons still reach about 33 °C in the canyon, and the four temperature lines stay together. Cooling is on every day. The narrower street is the upper curve, peaking near 2.7 W/m³, and the brighter roof is the lower curve, near 1.3 W/m³ at the control peak. July is a heating week. The narrower street and the brighter roof both sit above the control.

## Course default district

The notebook’s own hypothetical low-rise street was run separately: 6 m roofs, height-to-width 0.40, building fraction 0.35, garden fraction 0.25, roof albedo 0.25. The same height conversion puts that run in kWh/m³. Its interactive HTML files are still the notebook output in W per m² of footprint.

| Configuration | Heating | Cooling | Total | Heating change | Cooling change |
| --- | ---: | ---: | ---: | ---: | ---: |
| Control | 3.67 | 1.45 | 5.11 | 0 | 0 |
| Brighter roof | 6.46 | 0.41 | 6.87 | +2.80 | −1.04 |
| Narrower street | 5.14 | 1.63 | 6.77 | +1.48 | +0.18 |
| Natural ventilation | 3.67 | 0.98 | 4.65 | 0.00 | −0.47 |

## Files

- `outputs/figures/` — the figures in this note, with heating and cooling per cubic metre
- `outputs/districts/energy_kWh_m3.csv` — annual energy per cubic metre for the twelve runs
- `outputs/districts/energy_kWh_m2.csv` — the same integrals per square metre of footprint, as written by the model
- `outputs/districts/monthly_means.csv` — monthly means, including `HVAC_HEAT_Wm3` and `HVAC_COOL_Wm3`
- `outputs/districts/parameters.csv` — the namelist values used for each district

## Run again

The run needs the course repository, GNU Fortran, GNU Make, and the Python packages in the course `requirements.txt`.

```sh
bash run_districts.sh
```

`run_districts.py` divides heating and cooling by roof height before it draws the figures. `replot_volume.py` redraws those figures from the saved model output without running TEB again. `run_ex01.py` repeats only the course-default district and leaves its tables in footprint units; the cubic-metre row above divides those published totals by 6 m.
