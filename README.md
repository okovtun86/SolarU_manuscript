# SolarU

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
![Python](https://img.shields.io/badge/Python-3-blue.svg)
![Framework](https://img.shields.io/badge/Framework-Flask-blue.svg)
![Data](https://img.shields.io/badge/Data-NASA%20CERES-blue.svg)

**A web-based platform for assessing the rate of change in solar insolation relevant to seasonal mood disorders**

SolarU is an interactive research tool developed by the Rosenthal Lab at Vanderbilt University. It provides geographically resolved monthly surface solar irradiance and consecutive month-to-month changes derived from NASA's Clouds and the Earth's Radiant Energy System (CERES) data. Selected-year measurements are displayed alongside historical calendar-month means and standard deviations (2010–2025).

The platform is intended to facilitate research on environmental light, circadian rhythms, and seasonality in major depressive disorder and bipolar disorder. It is not a diagnostic, predictive, or therapeutic tool.

## Web application

The SolarU web application is publicly accessible at:

**[Launch SolarU](https://www.solaru-okovtun86.pythonanywhere.com/)**

The application is hosted on PythonAnywhere.

Users can enter latitude and longitude or a city, state/region, and country; select a year from 2010 to 2025; and view an interactive Plotly chart of absolute solar insolation (blue) and monthly changes (orange), with historical mean ± 1 SD bands. The **Download CSV** option exports the underlying monthly values and reference statistics.

## Repository structure

```text
SolarU/
├── README.md
├── LICENSE
├── flask_app.py          # Flask backend, data extraction, statistics, plotting and CSV export
├── templates/
│   └── index.html        # Browser interface and educational content
├── css/
│   └── styles.css        # Stylesheet
├── js/
│   └── main.js           # Auxiliary JavaScript; not required by the current template
└── input_data/
    ├── SolarU_2025_*.csv # Six SolarU exports
    └── *POWER_Point_Monthly*.csv # Six NASA POWER exports
```

The original CERES NetCDF dataset is not distributed with this repository and can be obtained directly from NASA using the instructions provided below. The included CSV files contain the environmental measurements used in the manuscript’s six-city comparative analysis. 

## Data sources

### NASA CERES

The application uses the CERES SYN1deg Edition 4.2 monthly product, as documented in the manuscript data download record. The source file covers December 2009–January 2026 on a global 1° × 1° latitude–longitude grid. The application expects the following filename and variables:

- `CERES_SYN1deg_200912-202601.nc`
- `adj_sfc_sw_direct_all_mon`: adjusted all-sky surface shortwave direct flux
- `adj_sfc_sw_diff_all_mon`: adjusted all-sky surface shortwave diffuse flux

Obtain the corresponding monthly NetCDF subset from the [NASA CERES data portal](https://ceres.larc.nasa.gov/data/). Place the file alongside `flask_app.py`. December 2009 is required to calculate the January 2010 transition. The application analyzes January 2010–December 2025.

### NASA POWER

The `input_data/` directory contains monthly exports from the [NASA POWER Data Access Viewer](https://power.larc.nasa.gov/data-access-viewer/) (DAV v2.6.14), covering 2010–2025 in local solar time. The parameter is `ALLSKY_SFC_SW_DWN` (all-sky surface shortwave downward irradiance, W/m²). The missing-value sentinel is `-999`.

Both products use CERES-derived information; their comparison assesses cross-platform consistency, not independent ground-based validation.

## Computational approach

1. Resolve the requested coordinates directly or through Nominatim (geopy).
2. Normalize longitude to the 0–360° convention and select the nearest CERES grid cell, accounting for the longitude wraparound.
3. Sum the direct and diffuse monthly surface shortwave fluxes to obtain irradiance, `I`, in W/m².
4. Calculate consecutive monthly differences, `ΔI(y,m) = I(y,m) − I(previous month)`. January uses December of the preceding year.
5. Group irradiance and monthly differences by calendar month across 2010–2025 and calculate means and population standard deviations (ddof=0).
6. Display the selected year and historical variability bands and export the values as CSV.

Here, *rate of change* denotes a first difference between consecutive monthly mean irradiance values, expressed in W/m², not a time-normalized derivative. The historical reference includes the selected year. Standardized anomalies used in the manuscript analyses are calculated separately from the exported values; they are not displayed by the current web application.

## Manuscript datasets and reproducibility

The included CSV files represent six locations:

| City | Latitude | Longitude (signed) | SolarU longitude (0–360°) |
| --- | ---: | ---: | ---: |
| Nashville | 36.16 | -86.78 | 273.22 |
| Los Angeles | 34.05 | -118.24 | 241.76 |
| Boston | 42.36 | -71.06 | 288.94 |
| Seattle | 47.61 | -122.33 | 237.67 |
| Oslo | 59.91 | 10.75 | 10.75 |
| Helsinki | 60.17 | 24.94 | 24.94 |

SolarU exports contain 12 rows per location for 2025, with the following columns:

| Column | Description |
| --- | --- |
| `Latitude`, `Longitude (0-360)`, `Year`, `Month` | Requested coordinates and calendar date |
| `Solar Insolation (W/m2)` | Monthly mean surface irradiance |
| `Historical Mean 2010-2025 (W/m2)` | Calendar-month reference mean |
| `Historical SD (W/m2)` | Calendar-month reference SD |
| `Monthly Change (W/m2)` | Difference from the preceding month |
| `Historical Monthly Change Mean (W/m2)` | Reference mean of monthly differences |
| `Historical Monthly Change SD (W/m2)` | Reference SD of monthly differences |

## Limitations

SolarU characterizes gridded outdoor environmental irradiance, not individual retinal light exposure, indoor illumination, or personal light dose. Monthly resolution cannot capture short-term changes or daily light timing. The 16-year reference is descriptive, and the application has not been clinically validated. The six-city comparisons are illustrative rather than causal analyses.

## Citation

Associated manuscript: *SolarU: A web-based platform for assessing the rate of change in solar insolation relevant to seasonal mood disorders.*


Related publications:

- Rosenthal et al. (2020). Seasonal effects on bipolar disorder: A closer look. https://doi.org/10.1016/j.neubiorev.2020.05.017
- Rosenthal et al. (2021). Rate of change in solar insolation is a hidden variable that influences seasonal alterations in bipolar disorder. https://doi.org/10.1002/brb3.2198
- McCarty et al. (2021). Enlightened: addressing circadian and seasonal changes in photoperiod in animal models of bipolar disorder. https://doi.org/10.1038/s41398-021-01494-5
- Kovtun and Rosenthal (2024). Seasonality in mood disorders: Probing association of accelerometer-derived physical activity with daylength and solar insolation. https://doi.org/10.1371/journal.pmen.0000124

Please also acknowledge NASA CERES and NASA POWER and follow their respective data citation guidance. The CERES download record requests citation of Wielicki et al. (1996), *Clouds and the Earth's Radiant Energy System (CERES): An Earth Observing System Experiment*, Bulletin of the American Meteorological Society, 77, 853–868.

## Funding and acknowledgments

Developed by the [Rosenthal Lab](https://my.vanderbilt.edu/rosenthalresearch/), Vanderbilt University, with support from [Velux Stiftung](https://veluxstiftung.ch/), Project #1821. We acknowledge the NASA CERES and POWER teams for providing publicly accessible environmental data.

## License

The SolarU source code is released under the [MIT License](LICENSE).

NASA CERES and NASA POWER datasets, as well as third-party assets, remain subject to their respective terms of use and citation requirements.
