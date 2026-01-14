# Telemetry Lab (Dashboard)

An interactive **Streamlit dashboard** for Module 5 that helps learners build intuition for:

- **Telemetry time series** (what space data looks like)
- **Missing data** (downlink gaps)
- **Anomaly detection** (rules → rolling z-scores → robust MAD)
- **Forecasting baselines** (train/test split, persistence, rolling mean, seasonal naive)

## What is this and what can I do next?

- **If you’re new**: open the app and start in **Anomaly Detection**. Move sliders and watch the plots + scorecard change.
- **If you’re building a capstone**: use this as your “baseline toolbox” before you try advanced ML.

## Run locally

```bash
cd src/Module_05_Astrophysics_ML/Projects/Telemetry_Lab
pip install -r requirements.txt
streamlit run app.py
```

## Run in browser (Binder)

If you’re using the repository Binder environment, this dashboard can be accessed at:

- `https://mybinder.org/v2/gh/svonstrauss/rocket-basics/HEAD?urlpath=proxy/8502/`

Tip: you can also start from the repo’s **Dashboard Hub** (Binder) and open Telemetry Lab from there:

- `https://mybinder.org/v2/gh/svonstrauss/rocket-basics/HEAD?urlpath=proxy/8500/`

## Files

- `app.py`: the Streamlit UI (tabs + plots + explanations)
- `telemetry_logic.py`: dataset generation, detectors, and scoring helpers
- `EXPLANATION.md`: deeper explanations and learning notes

