"""Figures and the CPU forecasting helper for the half-hourly exercise."""
from pathlib import Path
from functools import lru_cache
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)
LABELS = {"gpp": "GPP (µmol CO₂ m⁻² s⁻¹)", "et": "ET (mm per 30 min)",
          "nee": "NEE (µmol CO₂ m⁻² s⁻¹)", "shf": "SHF (W m⁻²)"}
COLORS = {"nee": "#804821", "shf": "#a03046", "gpp": "#008258", "et": "#196db0", "temperature": "#bc4330",
          "rain": "#5244aa", "radiation": "#ab7310", "soil_water": "#80563c", "vpd": "#a22c76"}
WEATHER = {"radiation": "Sunlight (W m⁻²)", "temperature": "Air temperature (°C)",
           "rain": "Rain (mm per 30 min)", "vpd": "Vapour pressure deficit (hPa)",
           "soil_water": "Soil water (%)"}
MODEL_COLORS = {"LM": "#bc7412", "RF": "#334653", "AutoGluon": "#cb4281",
                "Chronos": "#7658b4", "Yesterday": "#bc7412"}


def finish(fig, file):
    fig.savefig(OUT / file, dpi=150, bbox_inches="tight")
    if plt.get_backend().lower() != 'agg':
        plt.show()
    plt.close(fig)


def time_axis(ax):
    ax.xaxis.set_major_locator(mdates.DayLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    ax.set_xlabel("Tower local standard time")


def full_record(data):
    fig, axes = plt.subplots(4, 1, figsize=(12, 8), sharex=True, layout="constrained")
    for ax, (t, unit) in zip(axes, LABELS.items()):
        ax.plot(data.index, data[t], color=COLORS[t], lw=.28, alpha=.72, rasterized=True)
        ax.set_ylabel(unit)
    axes[0].set_title("Hartheim · six years of half-hourly flux estimates", loc="left")
    axes[-1].xaxis.set_major_locator(mdates.YearLocator())
    axes[-1].xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    axes[-1].set_xlabel("Tower local standard time · each value represents 30 minutes")
    finish(fig, "full_record.png")


def weather_view(window, title, filename, gap=None, limits=None):
    fig = plt.figure(figsize=(14, 7), layout="constrained")
    columns = fig.add_gridspec(1, 2, width_ratios=[1, 1])
    for column, labels in enumerate([LABELS, WEATHER]):
        panels = columns[column].subgridspec(len(labels), 1)
        first = None
        for row, (key, label) in enumerate(labels.items()):
            ax = fig.add_subplot(panels[row], sharex=first)
            if first is None:
                first = ax
            if gap is not None:
                ax.axvspan(gap[0], gap[-1]+pd.Timedelta(minutes=30), color="#fff0cb")
            if key == "rain":
                ax.bar(window.index, window[key], width=1/48, color=COLORS[key])
            else:
                ax.plot(window.index, window[key], color=COLORS[key], lw=1.35)
            ax.set_title(label, loc="left", fontsize=10, color=COLORS[key], fontweight="bold")
            if limits is not None:
                low, high = limits[key].min(), limits[key].max()
                ax.set_ylim(low-.05*(high-low), high+.05*(high-low))
            time_axis(ax)
            if row < len(labels)-1:
                ax.tick_params(labelbottom=False)
                ax.set_xlabel("")
            ax.spines[["top", "right"]].set_visible(False)
    fig.suptitle(title, fontsize=15)
    finish(fig, filename)


def week(data, start, filename):
    periods = pd.date_range(start, periods=7*48, freq="30min")
    w = data.loc[periods]
    weather_view(w, f"Hartheim · {periods[0]:%d}–{periods[-1]:%d %B %Y} · {w.rain.sum():.1f} mm rain",
                 filename, limits=data.loc["2025-06"])


def outage(data, gap):
    window = data.loc[gap[0]-pd.Timedelta(days=2):gap[-1]+pd.Timedelta(days=1)]
    weather_view(window, "Simulated flux outage · shading marks the five missing days", "outage.png", gap=gap)


def score_table(reference, predictions):
    from sklearn.metrics import r2_score
    rows = []
    for flux in reference:
        frame = pd.DataFrame({name: result[flux] for name, result in predictions.items()})
        frame["reference"] = reference[flux]
        frame = frame.dropna()
        for name in predictions:
            error = frame[name] - frame.reference
            rows.append((name, flux, len(frame), np.sqrt((error**2).mean()),
                         r2_score(frame.reference, frame[name]), error.abs().mean()))
    return pd.DataFrame(rows, columns=["method", "flux", "n", "RMSE", "R2", "MAE"]).set_index(["method", "flux"])


def comparison(reference, predictions, filename):
    metrics = score_table(reference, predictions)
    rows = len(predictions)
    fig, grid = plt.subplots(rows, len(reference.columns), figsize=(3.9*len(reference.columns), 2.85*rows), squeeze=False,
                             sharex="col", sharey="col", layout="constrained")
    for col, flux in enumerate(reference):
        unit = LABELS[flux]
        frame = pd.DataFrame({name: value[flux] for name, value in predictions.items()})
        frame["reference"] = reference[flux]
        frame = frame.dropna()
        bounds = [frame.min().min(), frame.max().max()]
        for row, name in enumerate(predictions):
            ax = grid[row, col]
            ax.plot(bounds, bounds, color="#868a8b", lw=1)
            ax.scatter(frame.reference, frame[name], s=13, alpha=.58, color=MODEL_COLORS[name], linewidth=0)
            score = metrics.loc[(name, flux)]
            ax.text(.035, .96, f"RMSE {score.RMSE:.3g}   R² {score.R2:.2f}", transform=ax.transAxes,
                    va="top", fontsize=9, bbox=dict(facecolor="white", alpha=.85, edgecolor="none"))
            ax.set_aspect("equal", adjustable="box")
            ax.set_ylabel(name + " prediction")
            if row == 0:
                ax.set_title(unit, color=COLORS[flux], fontweight="bold")
            if row == rows-1:
                ax.set_xlabel("Tower reference")
    finish(fig, Path(filename).stem+"_scatter.png")

    timeline(predictions, filename, reference)


def timeline(predictions, filename, reference=None):
    first = next(iter(predictions.values()))
    fig, axes = plt.subplots(len(first.columns), 1, figsize=(12, 2.25*len(first.columns)+1),
                             sharex=True, layout="constrained")
    for ax, flux in zip(axes, first):
        if reference is not None:
            ax.plot(reference.index, reference[flux], color=COLORS[flux], lw=2.4, label="Tower reference")
        for name, result in predictions.items():
            ax.plot(result.index, result[flux], color=MODEL_COLORS[name], lw=1.5, label=name)
        ax.set_ylabel(LABELS[flux])
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(ncol=len(predictions)+1, loc="upper left")
    if len(first) == 48:
        axes[-1].xaxis.set_major_locator(mdates.HourLocator(byhour=[0,4,8,12,16,20]))
        axes[-1].xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
        axes[-1].set_xlabel("20 July 2025 · tower local standard time")
    else:
        time_axis(axes[-1])
    finish(fig, filename)


def mae(reference, predictions):
    scores = pd.DataFrame({name: values.sub(reference).abs().mean()
                           for name, values in predictions.items()}).T
    return scores.rename_axis("model")


@lru_cache(maxsize=1)
def _pipeline():
    import torch
    from chronos import Chronos2Pipeline
    torch.set_num_threads(2)
    return Chronos2Pipeline.from_pretrained(str(ROOT / "chronos-2"), device_map="cpu",
                                            torch_dtype=torch.float32, local_files_only=True)


def chronos(history, dates, weather=None):
    """Separate tasks keep the other flux hidden. Preserve the regular clock with NaNs."""
    keys = [] if weather is None else list(weather.columns)
    tasks = []
    fluxes = [flux for flux in LABELS if flux in history]
    for flux in fluxes:
        local = history[[flux] + keys].tail(8192).copy()
        local.loc[local.isna().any(axis=1)] = np.nan
        task = {"target": local[flux].to_numpy(dtype="float32")}
        if keys:
            task["past_covariates"] = {k: local[k].to_numpy(dtype="float32") for k in keys}
            task["future_covariates"] = {k: weather[k].to_numpy(dtype="float32") for k in keys}
        tasks.append(task)
    quantiles, _ = _pipeline().predict_quantiles(tasks, prediction_length=len(dates),
                       quantile_levels=[0.5], context_length=8192, cross_learning=False)
    return pd.DataFrame({flux: q[0, :, 0].cpu().numpy() for flux, q in zip(fluxes, quantiles)}, index=dates)


def forecast_series(history, future):
    """Forecast each column independently from only the supplied observations."""
    tasks = [{"target": history[col].to_numpy(dtype="float32")} for col in history]
    quantiles, _ = _pipeline().predict_quantiles(
        tasks, prediction_length=len(future), context_length=len(history),
        quantile_levels=[0.5], cross_learning=False)
    return pd.DataFrame({col: q[0, :, 0].cpu().numpy() for col, q in zip(history, quantiles)},
                        index=future)


def forecast_examples(histories, averages, series, filename, forecasts=None, references=None, scores=None):
    """Three dates for one variable; keep the forecast panels wide enough to inspect peaks."""
    unit = {**LABELS, **WEATHER}[series]
    fig, grid = plt.subplots(3, 2, figsize=(14, 8), sharey=True,
                             gridspec_kw={"width_ratios": [1.1, 1]}, layout="constrained")
    for row, (start, history) in enumerate(histories.items()):
        left, right = grid[row]
        left.plot(history.index, history[series], color="#51696f", lw=1.1, label="Tower history")
        left.set_title(f"{history.index[0]:%d %b} – {history.index[-1]:%d %b %Y}", loc="left")
        dates = averages[start].index
        right.plot(dates, averages[start][series], color="#be750c", lw=1.9, label="12-day average")
        right.set_facecolor("#faf6ee")
        if forecasts is not None:
            right.plot(dates, forecasts[start][series], color="#7548a8", lw=1.8, label="Chronos-2")
        if references is not None:
            right.plot(dates, references[start][series], color="#007b69", lw=1.5, label="Tower record")
        if scores is not None:
            result = scores.loc[(start, slice(None), series), :].droplevel([0, 2])
            caption = "     ".join(f"{name}: RMSE {r.RMSE:.3g}  ·  R² {r.R2:.2f}"
                                   for name, r in result.iterrows())
            right.set_xlabel(caption, fontsize=10)
        right.set_title(f"{dates[0]:%d}–{dates[-1]:%d %b %Y}  ·  forecast", loc="left")
        for ax, interval in ((left, 3), (right, 1)):
            ax.xaxis.set_major_locator(mdates.DayLocator(interval=interval))
            ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
            ax.spines[["top", "right"]].set_visible(False)
            ax.margins(x=0)
        right.grid(axis="x", color="#ded9cd", lw=.8)
    fig.suptitle(unit, fontsize=16, fontweight="bold")
    handles = grid[0,0].get_legend_handles_labels()[0] + grid[0,1].get_legend_handles_labels()[0]
    fig.legend(handles=handles, loc="outside lower center", ncol=len(handles), frameon=False)
    finish(fig, filename)


def screen_quality(data, weather):
    observed = data.copy()
    flags = {feature: feature+"_qc" for feature in weather}
    flags.update(gpp="nee_qc", et="le_qc", nee="nee_qc", shf="shf_qc")
    for variable, flag in flags.items():
        observed[variable] = data[variable].where(data[flag].isin([0, 1]))
    return observed


def fit_autogluon(flux, train):
    import tempfile
    from autogluon.tabular import TabularPredictor
    model = TabularPredictor(label=flux, problem_type="regression", eval_metric="mean_absolute_error",
                             path=str(Path(tempfile.mkdtemp(prefix="hartheim_")) / flux), verbosity=0)
    cut = int(len(train) * .85)
    # Three alternatives vary tree complexity on the historical validation split.
    candidates = {
        "GBM": [{}, {"num_leaves": 7, "min_data_in_leaf": 60, "ag_args": {"name_suffix": "Shallow"}},
                {"num_leaves": 15, "learning_rate": .035, "min_data_in_leaf": 35,
                 "ag_args": {"name_suffix": "Smooth"}}],
        "XT": [{"n_estimators": 60}, {"n_estimators": 100, "min_samples_leaf": 5,
                                      "ag_args": {"name_suffix": "Smooth"}}],
        "RF": {"n_estimators": 60},
    }
    model.fit(train.iloc[:cut], tuning_data=train.iloc[cut:], refit_full="best", set_best_to_refit_full=True, hyperparameters=candidates, time_limit=45, num_bag_folds=0, num_stack_levels=0, num_cpus=2)
    model.leaderboard(silent=True).to_csv(OUT / f"autogluon_{flux}_candidates.csv", index=False)
    assert model.model_best.endswith("_FULL")
    print(flux.upper(), model.model_best, "refitted on", len(train), "rows")
    return model


def model_report(**predictors):
    """Show the validation MAE of each candidate and its weight in the final prediction."""
    scores, weights = {}, {}
    for flux, predictor in predictors.items():
        board = predictor.leaderboard(silent=True).dropna(subset=["score_val"])
        scores[flux] = -board.set_index("model")["score_val"]  # AutoGluon reports negative MAE.
        best = predictor.model_best
        if best.startswith("WeightedEnsemble"):
            children = predictor.model_info(best)["children_info"].values()
            parts = [pd.Series(child["model_weights"]) for child in children]
            share = pd.concat(parts, axis=1).fillna(0).mean(axis=1)
        else:
            share = pd.Series({best: 1.0})
        share.index = share.index.str.removesuffix("_FULL")
        weights[flux] = share

    print("Final prediction weights (%)")
    print(pd.DataFrame(weights).fillna(0).mul(100).round(1).sort_index().to_string())
    print("\nHistorical validation MAE (lower is better within each flux)")
    print(pd.DataFrame(scores).sort_index().to_string(float_format=lambda value: f"{value:.4g}"))


def coefficients(gpp_lm, et_lm, nee_lm, shf_lm):
    steps = {"temperature": ("Temperature (+1 °C)", 1), "vpd": ("VPD (+1 hPa)", 1),
             "radiation": ("Sunlight (+100 W m⁻²)", 100), "soil_water": ("Soil water (+1 %-point)", 1),
             "rain": ("Rain (+1 mm/30 min)", 1)}
    slopes = pd.DataFrame({"gpp": gpp_lm.coef_, "et": et_lm.coef_, "nee": nee_lm.coef_, "shf": shf_lm.coef_}, index=gpp_lm.feature_names_in_)
    slopes.to_csv(OUT / "lm_coefficients_per_unit.csv", index_label="sensor")
    shown = slopes.mul([steps[s][1] for s in slopes.index], axis=0)
    shown.index = [steps[s][0] for s in slopes.index]
    fig, axes = plt.subplots(2, 2, figsize=(12, 6), layout="constrained")
    for ax, flux in zip(axes.flat, shown):
        ax.barh(shown.index, shown[flux], color=COLORS[flux])
        ax.invert_yaxis()
        ax.axvline(0, color="grey", lw=1)
        ax.set_title(LABELS[flux])
    fig.suptitle("Change in predicted flux for each labelled sensor increase")
    finish(fig, "lm_coefficients.png")


def shuffle_sensors(reference, weather, baseline, models, history):
    rng = np.random.default_rng(17)
    baseline_error = ((baseline-reference)**2).mean().pow(.5)
    results = {}
    for sensor in weather:
        errors = []
        for repeat in range(3):
            shuffled = weather.copy()
            shuffled[sensor] = rng.permutation(weather[sensor])
            if history is None:
                changed = pd.DataFrame({f: m.predict(shuffled) for f, m in zip(LABELS, models)}, index=weather.index)
            else:
                changed = chronos(history, weather.index, shuffled)
            errors.append(((changed-reference)**2).mean().pow(.5) - baseline_error)
        results[sensor] = pd.concat(errors, axis=1).mean(axis=1)
    return pd.DataFrame(results).T


def chronos_cache_key(reference, weather, baseline, history):
    import hashlib
    import inspect
    import importlib.metadata
    digest = hashlib.sha256()
    for frame in (reference, weather, baseline, history):
        digest.update(pd.util.hash_pandas_object(frame, index=True).values.tobytes())
        digest.update(str(tuple(frame.columns)).encode())
    for func in (chronos, _pipeline, shuffle_sensors):
        digest.update(inspect.getsource(func).encode())
    digest.update((ROOT/"chronos-2"/"SOURCE.txt").read_bytes())
    digest.update(importlib.metadata.version("chronos-forecasting").encode())
    return digest.hexdigest()


def importance_plot(previous, name, reference, weather, baseline, *, models=None, history=None):
    """Reuse the saved Chronos shuffles only when the data, model and calculation match."""
    import json
    cache = OUT / "chronos_permutation_cache.json"
    key = chronos_cache_key(reference, weather, baseline, history) if history is not None else None
    saved = json.loads(cache.read_text()) if key and cache.exists() else {}
    if key and saved.get("key") == key:
        result = pd.DataFrame(saved["importance"])
    else:
        result = shuffle_sensors(reference, weather, baseline, models, history)
        if key:
            cache.write_text(json.dumps({"key": key, "importance": result.to_dict()}))
    previous[name] = result
    previous[name].to_csv(OUT / f"{name}_importance.csv", index_label="sensor")
    rows = len(previous)
    fig, grid = plt.subplots(rows, 4, figsize=(17, 2.1*rows+.6), squeeze=False,
                             sharex="col", layout="constrained")
    labels = ["Air temperature", "VPD", "Sunlight", "Soil water", "Rain"]
    for row, (method, table) in enumerate(previous.items()):
        for col, (flux, unit) in enumerate(LABELS.items()):
            ax = grid[row, col]
            ax.barh(labels, table.loc[["temperature","vpd","radiation","soil_water","rain"], flux],
                    color=MODEL_COLORS[method])
            ax.invert_yaxis()
            ax.axvline(0, color="#575b60", lw=1)
            ax.set_ylabel(method)
            ax.spines[["right","top"]].set_visible(False)
            if row == 0:
                ax.set_title(unit, color=COLORS[flux], fontweight="bold")
            if row == rows-1:
                ax.set_xlabel("Increase in gap RMSE after shuffling")
    finish(fig, f"{name}_importance.png")


def save_sensitivity(reference, predictions, flags):
    measured = reference.copy()
    measured["gpp"] = reference["gpp"].where(flags.nee_qc.eq(0))
    measured["et"] = reference["et"].where(flags.le_qc.eq(0))
    measured["nee"] = reference["nee"].where(flags.nee_qc.eq(0))
    measured["shf"] = reference["shf"].where(flags.shf_qc.eq(0))
    mae(measured, predictions).to_csv(OUT / "measured_input_gap_mae.csv")
