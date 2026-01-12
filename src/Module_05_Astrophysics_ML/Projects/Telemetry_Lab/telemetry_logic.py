from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Tuple

import numpy as np
import pandas as pd


ACCENT = "#00d4ff"
DANGER = "#ff4d6d"
GOOD = "#7CFC00"
WARN = "#ffd166"
MUTED = "#c77dff"


@dataclass(frozen=True)
class TelemetryDataset:
    df: pd.DataFrame
    labels: pd.DataFrame
    units: Dict[str, str]


def _ranges_from_mask(index: pd.DatetimeIndex, mask: np.ndarray) -> List[Tuple[pd.Timestamp, pd.Timestamp]]:
    """Convert a boolean mask into inclusive (start, end) timestamp ranges."""
    mask = np.asarray(mask, dtype=bool)
    if len(mask) == 0:
        return []

    ranges: List[Tuple[pd.Timestamp, pd.Timestamp]] = []
    in_run = False
    start_i = 0

    for i, v in enumerate(mask):
        if v and not in_run:
            in_run = True
            start_i = i
        elif not v and in_run:
            in_run = False
            end_i = i - 1
            ranges.append((index[start_i], index[end_i]))

    if in_run:
        ranges.append((index[start_i], index[-1]))

    return ranges


def generate_toy_telemetry(
    *,
    seed: int = 42,
    days: int = 2,
    freq: str = "1min",
    battery_nominal_v: float = 28.0,
    battery_noise_v: float = 0.03,
    temp_nominal_c: float = 22.0,
    temp_noise_c: float = 0.20,
    rate_nominal_dps: float = 0.05,
    rate_noise_dps: float = 0.01,
    current_nominal_a: float = 8.0,
    current_noise_a: float = 0.15,
    missing_points: int = 40,
) -> TelemetryDataset:
    """Generate a small telemetry-style dataset with injected anomalies + missing data."""
    rng = np.random.default_rng(seed)

    t = pd.date_range("2026-01-01", periods=days * 24 * 60, freq=freq, tz="UTC")
    n = len(t)

    battery_v = battery_nominal_v + battery_noise_v * rng.normal(size=n)
    temp_c = temp_nominal_c + temp_noise_c * rng.normal(size=n)
    rate_dps = rate_nominal_dps + rate_noise_dps * rng.normal(size=n)
    bus_current_a = current_nominal_a + current_noise_a * rng.normal(size=n)

    labels = {
        "battery_sag": np.zeros(n, dtype=bool),
        "temp_spike": np.zeros(n, dtype=bool),
        "rate_step": np.zeros(n, dtype=bool),
        "missing_data": np.zeros(n, dtype=bool),
    }

    # Inject anomalies (index-based to keep things deterministic)
    battery_start = int(n * 0.60)
    battery_end = battery_start + 25
    battery_v[battery_start:battery_end] -= 0.9
    labels["battery_sag"][battery_start:battery_end] = True

    temp_start = int(n * 0.35)
    temp_end = temp_start + 10
    temp_c[temp_start:temp_end] += 9.0
    labels["temp_spike"][temp_start:temp_end] = True

    rate_start = int(n * 0.75)
    rate_end = rate_start + 120
    rate_dps[rate_start:rate_end] += 0.25
    labels["rate_step"][rate_start:rate_end] = True

    # Missing samples (downlink gaps)
    missing_points = int(max(0, min(n, missing_points)))
    missing_idx = rng.choice(n, size=missing_points, replace=False)
    labels["missing_data"][missing_idx] = True

    battery_v[missing_idx] = np.nan
    temp_c[missing_idx] = np.nan
    rate_dps[missing_idx] = np.nan
    bus_current_a[missing_idx] = np.nan

    df = pd.DataFrame(
        {
            "battery_v": battery_v,
            "temp_c": temp_c,
            "rate_dps": rate_dps,
            "bus_current_a": bus_current_a,
        },
        index=t,
    )

    units = {
        "battery_v": "V",
        "temp_c": "°C",
        "rate_dps": "deg/s",
        "bus_current_a": "A",
    }

    return TelemetryDataset(df=df, labels=pd.DataFrame(labels, index=t), units=units)


def interpolate_short_gaps(df: pd.DataFrame, *, limit: int = 3) -> pd.DataFrame:
    """Interpolate only short gaps (up to `limit` consecutive points) for each column."""
    return df.interpolate(limit=limit)


def rolling_zscore(x: pd.Series, *, window: int, min_periods: int = 30) -> pd.Series:
    mu = x.rolling(window=window, min_periods=min_periods).mean()
    sigma = x.rolling(window=window, min_periods=min_periods).std(ddof=0).replace(0, np.nan)
    return (x - mu) / sigma


def robust_rolling_z(x: pd.Series, *, window: int, min_periods: int = 30) -> pd.Series:
    med = x.rolling(window=window, min_periods=min_periods).median()
    mad = (x - med).abs().rolling(window=window, min_periods=min_periods).median()
    sigma_robust = (1.4826 * mad).replace(0, np.nan)
    return (x - med) / sigma_robust


def apply_threshold_detector(df: pd.DataFrame, thresholds: Dict[str, float]) -> pd.Series:
    """Union of simple rules for known columns."""
    out = pd.Series(False, index=df.index)

    if "battery_v_low" in thresholds and "battery_v" in df.columns:
        out = out | (df["battery_v"] < thresholds["battery_v_low"])

    if "temp_c_high" in thresholds and "temp_c" in df.columns:
        out = out | (df["temp_c"] > thresholds["temp_c_high"])

    if "rate_dps_high" in thresholds and "rate_dps" in df.columns:
        out = out | (df["rate_dps"] > thresholds["rate_dps_high"])

    return out.fillna(False)


def apply_rolling_z_detector(
    df: pd.DataFrame,
    *,
    cols: Iterable[str],
    window: int,
    z_threshold: float,
    robust: bool,
) -> pd.Series:
    out = pd.Series(False, index=df.index)
    for c in cols:
        if c not in df.columns:
            continue
        z = robust_rolling_z(df[c], window=window) if robust else rolling_zscore(df[c], window=window)
        out = out | (z.abs() > z_threshold)
    return out.fillna(False)


@dataclass(frozen=True)
class Score:
    tp: int
    fp: int
    fn: int
    tn: int
    precision: float
    recall: float
    f1: float


def score_predictions(*, y_true: np.ndarray, y_pred: np.ndarray, valid: np.ndarray) -> Score:
    """Score binary predictions on a valid mask."""
    y_true = np.asarray(y_true, dtype=bool)
    y_pred = np.asarray(y_pred, dtype=bool)
    valid = np.asarray(valid, dtype=bool)

    y_true_v = y_true & valid
    y_pred_v = y_pred & valid

    tp = int(np.sum(y_true_v & y_pred_v))
    fp = int(np.sum(~y_true_v & y_pred_v))
    fn = int(np.sum(y_true_v & ~y_pred_v))
    tn = int(np.sum(~y_true_v & ~y_pred_v))

    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (2 * precision * recall) / (precision + recall) if (precision + recall) else 0.0

    return Score(tp=tp, fp=fp, fn=fn, tn=tn, precision=precision, recall=recall, f1=f1)


@dataclass(frozen=True)
class ForecastDataset:
    series: pd.Series
    storm_centers: List[pd.Timestamp]


def generate_space_env_index(
    *,
    seed: int = 2026,
    days: int = 30,
    freq: str = "1h",
    baseline: float = 2.0,
    daily_amp_sin: float = 0.6,
    daily_amp_cos: float = 0.2,
    noise_sigma: float = 0.25,
    storm_count: int = 4,
    storm_amp_min: float = 2.5,
    storm_amp_max: float = 4.5,
    storm_width_min_h: int = 6,
    storm_width_max_h: int = 14,
) -> ForecastDataset:
    rng = np.random.default_rng(seed)

    t = pd.date_range("2026-01-01", periods=days * 24, freq=freq, tz="UTC")
    n = len(t)

    hours = np.arange(n)
    daily = daily_amp_sin * np.sin(2 * np.pi * hours / 24) + daily_amp_cos * np.cos(2 * np.pi * hours / 24)
    noise = noise_sigma * rng.normal(size=n)

    storm = np.zeros(n)
    storm_count = int(max(0, min(12, storm_count)))
    centers = rng.choice(np.arange(24, n - 24), size=storm_count, replace=False) if storm_count else np.array([], dtype=int)
    centers_sorted = sorted(int(c) for c in centers)
    for c in centers_sorted:
        width = int(rng.integers(storm_width_min_h, storm_width_max_h + 1))
        amp = float(rng.uniform(storm_amp_min, storm_amp_max))
        window = np.arange(n)
        storm += amp * np.exp(-0.5 * ((window - c) / width) ** 2)

    x = np.clip(baseline + daily + storm + noise, 0, 9)
    s = pd.Series(x, index=t, name="kp_toy")
    return ForecastDataset(series=s, storm_centers=[t[c] for c in centers_sorted])


def train_test_split_series(s: pd.Series, *, train_frac: float = 0.8) -> Tuple[pd.Series, pd.Series]:
    split = int(max(1, min(len(s) - 1, round(train_frac * len(s)))))
    return s.iloc[:split], s.iloc[split:]


def forecasting_baselines(
    s: pd.Series, test_index: pd.DatetimeIndex, *, rolling_k: int = 6, seasonal_period: int = 24
) -> Dict[str, pd.Series]:
    preds: Dict[str, pd.Series] = {}
    preds["persistence"] = s.shift(1).loc[test_index]
    preds[f"rolling_mean_{rolling_k}h"] = s.rolling(rolling_k).mean().shift(1).loc[test_index]
    preds[f"seasonal_naive_{seasonal_period}h"] = s.shift(seasonal_period).loc[test_index]
    return preds


def mae(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    return float(np.mean(np.abs(y_true - y_pred)))


def rmse(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    return float(np.sqrt(np.mean((y_true - y_pred) ** 2)))


__all__ = [
    "ACCENT",
    "DANGER",
    "GOOD",
    "MUTED",
    "WARN",
    "ForecastDataset",
    "Score",
    "TelemetryDataset",
    "apply_rolling_z_detector",
    "apply_threshold_detector",
    "forecasting_baselines",
    "generate_space_env_index",
    "generate_toy_telemetry",
    "interpolate_short_gaps",
    "mae",
    "rmse",
    "score_predictions",
    "train_test_split_series",
]

