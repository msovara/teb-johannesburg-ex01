# Johannesburg TEB-MSU, Exercise 1

Three Johannesburg districts, driven by the same hourly ERA5 record for 2019, plus the course default low-rise case. The model is [TEB-MSU](https://github.com/mkolennikova/TEB-MSU) revision `137fb776225a8a4df9ce7e6e08b873dcd92a67d8`. The exercise notebook is [Ex01_Getting_started.ipynb](https://github.com/mvarentsov/TEB-training-SAR-2026/blob/main/exercises/Ex01_Getting_started.ipynb), course checkout `a76c660`.

Weather is the supplied city point (−26.2041, 28.0473), local standard time UTC+2. Every district uses the same thermostat, 19 °C heating and 25 °C cooling, and a cooling coefficient of performance of 2.5. The districts are teaching descriptions inside the Stewart and Oke local-climate-zone ranges. They are not measured surveys of particular neighbourhoods.

Within each district, three changes are applied one at a time. A brighter roof adds 0.40 to the roof albedo. A narrower street doubles the height-to-width ratio. Natural ventilation switches the building control from `NONE` to `AUTO`.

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

Kilowatt-hours per square metre of building footprint.

![Annual heating and cooling for three districts and four cases](outputs/figures/annual_energy.png)

| District | Case | Heating | Cooling | Total |
| --- | --- | ---: | ---: | ---: |
| Northern suburb | Control | 29.90 | 6.06 | 35.96 |
| Northern suburb | Brighter roof | 54.17 | 1.12 | 55.29 |
| Northern suburb | Narrower street | 39.88 | 5.78 | 45.66 |
| Northern suburb | Natural ventilation | 29.90 | 3.91 | 33.81 |
| Township | Control | 47.92 | 6.75 | 54.67 |
| Township | Brighter roof | 74.14 | 1.56 | 75.71 |
| Township | Narrower street | 57.65 | 8.74 | 66.39 |
| Township | Natural ventilation | 47.97 | 5.84 | 53.81 |
| Inner city | Control | 32.19 | 44.58 | 76.77 |
| Inner city | Brighter roof | 47.84 | 29.66 | 77.49 |
| Inner city | Narrower street | 79.21 | 77.28 | 156.49 |
| Inner city | Natural ventilation | 32.19 | 38.92 | 71.11 |

Change from each district’s own control:

| District | Case | Heating | Cooling | Total |
| --- | --- | ---: | ---: | ---: |
| Northern suburb | Brighter roof | +24.27 | −4.94 | +19.33 |
| Northern suburb | Narrower street | +9.98 | −0.28 | +9.70 |
| Northern suburb | Natural ventilation | 0.00 | −2.15 | −2.15 |
| Township | Brighter roof | +26.22 | −5.19 | +21.04 |
| Township | Narrower street | +9.73 | +1.99 | +11.72 |
| Township | Natural ventilation | +0.05 | −0.91 | −0.86 |
| Inner city | Brighter roof | +15.65 | −14.92 | +0.72 |
| Inner city | Narrower street | +47.02 | +32.70 | +79.72 |
| Inner city | Natural ventilation | 0.00 | −5.66 | −5.66 |

The inner-city control uses about seven times as much cooling as the northern suburb, 44.58 against 6.06 kWh/m². The township uses the most heating, 47.92 kWh/m². Its description combines a light roof with compact low-rise streets, so that heating cannot be assigned to one parameter.

A brighter roof cuts cooling in every district, and it cuts the most in the inner city (−14.92 kWh/m²). In the two low-rise districts the extra heating is several times the cooling saved, so total energy rises. In the inner city the heating penalty nearly cancels the cooling saving, and total energy stays near 77 kWh/m².

Natural ventilation is the only change that lowers total energy in all three districts. Heating is unchanged. The inner city saves the most cooling this way, 5.66 kWh/m².

Narrowing the street is a small penalty in the suburb and the township. In the inner city it is the dominant result: height-to-width goes from 1.50 to 3.0, the street from 16 m to 8 m, and total energy roughly doubles, from 76.77 to 156.49 kWh/m².

## Control districts through the year

![Monthly canyon temperature, sensible heat, heating and cooling for the three controls](outputs/figures/monthly_baselines.png)

Canyon air temperature stays close across the three controls. In January the means are 22.0 °C in the suburb, 22.6 °C in the township and 22.3 °C in the inner city. In July they are 10.7 °C, 11.7 °C and 11.9 °C. The sensible heat flux separates the districts much more clearly. January means are 75 W/m² in the suburb, 88 W/m² in the township and 141 W/m² in the inner city. July means are 7, 27 and 66 W/m².

Cooling in the low-rise districts is a warm-season residual of about 2 W/m² in January. Inner-city January cooling averages 12.4 W/m². All three controls heat in winter. July heating power is 19.8 W/m² in the suburb, 23.1 W/m² in the township and 22.0 W/m² in the inner city.

## Warm and cold weeks

The weeks are the warmest and coldest seven-day stretches of the ERA5 2 m air temperature in 2019: 18–24 October and 1–7 July. Times are local standard time.

### Northern suburb

![Northern suburb, 18–24 October 2019](outputs/figures/northern-suburb_hot_week.png)

![Northern suburb, 1–7 July 2019](outputs/figures/northern-suburb_cold_week.png)

In the October week the canyon warms into the high 20s °C each afternoon and cooling follows the daylight, while heating stays off. The brighter roof is the lowest cooling and sensible-heat line. In the July week nights fall to about 0 °C in the canyon and heating is on throughout. The brighter roof sits above the control heating line. The four canyon-temperature lines stay close in both weeks.

### Township

![Township, 18–24 October 2019](outputs/figures/township_hot_week.png)

![Township, 1–7 July 2019](outputs/figures/township_cold_week.png)

The township has the same seasonal split: cooling by day in October, heating by night in July. The brighter roof again lowers October cooling and raises July heating. The narrower street raises both the daytime sensible heat flux and the July heating peaks relative to the control.

### Inner city

![Inner city, 18–24 October 2019](outputs/figures/inner-city_hot_week.png)

![Inner city, 1–7 July 2019](outputs/figures/inner-city_cold_week.png)

October canyon afternoons reach about 33 °C. Cooling is on every day, and the narrower street is the upper curve, peaking near 65 W/m² against a control peak near 35 W/m². The brighter roof is the lower cooling curve and the lower sensible-heat curve. The canyon-temperature lines still lie almost on top of each other, so the large energy differences are not a large change in canyon air temperature. July is a heating week, with the narrower street and the brighter roof both above the control.

## Course default district

The notebook’s own hypothetical low-rise street was run separately: 6 m roofs, height-to-width 0.40, building fraction 0.35, garden fraction 0.25, roof albedo 0.25.

| Configuration | Heating | Cooling | Total | Heating change | Cooling change |
| --- | ---: | ---: | ---: | ---: | ---: |
| Control | 21.99 | 8.69 | 30.68 | 0 | 0 |
| Brighter roof | 38.76 | 2.43 | 41.19 | +16.77 | −6.26 |
| Narrower street | 30.85 | 9.76 | 40.62 | +8.86 | +1.07 |
| Natural ventilation | 22.00 | 5.89 | 27.89 | +0.00 | −2.80 |

The interactive figures for that single district are `outputs/baseline_preview.html` and `outputs/comparison.html`.

## Files

- `outputs/figures/` — the figures in this note
- `outputs/districts/energy_kWh_m2.csv` — annual energy for the twelve runs
- `outputs/districts/monthly_means.csv` — monthly means of canyon temperature, sensible heat, heating and cooling
- `outputs/districts/parameters.csv` — the namelist values used for each district
- `outputs/01_energy_kWh_m2.csv` — the course-default district

## Run again

The run needs the course repository, GNU Fortran, GNU Make, and the Python packages in the course `requirements.txt`.

```sh
bash run_districts.sh
```

`run_ex01.py` repeats only the course-default district. `run_districts.py` reads `TEB_COURSE`, `TEB_MODEL_ROOT` and `TEB_EXE`, and writes tables and figures under `TEB_EX01_OUT`.
