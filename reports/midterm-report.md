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

**Towers and ERA5 data**:

| ID | ecosystem | location | elevation | ERA5 data |
|----|-----------|----------|-----------|-----------|
| FR-Pue | Broadleaf forest | Puechabon, France | ? | ? |
| CA-Ca3 | Needleleaf forest | British Columbia, Canada | ? | ? |
| AU-Rig | Grassland | Riggs Creek, Australia | ? | ? |
| CN-Nmn | Cropland | Naiman, China | ? | ? |
| US-Whs | Shrubland | Walnut Gulch Lucky Hills Shrub, USA | ? | ? |

## 3. Methods

### 3.1 Annual series

**Data preprocessing:**  
Data was loaded from the `.zip` files. The relevant variables for this analysis (`P_ERA`, `TA_ERA_DAY`, `TA_ERA_NIGHT`) and their time stamp were extracted.

**Statistics:**  
`TA_ERA_DIFF` was calculated as `TA_ERA_DAY`-`TA_ERA_NIGHT`. Data was then grouped by year; mean values were calculated for `TA_ERA_DIFF`, sums for `P_ERA`.  

**LOWESS:**  
Using `lowess` from `statsmodels.nonparametric`, smoothing lines were calculated. In the function call, `frac=0.2` was set.  

**Autocorrelation:**  
Using `acf` from `statsmodels.tsa.stattools`, autocorrelations were calculated.

### 3.2 Test for non-stationarity

**Mann-Kendall test:**  
Using `sens_slope` and `original_test` from `pymannkendall`, Sen's slope and corresponding $p$-values were calculated for the time series.

**Jump test (Pettitt):**  
Using `pettitt_test` from `pyhomogeneity`, change points and mean differences were calculated for the time series.

## 4. Results

### 4.1 Annual series

### 4.2 Test for non-stationarity

**Mann-Kendall test:**

| site | variable | Sen's slope | $p$ |
|------|----------|-------------|-----|
| FR-Pue | TA_ERA_DIFF | 0.01 | 0.00 |
| FR-Pue | P_ERA | -0.99 | 0.64 |
| CA-Ca3 | TA_ERA_DIFF | -0.00 | 0.06 |
| CA-Ca3 | P_ERA | -1.81 | 0.55 |
| US-Whs | TA_ERA_DIFF | -0.01 | 0.04 |
| US-Whs | P_ERA | -3.44 | 0.00 |
| CN-Nmn | TA_ERA_DIFF | 0.01 | 0.00 |
| CN-Nmn | P_ERA | -1.88 | 0.07 |

**Pettitt's change point test:**

| site | variable | year of jump | difference in means |
|---|---|---|---|
| FR-Pue | TA_ERA_DIFF | 34 | -0.32 |
| FR-Pue | P_ERA | 31 | 50.37 |
| CA-Ca3 | TA_ERA_DIFF | 19 | 0.10 |
| CA-CA3 | P_ERA | 19 | 80.03 |
| US-Whs | TA_ERA_DIFF | 23 | 0.25 |
| US-Whs | P_ERA | 14 | 146.65 |
| CN-Nmn | TA_ERA_DIFF | 24 | -0.22 |
| CN-Nmn | P_ERA | 18 | 91.91 |

> Say whether the two methods agree, and what autocorrelation means for your p-values.

### 4.3 Extreme value analysis

## 5. Discussion

### 5.1 Answering the research questions

### 5.2 Limitations:

- ERA5 is gridded, not measured at the towers

## 6. References

**FLUXNET tower sites**:

| Site ID | Citation | Access date|
|---------|----------|------------|
| FR-Pue | Joffre, R., Limousin, J., Kempf, J., Ourcival, J., Piquemal, K., Veuillen, L. (2026). Fluxnet Archive Product from Puechabon, 2000-01-01–2026-09-06, FLUXNET, https://hdl.handle.net/11676/zX4eolqNe8xbcMScyT2IQ9XV | 2026-1120 |
| CA-Ca3 | T. Andrew Black (2026), AmeriFlux FLUXNET-1F CA-Ca3 British Columbia - Pole sapling Douglas-fir stand, Ver. v1.3_r1, AmeriFlux AMP, (Dataset). https://doi.org/10.17190/AMF/3027312 | 2026-11-20 |
| AU-Rig | Beringer, J., McHugh, I. (2026): Riggs Creek FLUXNET Release 2026_r1 . Version  2026_r1. Terrestrial Ecosystem Research Network (TERN). (Dataset). | 2026-11-20 |
| CN-Nmn | Li, Y. (2026). Fluxnet Archive Product from Naiman, 2015–2019, FLUXNET, https://hdl.handle.net/11676/0v70myjZ6UGZr9O6hJG55c-t | 2026-11-20 |
| US-Whs | Russ Scott (2026), AmeriFlux FLUXNET-1F US-Whs Walnut Gulch Lucky Hills Shrub, Ver. v1.3_r1, AmeriFlux AMP, (Dataset). https://doi.org/10.17190/AMF/1984574 | 2026-11-20 |

**FLUXNET network**:

Pastorello et al. (2020), Scientific Data 7, 225, https://doi.org/10.1038/s41597-020-0534-3

**Additional datasets**:

| Dataset | Citation | Access date |
|---------|----------|-------------|
| ERA5-Land | Muñoz-Sabater et al. (2021) ESSD 13, 4349–4383, doi:10.5194/essd-13-4349-2021. Contains modified Copernicus Climate Change Service information (2026) | 2026-11-21 |

**Methods and packages**:

| Method | Package |
|--------|---------|
| ? | ? |