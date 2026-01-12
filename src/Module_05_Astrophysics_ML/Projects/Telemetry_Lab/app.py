"""
Telemetry Lab — Interactive Dashboard (Module 5)
================================================

Run locally:
  streamlit run app.py
"""

from __future__ import annotations

from typing import Dict, List, Tuple

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from telemetry_logic import (
    ACCENT,
    DANGER,
    GOOD,
    MUTED,
    WARN,
    apply_rolling_z_detector,
    apply_threshold_detector,
    forecasting_baselines,
    generate_space_env_index,
    generate_toy_telemetry,
    interpolate_short_gaps,
    mae,
    rmse,
    score_predictions,
    train_test_split_series,
)


# ----------------------------
# Page config + styling
# ----------------------------

st.set_page_config(page_title="Telemetry Lab", layout="wide")

st.markdown(
    f"""
<style>
  /* Keep layout readable (mobile-first-ish) */
  .block-container {{
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1200px;
  }}

  /* Subtle cards */
  .rb-card {{
    border: 1px solid rgba(42, 51, 64, 0.9);
    border-radius: 12px;
    padding: 16px;
    background: rgba(11, 15, 20, 0.35);
  }}

  /* Headline accent */
  .rb-accent {{
    color: {ACCENT};
  }}
</style>
""",
    unsafe_allow_html=True,
)


def _callout(title: str, body: str) -> None:
    st.markdown(
        f"""
<div class="rb-card">
  <div style="font-size:18px; font-weight:700;" class="rb-accent">{title}</div>
  <div style="margin-top:8px; font-size:14px; line-height:1.5;">{body}</div>
</div>
""",
        unsafe_allow_html=True,
    )


# ----------------------------
# Plot helpers
# ----------------------------


def _ranges_from_mask(index: pd.DatetimeIndex, mask: pd.Series) -> List[Tuple[pd.Timestamp, pd.Timestamp]]:
    mask_arr = np.asarray(mask.fillna(False).to_numpy(), dtype=bool)
    if len(mask_arr) == 0:
        return []

    out: List[Tuple[pd.Timestamp, pd.Timestamp]] = []
    in_run = False
    start_i = 0
    for i, v in enumerate(mask_arr):
        if v and not in_run:
            in_run = True
            start_i = i
        elif not v and in_run:
            in_run = False
            out.append((index[start_i], index[i - 1]))
    if in_run:
        out.append((index[start_i], index[-1]))
    return out


def _add_spans(fig: go.Figure, x0: pd.Timestamp, x1: pd.Timestamp, color: str, *, row: int, alpha: float = 0.12):
    fig.add_vrect(
        x0=x0,
        x1=x1,
        fillcolor=color,
        opacity=alpha,
        line_width=0,
        row=row,
        col=1,
    )


def plot_telemetry_multiplot(
    df: pd.DataFrame,
    *,
    units: Dict[str, str],
    labels: pd.DataFrame,
    flags: pd.Series | None,
    title: str,
) -> go.Figure:
    cols = ["battery_v", "temp_c", "rate_dps", "bus_current_a"]
    colors = {"battery_v": GOOD, "temp_c": ACCENT, "rate_dps": WARN, "bus_current_a": MUTED}

    fig = make_subplots(rows=len(cols), cols=1, shared_xaxes=True, vertical_spacing=0.03)
    for i, c in enumerate(cols, start=1):
        fig.add_trace(
            go.Scatter(
                x=df.index,
                y=df[c],
                mode="lines",
                name=c,
                line=dict(color=colors[c], width=1.4),
                showlegend=False,
            ),
            row=i,
            col=1,
        )

        # Missing tick marks (downlink gaps)
        missing = df[c].isna()
        if missing.any():
            y_min = float(np.nanmin(df[c].to_numpy()))
            y_max = float(np.nanmax(df[c].to_numpy()))
            fig.add_trace(
                go.Scatter(
                    x=df.index[missing],
                    y=np.full(missing.sum(), y_min + 0.02 * (y_max - y_min)),
                    mode="markers",
                    marker=dict(color=DANGER, size=4, symbol="line-ns-open"),
                    name="missing",
                    showlegend=False,
                    opacity=0.55,
                ),
                row=i,
                col=1,
            )

        # Label spans (toy ground truth)
        span_specs = [
            ("battery_sag", DANGER),
            ("temp_spike", DANGER),
            ("rate_step", DANGER),
        ]
        for label_col, color in span_specs:
            if label_col in labels.columns:
                for x0, x1 in _ranges_from_mask(labels.index, labels[label_col]):
                    _add_spans(fig, x0, x1, color, row=i, alpha=0.10)

        # Predicted flags (overlay)
        if flags is not None and flags.any():
            fig.add_trace(
                go.Scatter(
                    x=df.index[flags],
                    y=df.loc[flags, c],
                    mode="markers",
                    marker=dict(color=DANGER, size=6, symbol="circle"),
                    name="flagged",
                    showlegend=False,
                    opacity=0.9,
                ),
                row=i,
                col=1,
            )

        fig.update_yaxes(title_text=f"{c}<br>({units.get(c,'')})", row=i, col=1)

    fig.update_layout(
        title=title,
        height=860,
        template="plotly_dark",
        margin=dict(l=20, r=20, t=60, b=20),
    )
    return fig


def plot_forecast(
    train: pd.Series,
    test: pd.Series,
    preds: Dict[str, pd.Series],
    *,
    title: str,
) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=train.index, y=train.values, mode="lines", name="train", line=dict(color=GOOD, width=1.3)))
    fig.add_trace(go.Scatter(x=test.index, y=test.values, mode="lines", name="test", line=dict(color=ACCENT, width=1.3)))

    palette = [WARN, MUTED, DANGER]
    for i, (name, s_pred) in enumerate(preds.items()):
        fig.add_trace(
            go.Scatter(
                x=s_pred.index,
                y=s_pred.values,
                mode="lines",
                name=name,
                line=dict(color=palette[i % len(palette)], width=1.1, dash="dot"),
                opacity=0.9,
            )
        )

    fig.update_layout(title=title, template="plotly_dark", height=430, margin=dict(l=20, r=20, t=60, b=20))
    fig.update_yaxes(title_text="index (0–9, toy)")
    return fig


# ----------------------------
# App
# ----------------------------

st.title("Telemetry Lab")
st.caption("Module 5 dashboard — time series, missing data, anomaly detection, and forecasting baselines")

lab = st.sidebar.radio(
    "Choose a lab",
    ["Anomaly Detection", "Forecasting"],
    index=0,
)

with st.sidebar:
    st.markdown("---")
    st.markdown("**Design goal:** change one thing → get instant visual feedback.")


if lab == "Anomaly Detection":
    _callout(
        "What is this?",
        "You’re looking at a toy spacecraft telemetry dataset with injected anomalies. "
        "Use the controls to tune detectors and see how the **flags** and **scorecard** change.",
    )

    st.markdown("### 1) Dataset")
    c1, c2, c3 = st.columns(3)
    with c1:
        seed = st.number_input("Seed", min_value=0, max_value=10_000, value=42, step=1)
    with c2:
        days = st.selectbox("Duration", options=[1, 2, 3], index=1)
    with c3:
        missing_points = st.slider("Missing samples", min_value=0, max_value=200, value=40, step=10)

    data = generate_toy_telemetry(seed=int(seed), days=int(days), missing_points=int(missing_points))
    missing_any = data.df.isna().any(axis=1)

    m1, m2, m3 = st.columns(3)
    m1.metric("Rows", f"{len(data.df):,}")
    m2.metric("Missing timestamps", f"{int(missing_any.sum()):,}")
    m3.metric("Signals", f"{len(data.df.columns)}")

    st.markdown("### 2) Detector settings")
    mode = st.radio("Detector", ["Threshold rules", "Rolling z-score", "Robust rolling z (median + MAD)"], horizontal=True)

    df_filled = interpolate_short_gaps(data.df, limit=3)

    flags: pd.Series
    if mode == "Threshold rules":
        col1, col2, col3 = st.columns(3)
        with col1:
            battery_low = st.slider("battery_v low (V)", min_value=26.0, max_value=28.0, value=27.3, step=0.1)
        with col2:
            temp_high = st.slider("temp_c high (°C)", min_value=24.0, max_value=40.0, value=27.0, step=0.5)
        with col3:
            rate_high = st.slider("rate_dps high (deg/s)", min_value=0.08, max_value=0.40, value=0.15, step=0.01)

        flags = apply_threshold_detector(
            df_filled,
            thresholds={
                "battery_v_low": float(battery_low),
                "temp_c_high": float(temp_high),
                "rate_dps_high": float(rate_high),
            },
        )
    else:
        col1, col2 = st.columns(2)
        with col1:
            window = st.slider("Rolling window (minutes)", min_value=15, max_value=240, value=60, step=5)
        with col2:
            z_thr = st.slider("Z threshold", min_value=2.0, max_value=8.0, value=4.0, step=0.5)

        flags = apply_rolling_z_detector(
            df_filled,
            cols=["battery_v", "temp_c", "rate_dps"],
            window=int(window),
            z_threshold=float(z_thr),
            robust=(mode == "Robust rolling z (median + MAD)"),
        )

    st.markdown("### 3) Plot + scorecard")

    # Ground truth label for scoring (toy)
    y_true = (
        data.labels["battery_sag"].to_numpy()
        | data.labels["temp_spike"].to_numpy()
        | data.labels["rate_step"].to_numpy()
    )
    valid = ~missing_any.to_numpy()
    score = score_predictions(y_true=y_true, y_pred=flags.to_numpy(), valid=valid)

    s1, s2, s3, s4 = st.columns(4)
    s1.metric("Precision", f"{score.precision:.3f}")
    s2.metric("Recall", f"{score.recall:.3f}")
    s3.metric("F1", f"{score.f1:.3f}")
    s4.metric("Flagged points", f"{int(flags.sum()):,}")

    fig = plot_telemetry_multiplot(
        df_filled,
        units=data.units,
        labels=data.labels,
        flags=flags,
        title="Telemetry + missing data + (optional) detector flags",
    )
    st.plotly_chart(fig, use_container_width=True)

    with st.expander("Explain what you’re seeing (plain language)", expanded=False):
        st.markdown(
            """
**How to read this dashboard:**

- Each row is a different telemetry signal.
- Red shaded regions are the **toy injected anomalies** (ground truth).
- Red dots are the **detector flags** (your model’s output).
- Red tick marks are **missing samples** (downlink gaps).

**What to try next:**

- Make the detector stricter (higher threshold): fewer false alarms, but you may miss real events.
- Make it looser (lower threshold): you catch more events, but you get more false alarms.
"""
        )

    csv = df_filled.reset_index(names="timestamp").to_csv(index=False).encode("utf-8")
    st.download_button("Download dataset (CSV)", data=csv, file_name="toy_telemetry.csv", mime="text/csv")

else:
    _callout(
        "What is this?",
        "A forecasting playground using a toy “space environment index” (Kp-like). "
        "You’ll build a clean train/test split and compare simple baselines.",
    )

    st.markdown("### 1) Generate a toy index")
    c1, c2, c3 = st.columns(3)
    with c1:
        seed = st.number_input("Seed", min_value=0, max_value=10_000, value=2026, step=1, key="fc_seed")
    with c2:
        storm_count = st.slider("Storm count", min_value=0, max_value=8, value=4, step=1)
    with c3:
        noise_sigma = st.slider("Noise", min_value=0.0, max_value=0.8, value=0.25, step=0.05)

    fd = generate_space_env_index(seed=int(seed), storm_count=int(storm_count), noise_sigma=float(noise_sigma))
    s = fd.series
    train, test = train_test_split_series(s, train_frac=0.8)

    st.markdown("### 2) Baselines + metrics")
    col1, col2 = st.columns(2)
    with col1:
        rolling_k = st.slider("Rolling mean window (hours)", min_value=2, max_value=24, value=6, step=1)
    with col2:
        seasonal_period = st.slider("Seasonal naive period (hours)", min_value=12, max_value=48, value=24, step=1)

    preds = forecasting_baselines(s, test.index, rolling_k=int(rolling_k), seasonal_period=int(seasonal_period))

    # Align and score only where all baselines exist
    valid = pd.Series(True, index=test.index)
    for p in preds.values():
        valid = valid & (~p.isna())
    y = test.loc[valid].to_numpy()

    rows = []
    preds_valid: Dict[str, pd.Series] = {}
    for name, p in preds.items():
        p_v = p.loc[valid]
        preds_valid[name] = p_v
        rows.append({"model": name, "MAE": mae(y, p_v.to_numpy()), "RMSE": rmse(y, p_v.to_numpy())})

    df_metrics = pd.DataFrame(rows).sort_values("RMSE").reset_index(drop=True)
    st.dataframe(df_metrics, use_container_width=True, hide_index=True)

    fig = plot_forecast(train, test, preds_valid, title="Toy index + baseline forecasts")
    st.plotly_chart(fig, use_container_width=True)

    with st.expander("Explain the baselines (and why they matter)", expanded=False):
        st.markdown(
            """
**Why we start with baselines:**

- They are fast and explainable.
- They often beat “fancy” models that are mis-specified.

**What to try next:**

- Increase `storm_count` and watch which baseline breaks first.
- Change `seasonal_period` away from 24h and see the error grow.
- Try a longer rolling window and notice how it lags during storms.
"""
        )

    st.markdown("### 3) Quick learner exercise")
    st.info(
        "Try to make **seasonal naive** win: reduce storms and noise, then set the seasonal period to 24h."
    )

    csv = pd.DataFrame({"timestamp": s.index, "kp_toy": s.values}).to_csv(index=False).encode("utf-8")
    st.download_button("Download series (CSV)", data=csv, file_name="toy_space_index.csv", mime="text/csv")
