# Module 5: Astrophysics & Machine Learning

**Duration:** 6 Weeks  
**Goal:** Learn how to use **space-style data** to build intuition and simple models (anomaly detection + forecasting).

## What is this?

Module 5 is where we connect space systems to data work:
- **Telemetry** (numbers over time)
- **Missing data** (downlink gaps)
- **Anomaly detection** (rules → rolling stats → robust methods)
- **Forecasting** (baselines, splits, error metrics)

## What can I do next?

- If you’re new: do Modules 1–4 first (physics + orbits + propulsion + human factors).
- Start with the notebooks in `Learn/`, then try the dashboard in `Projects/`.

## 🎓 Learning Path (notebooks)

| Notebook | Topics Covered | Time |
|---|---|---|
| `Learn/01_Space_Data_Basics.ipynb` ✅ | time series basics, units, missing data, plotting | 1–2 hours |
| `Learn/02_Anomaly_Detection_Basics.ipynb` ✅ | threshold rules, rolling z, robust MAD, scoring | 1–2 hours |
| `Learn/03_Forecasting_Basics.ipynb` ✅ | train/test splits, baselines, MAE/RMSE, residuals | 1–2 hours |

## 🚀 Projects (dashboards)

### 1) Telemetry Lab (Dashboard) ✅

An interactive Streamlit dashboard with two labs:
- **Anomaly Detection** (live flags + precision/recall/F1)
- **Forecasting** (baselines + error metrics)

**Run locally:**

```bash
cd Projects/Telemetry_Lab
pip install -r requirements.txt
streamlit run app.py
```

**Run in browser (Binder, one-click):**  
[Launch Telemetry Lab](https://mybinder.org/v2/gh/svonstrauss/rocket-basics/HEAD?urlpath=proxy/8502/)

Planned next:
- **Orbital Anomaly Detector** (telemetry features + anomaly flags)
- **Solar Flare / Space Weather Predictor** (forecasting + evaluation)

## Data sources (examples)

- **NOAA Space Weather Prediction Center (SWPC)** datasets
- **NASA** public mission datasets and APIs
- **ESA** open data portals

