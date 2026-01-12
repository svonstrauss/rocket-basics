# Telemetry Lab — Explanation (for learners)

This dashboard is designed to answer two questions fast:

1. **What does space data look like?**
2. **How do I detect “something changed” without black-box ML?**

It uses **toy datasets** generated in code so the dashboard is:
- fast
- offline
- reproducible

That makes it good for learning and good for GitHub Pages / Binder workflows.

---

## Key ideas (plain language)

### 1) Time series are the default “space data”

Most engineering telemetry is just **numbers over time**:
- battery voltage
- temperatures
- rates / vibration
- currents
- attitude error

### 2) Missing data is not a bug — it’s part of reality

Downlink gaps happen because:
- ground station coverage is limited
- comms dropouts happen
- onboard resets happen

Your detector should either:
- handle missing values safely, or
- explicitly label “unknown” periods

### 3) Start with baseline anomaly detectors

Before neural nets, try baselines:

- **Rules (thresholds)**: “battery_v < 27.3 V”
- **Rolling z-scores**: “this is far from the recent mean”
- **Robust rolling z-scores**: “this is far from the recent median” (better when spikes exist)

If your “fancy” model can’t beat the baselines, it’s not useful.

### 4) Always score against ground truth when you can

In real missions, ground truth labels can be:
- operator-reviewed events
- safe-mode entries
- known maneuvers
- simulated fault injection

Here we use toy injected labels so you can learn what **precision/recall** means.

---

## How this connects to real missions (multi-agency)

Every major operator (NASA, ESA, JAXA, CNSA, ISRO, Roscosmos, commercial) has:
- time series telemetry
- missing data
- anomaly detection needs

The exact sensors differ, but the workflow is the same:
**plot → baseline rules → robust statistics → only then ML**.

