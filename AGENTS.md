# Rocket Basics — Agent Guide

An educational Python project teaching aerospace/orbital mechanics through
executable simulations. Three delivery surfaces: interactive **Streamlit
dashboards**, standalone **Matplotlib simulation scripts**, and a **Quarto**
docs website. See `README.md` for the full product overview and per-project
run commands.

## Cursor Cloud specific instructions

### Python environment
- Dependencies live in a virtualenv at `.venv/` (gitignored). It is created by
  the startup update script from `binder/requirements.txt` plus `skyfield`.
- Run tools via the venv, e.g. `.venv/bin/python`, `.venv/bin/streamlit`, or
  activate with `source .venv/bin/activate`. The system `python3` does NOT have
  these packages.
- `skyfield` is required only by the Starlink Propagator
  (`src/Module_02_Orbital_Mechanics/Projects/Starlink_Propagator/propagator.py`)
  and is intentionally not listed in `binder/requirements.txt`; the update
  script installs it separately.

### Running the Streamlit dashboards (the primary demoable UI)
- Three apps: Dashboard Hub (`src/Dashboard_Hub/app.py`, port 8500),
  Propellant Explorer
  (`src/Module_03_Propulsion/Projects/Propellant_Explorer/app.py`, port 8501),
  Telemetry Lab
  (`src/Module_05_Astrophysics_ML/Projects/Telemetry_Lab/app.py`, port 8502).
- `binder/start` is the canonical launcher, but it adds
  `--server.baseUrlPath proxy/<port>` for the Binder proxy. For local dev/testing
  in the cloud VM, run each app WITHOUT `baseUrlPath` so it is reachable directly
  at `http://localhost:<port>/`, e.g.
  `.venv/bin/streamlit run src/Dashboard_Hub/app.py --server.port 8500 --server.headless true`.
- The Dashboard Hub is only a navigation "front door"; it links to the other two
  apps but does not spawn them. Start each app separately.

### Running the standalone Matplotlib simulations
- The 9 simulation scripts (Modules 1–4, entrypoints listed in `README.md`) are
  written for an interactive display and call `plt.show()`. In the headless
  cloud VM you MUST set `MPLBACKEND=Agg`, otherwise they will fail/hang trying to
  open a window. With `Agg`, `plt.show()` is a harmless no-op and the scripts run
  their computations to completion (exit 0). "Animation was deleted / non-interactive
  canvas" warnings under `Agg` are expected and benign.

### Quarto docs site (optional)
- The Quarto CLI is installed at the system level (not via pip) and persists in
  the VM snapshot. Build with `quarto render` (output to `_site/`).
- Quarto defaults to the system `python3`, which lacks Jupyter. Point it at the
  venv and use the Agg backend:
  `MPLBACKEND=Agg QUARTO_PYTHON=/workspace/.venv/bin/python quarto render`.
- A `python3` ipykernel is registered in the snapshot (`ipykernel install --user
  --name python3`); rendering executes all module notebooks and takes ~1 minute.

### Lint / test
- There is no formal linter config or automated test suite in this repo.
  For a quick sanity check use `.venv/bin/python -m compileall src scripts`,
  and validate behavior by running the apps/simulations as above.
