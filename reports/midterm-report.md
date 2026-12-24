# **Midterm report: Trends and extremes in the climate of my flux towers**

**Name**: Ben Löw

**Matriculation nr.**: 5737500

**Tower sets student id**: 39

**GitHub fork**: https://github.com/loew-b/datascience_env_monit

## 1. Introduction

**Research questions and hypotheses:**

*Q1: Has the mean annual difference between daytime and night-time air temperature (amplitude) decreased since 1981?*  
*H1: The amplitude decreases as more energy is stored overnight, leading to an extended vegetation period.*

*Q2: Has the annual sum of precipitation decreased since 1981?*  
*H2: Years are becoming drier, exacerbating drought-related ecological issues.*

## 2. Sites and data

**Sites**:

The sites of the FLUXNET network analysed in this report are listed below:

| ID | Ecosystem | Location | Elevation (m AMSL) |
|----|-----------|----------|-----------|
| FR-Pue | Broadleaf forest | Puechabon, France | 270 |
| CA-Ca3 | Needleleaf forest | British Columbia, Canada | `NA` |
| AU-Rig | Grassland | Riggs Creek, Australia | `NA` |
| CN-Nmn | Cropland | Naiman, China | `NA` |
| US-Whs | Shrubland | Walnut Gulch Lucky Hills Shrub, USA | 1370 |

**ERA5 data:**

For every of the sites listed above, reanalysis weather data from the ERA5 dataset (see section *6. References* of this report for more information), downscaled to the site, was used. The data covers the years 1981-2025. 

## 3. Methods

### 3.1 Annual series

**Data preprocessing:**  
From the sites' `.zip` folders, the ERA5 files in daily resolution were loaded.  
The relevant variables for this analysis along with their column names in the dataset, their unit, and the symbol representing them in this report are listed in the table below. Additionally, to enable quick and well distinguishable comparisons, colour have been assigned to the variables. They will be used throughout the figures in this report.

| Variable | Column name | Symbol | Unit | Colour |
|----------|--------|--------|------|
| Precipitation, daily sum | `P_ERA` | $P$ | $\rm mm~d^{-1}$ | blue |
| Air temperature (daytime/night-time mean) | `TA_ERA` (`_DAY`, `_NIGHT`) | $T_a$ | °C | red |
 
The variables listed above were extracted from the files together with their time stamp.

**Statistics:**  
The first research question (Q1) requires the definition of the variable
`TA_ERA_DIFF` := `TA_ERA_DAY`-`TA_ERA_NIGHT`, also denoted as $\Delta T_a$ or "Air temperature amplitude" in the following.
It was calculated accordingly from the dataset. Data was then grouped by year; annual mean values were calculated for `TA_ERA_DIFF`, annual sums were calculated for `P_ERA`.  

**Smoothing line:**  
Using the method `lowess` from the package `statsmodels.nonparametric`, smoothing lines were calculated for the annual values of $\Delta T_a$ and $P$. In the function call, `frac=0.2` was set.  

**Autocorrelation:**  
Using the method `acf` from the package `statsmodels.tsa.stattools`, autocorrelation coefficients were calculated for the annual values of $\Delta T_a$ and $P$.

### 3.2 Test for non-stationarity

**Mann-Kendall test:**  
Using the methods `sens_slope` and `original_test` from the package `pymannkendall`, Sen's slope and corresponding $p$-values of the Mann-Kendall test were calculated for the time series.

**Jump test (Pettitt):**  
Using the method `pettitt_test` from the package `pyhomogeneity`, change points, mean differences, and correspondign $p$-values were calculated for the time series.

### 3.2 Extreme value analysis

**Empirical return periods:**

Empirical return periods were calculated for all time series following the methodology described in `scripts/block07/`.

**Fitting an extreme value distribution:**

Distributions were fitted for all time series using the Maximum Likelihod approach as described in `scripts/block07/`.
For each time series, the best-fitting distribution was determined using the method `fit_transform()` from the package `distfit`.
Additionally, the method `genextreme` from the package `scipy.stats` was also applied. It was used to determine the parameter of the GEV distribution.

**Checking the fit:**

The fit of the models was checked through Q-Q plots (method `qqplot()` from the package `distfit`), a comparison of sample and fitted return-levels (using `genextreme`'s `ppf()` method), and RSS as a goodness-of-fit measure (obtained from `distfit`'s `summary()` method). 

**Return levels:**

Finally, return levels for T = 10, 20, and 50 years were calculated using `genextreme`'s `ppf()` method with the respective period T.

## 4. Results

### 4.1 Annual series

**Smoothing:**

![Data and corresponding smoothing lines for all sites and variables, calculated using the LOWESS method.](outputs/figures/midterm-report/annual-series-lowess.png)

**Lag-1 autocorrelations:**

![Autocorrelation graphs for all sites and variables. High values of the lag-1 autocorrelation coefficient can be observed at site US-Whs for both $\Delta T_a$ and $P$ as well as at site CN-Nmn for $\Delta T_A$.](proj_dir/outputs/figures/midterm-report/annual-series-lowess.png)

### 4.2 Test for non-stationarity

The time series were tested for non-stationarity thorugh the Mann-Kendall and Pettitt tests. Mann-Kendall is used to detect a monotonic trend and is non-parametric. It returns Sen's slope along with a $p$-value. The Pettitt test tests for a step change, yielding the year of jump (so called change point) as well as a difference in means ($\Delta\bar x$) and a $p$-value.

**Mann-Kendall test:**

| site | variable | Sen's slope | unit | $p$ |
|------|----------|-------------|------|-----|
| AU-Rig | P_ERA | -2.65 | mm/a | 0.12 |
| AU-Rig | TA_ERA_DIFF | 0.02 | °C/a | 0.00 |
| CA-Ca3 | P_ERA | -1.81 | mm/a | 0.55 |
| CA-Ca3 | TA_ERA_DIFF | -0.00 | °C/a | 0.06 |
| CN-Nmn | P_ERA | -1.88 | mm/a | 0.07 |
| CN-Nmn | TA_ERA_DIFF | 0.01 | °C/a | 0.00 |
| FR-Pue | P_ERA | -0.99 | mm/a | 0.64 |
| FR-Pue | TA_ERA_DIFF | 0.01 | °C/a | 0.00 |
| US-Whs | P_ERA | -3.44 | mm/a | 0.00 |
| US-Whs | TA_ERA_DIFF | -0.01 | °C/a | 0.04 |

Sen's slope is negative at all sites for $P$, indicating a decrease in the sum of annual precipitation. However, it is not always signifcant ($p\le 0.05$). For $\Delta T_a$, Sen`s slope is close to 0 for all sites, indicating no major change over the years. Besides site CA-Ca3, the results are always significant for this variable.

**Pettitt's change point test:**

| site | variable | year of jump | $\Delta\bar x$ | unit | $p$ |
|------|----------|--------------|---------------------|------|-----|
| AU-Rig | P_ERA | 1996 | 82.07 | mm | 0.07 |
| AU-Rig | TA_ERA_DIFF | 1998 | -0.47 | °C | 0.00 |
| CA-CA3 | P_ERA | 1999 | 80.03 | mm | 0.67 |
| CA-Ca3 | TA_ERA_DIFF | 1999 | 0.10 | °C | 0.08 |
| CN-Nmn | P_ERA | 1998 | 91.91 | mm | 0.00 |
| CN-Nmn | TA_ERA_DIFF | 2004 | -0.22 | °C | 0.00 |
| FR-Pue | P_ERA | 2011 | 50.37 | mm | 0.95 |
| FR-Pue | TA_ERA_DIFF | 2014 | -0.32 | °C | 0.00 |
| US-Whs | P_ERA | 1994 | 146.65 | mm | 0.00 |
| US-Whs | TA_ERA_DIFF | 2003 | 0.25 | °C | 0.00 |

$\Delta\bar x$ is positive for $P$ at all sites, implying that the mean value of $P$ is greater after compared to before the detected change point (year of jump). This is contradicting the negative Sen's slope found by the Mann-Kendall test. For $\Delta T_a$, the difference in means ranges near 0 at all sites. Many time series show significance, however there are two strong counter-examples: $P$ at CA-Ca3 (0.67) and $P$ at FR-Pue (0.95). Most change points are detected near the turn of the millenium. At FR-Pue, the change points are located in the early to mid 2010s. 

> Say what autocorrelation means for your $p$-values.

### 4.3 Extreme value analysis

For this section, the full diagnostics are displayed for $P$ at AU-Rig. For the other sites, a table of parameters is appended at the end.

**Empirical return periods:**

![Non-exceedance probabilities and empirical return periods for $P$ (blue, left axis, in mm/a) and $\Delta T_a$ (red, right axis, in °C/a) at the site AU-Rig.](outputs/figures/midterm-report/empirical-return-periods.png)

**Checking the fit:**

*Q-Q plot:*

![Q-Q plot for observed and modelled values of $P$ at site AU-Rig.](outputs/figures/midterm-report/qq-plot.png)

*Return-level plot with observations:*

![Observed and modelled return levels for $P$ at site AU-Rig.](outputs/figures/midterm-report/return-level.png)

*Goodness-of-fit measure:*

RSS: 0.00 (Site AU-Rig, variable $P$)

**Table of parameters:**

The following table lists the parameters relating to the extreme value analysis of all time series. It contains the name of the distribution with the best fit, its RSS score, as well as location and scale parameter of the fitted distribution as determined by `distfit`'s `fit_transform()`. Additionally, the return levels for the periods T = 10, 20, and 50 years are provided. The have been calculated with `scipy.stats`'s `genextreme.ppf()` method.

| Site | variable | distribution | RSS | location | scale | $T_{10}$ | $T_{20}$ | $T_{50}$ |
|------|----------|--------------|----------|-------|-------|--------|-------|----------|
| AU-Rig | TA_ERA_DIFF | uniform | 0.10 | 5.67 | 25.32 | 11.64 $\pm$ ? °C | 14.94 $\pm$ ? °C | 21.68 $\pm$ ? °C |
| AU-Rig | P_ERA | uniform | 0.00 | 14.78 | 37.09 | 39.85 $\pm$ ? mm | 44.70 $\pm$ ? mm | 51.04 $\pm$ ? mm |
| CA-Ca3 | TA_ERA_DIFF | uniform | 4.96 | 15.95 | 0.28 | 7.80 $\pm$ ? °C | 8.55 $\pm$ ? °C | 9.66 $\pm$ ? °C |
| CA-Ca3 | P_ERA | exponential | 0.00 | 32.58 | 22.91 | 70.08 $\pm$ ? mm | 74.69 $\pm$ ? mm | 79.84 $\pm$ ? mm |
| CN-Nmn | TA_ERA_DIFF | uniform | 0.23 | 5.54 | 4.36 | 8.18 $\pm$ ? °C | 8.94 $\pm$ ? °C | 10.05 $\pm$ ? °C |
| CN-Nmn | P_ERA | uniform | 0.00 | 15.46 | 107.29 | 72.34 $\pm$ ? mm | 93.70 $\pm$ ? mm | 130.13 $\pm$ ? mm |
| FR-Pue | TA_ERA_DIFF | exponential | 1.34 | 5.45 | 1.08 | 7.27 $\pm$ ? °C | 7.53 $\pm$ ? °C | 7.85 $\pm$ ? °C |
| FR-Pue | P_ERA | pareto | 0.00 | -4.29$\times 10^9$ | 4.29$\times 10^9$ | 88.16 $\pm$ ? mm | 96.29 $\pm$ ? mm | 105.73 $\pm$ ? mm |
| US-Whs | TA_ERA_DIFF | uniform | 0.33 | 5.49 | 16.23 | 7.76 $\pm$ ? °C | 8.47 $\pm$ ? °C | 9.60 $\pm$ ? °C |
| US-Whs | P_ERA | uniform | 0.00 | 10.84 | 64.07 | 44.02 $\pm$ ? mm | 52.72 $\pm$ ? mm | 65.33 $\pm$ ? mm |

## 5. Discussion

### 5.1 Answering the research questions

### 5.2 Limitations:

- ERA5 is gridded, not measured at the towers

## 6. References

**FLUXNET tower sites**:

| Site ID | Citation | Access date|
|---------|----------|------------|
| FR-Pue | Joffre, R., Limousin, J., Kempf, J., Ourcival, J., Piquemal, K., Veuillen, L. (2026). Fluxnet Archive Product from Puechabon, 2000-01-01–2026-09-06, FLUXNET, https://hdl.handle.net/11676/zX4eolqNe8xbcMScyT2IQ9XV | 2026-11-20 |
| CA-Ca3 | T. Andrew Black (2026), AmeriFlux FLUXNET-1F CA-Ca3 British Columbia - Pole sapling Douglas-fir stand, Ver. v1.3_r1, AmeriFlux AMP, (Dataset). https://doi.org/10.17190/AMF/3027312 | 2026-11-20 |
| AU-Rig | Beringer, J., McHugh, I. (2026): Riggs Creek FLUXNET Release 2026_r1 . Version  2026_r1. Terrestrial Ecosystem Research Network (TERN). (Dataset). | 2026-11-20 |
| CN-Nmn | Li, Y. (2026). Fluxnet Archive Product from Naiman, 2015–2019, FLUXNET, https://hdl.handle.net/11676/0v70myjZ6UGZr9O6hJG55c-t | 2026-11-20 |
| US-Whs | Russ Scott (2026), AmeriFlux FLUXNET-1F US-Whs Walnut Gulch Lucky Hills Shrub, Ver. v1.3_r1, AmeriFlux AMP, (Dataset). https://doi.org/10.17190/AMF/1984574 | 2026-11-20 |

**FLUXNET network**:

Pastorello et al. (2020), Scientific Data 7, 225, https://doi.org/10.1038/s41597-020-0534-3.

**ERA5 dataset**:

ERA5-Land. Muñoz-Sabater et al. (2021) ESSD 13, 4349–4383, doi:10.5194/essd-13-4349-2021. Contains modified Copernicus Climate Change Service information (2026). Accessed on 2026-11-21.

**Methods and packages**:

| Method | Package |
|--------|---------|
| `acf` | `statsmodels.tsa.stattools` |
| `original_test`, `sens_slope` | `pymannkendall` |
| `pettitt_test` | `pyhomogeneity` |
| `ppf`, `fit` | `scipy.stats.genextreme` |
| `fit_transform`, `plot_summary`, `summary`, `qqplot` | `distfit` |