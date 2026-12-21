# %% 1a. Six years of carbon, water and heat fluxes
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
import lesson

root = Path(lesson.__file__).parent
data = pd.read_csv(root / "half_hourly.csv.gz", index_col="time", parse_dates=["time"]).asfreq("30min")
weather = ["temperature", "vpd", "radiation", "soil_water", "rain"]
# GPP and NEE track carbon, ET tracks water loss, and SHF tracks sensible heat transfer.
# QC 0 or 1 retains measured inputs and good-quality archive gap fills.
gap = pd.date_range("2025-07-06", periods=5*48, freq="30min")
observed = lesson.screen_quality(data, weather)
print(f"{len(data):,} half-hours from {data.index.min():%Y-%m-%d} through {data.index.max():%Y-%m-%d}")
lesson.full_record(observed)

# %% 1b. A dry week
lesson.week(observed, "2025-06-16", "dry_week.png")

# %% 1c. A rainy week
lesson.week(observed, "2025-06-02", "wet_week.png")

# %% 1d. Five missing days
reference = observed.loc[gap, ["gpp", "et", "nee", "shf"]].copy()
observed.loc[gap, ["gpp", "et", "nee", "shf"]] = np.nan
gap_weather = observed.loc[gap, weather]
assert reference.notna().all().all()
assert gap_weather.notna().all().all() and len(gap_weather) == 240
lesson.outage(observed, gap)

# %% 2. Gap filling with a linear model
past = observed.loc[observed.index < gap[0]].tail(8192)
gpp_train = past[weather + ["gpp"]].dropna()
et_train = past[weather + ["et"]].dropna()
nee_train = past[weather + ["nee"]].dropna()
shf_train = past[weather + ["shf"]].dropna()

gpp_lm = LinearRegression().fit(gpp_train[weather], gpp_train["gpp"])
et_lm = LinearRegression().fit(et_train[weather], et_train["et"])
nee_lm = LinearRegression().fit(nee_train[weather], nee_train["nee"])
shf_lm = LinearRegression().fit(shf_train[weather], shf_train["shf"])

lm_gap = pd.DataFrame(index=gap)
lm_gap["gpp"] = gpp_lm.predict(gap_weather)
lm_gap["et"] = et_lm.predict(gap_weather)
lm_gap["nee"] = nee_lm.predict(gap_weather)
lm_gap["shf"] = shf_lm.predict(gap_weather)
predictions = {"LM": lm_gap}
lesson.comparison(reference, predictions, "lm_comparison.png")

# %% 2b. Linear coefficients and weather importance
lesson.coefficients(gpp_lm, et_lm, nee_lm, shf_lm)
importance = {}
lesson.importance_plot(importance, "LM", reference, gap_weather, lm_gap, models=(gpp_lm, et_lm, nee_lm, shf_lm))

# %% 3. Gap filling with machine learning (random forest)
gpp_forest = RandomForestRegressor(n_estimators=80, min_samples_leaf=5, max_features=.75, random_state=17, n_jobs=2)
et_forest = RandomForestRegressor(n_estimators=80, min_samples_leaf=5, max_features=.75, random_state=17, n_jobs=2)
nee_forest = RandomForestRegressor(n_estimators=80, min_samples_leaf=5, max_features=.75, random_state=17, n_jobs=2)
shf_forest = RandomForestRegressor(n_estimators=80, min_samples_leaf=5, max_features=.75, random_state=17, n_jobs=2)
gpp_forest.fit(gpp_train[weather], gpp_train["gpp"])
et_forest.fit(et_train[weather], et_train["et"])
nee_forest.fit(nee_train[weather], nee_train["nee"])
shf_forest.fit(shf_train[weather], shf_train["shf"])

rf_gap = pd.DataFrame(index=gap)
rf_gap["gpp"] = gpp_forest.predict(gap_weather)
rf_gap["et"] = et_forest.predict(gap_weather)
rf_gap["nee"] = nee_forest.predict(gap_weather)
rf_gap["shf"] = shf_forest.predict(gap_weather)
predictions["RF"] = rf_gap
lesson.comparison(reference, predictions, "lm_rf.png")

# %% 3b. Weather importance in the random forest
lesson.importance_plot(importance, "RF", reference, gap_weather, rf_gap, models=(gpp_forest, et_forest, nee_forest, shf_forest))

# %% 4. Gap filling with AutoML (AutoGluon)
gpp_auto = lesson.fit_autogluon("gpp", gpp_train)
et_auto = lesson.fit_autogluon("et", et_train)
nee_auto = lesson.fit_autogluon("nee", nee_train)
shf_auto = lesson.fit_autogluon("shf", shf_train)

lesson.model_report(GPP=gpp_auto, ET=et_auto, NEE=nee_auto, SHF=shf_auto)

auto_gap = pd.DataFrame(index=gap)
auto_gap["gpp"] = gpp_auto.predict(gap_weather)
auto_gap["et"] = et_auto.predict(gap_weather)
auto_gap["nee"] = nee_auto.predict(gap_weather)
auto_gap["shf"] = shf_auto.predict(gap_weather)
predictions["AutoGluon"] = auto_gap
lesson.comparison(reference, predictions, "with_autogluon.png")

# %% 5. Weather importance in AutoGluon
lesson.importance_plot(importance, "AutoGluon", reference, gap_weather, auto_gap, models=(gpp_auto, et_auto, nee_auto, shf_auto))

# %% 6. Gap filling with a pretrained model (Chronos-2)
predictions["Chronos"] = lesson.chronos(past, gap, gap_weather)
lesson.comparison(reference, predictions, "with_chronos.png")
lesson.score_table(reference, predictions).to_csv(lesson.OUT / "gap_metrics.csv")
scores = lesson.mae(reference, predictions)
print(scores.round(4))
print("Scored half-hours:", reference.count().to_dict())
scores.to_csv(lesson.OUT / "gap_mae.csv")
lesson.save_sensitivity(reference, predictions, data.loc[gap])
pd.concat({"reference": reference, **predictions}, axis=1).to_csv(lesson.OUT / "gap_predictions.csv")

# %% 6b. Weather importance in Chronos-2
lesson.importance_plot(importance, "Chronos", reference, gap_weather, predictions["Chronos"], history=past)

# %% 7a. Three forecasts from an average day
series = ["gpp", "et", "nee", "shf", "temperature", "radiation"]
show_series = "gpp"  # Choose a variable to display.
starts = ["2022-05-28", "2021-07-12", "2021-05-21"]
histories, averages = {}, {}
for start in starts:
    dates = pd.date_range(start, periods=3*48, freq="30min")
    history = observed.loc[observed.index < dates[0], series].tail(12*48)
    average_day = history.groupby(history.index.time).mean()
    histories[start] = history
    averages[start] = average_day.loc[dates.time].set_axis(dates)

lesson.forecast_examples(histories, averages, show_series, "forecast_average.png")

# %% 7b. Add Chronos
forecasts = {}
for start in starts:
    forecasts[start] = lesson.forecast_series(histories[start], averages[start].index)
lesson.forecast_examples(histories, averages, show_series, "forecast_before_reveal.png", forecasts)

# %% 7c. Reveal and score the three days
references, scores = {}, {}
for start in starts:
    references[start] = observed.loc[averages[start].index, series]
    predictions_for_date = {"Average": averages[start], "Chronos": forecasts[start]}
    scores[start] = lesson.score_table(references[start], predictions_for_date)
forecast_scores = pd.concat(scores, names=["start", "method", "series"])
forecast_scores.to_csv(lesson.OUT / "forecast_metrics.csv")
forecast_scores["MAE"].unstack("series").to_csv(lesson.OUT / "forecast_mae.csv")
lesson.forecast_examples(histories, averages, show_series, "forecast.png",
                         forecasts, references, forecast_scores)
