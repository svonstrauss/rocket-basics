"""
Rocket Basics — Dashboard Hub
=============================

Goal: one clean "front door" that points learners to:
  - web dashboards (Streamlit)
  - local simulations (Matplotlib windows)
  - notebooks (Binder/Colab + GitHub Pages)

Run:
  streamlit run app.py
"""

from __future__ import annotations

import os

import streamlit as st


REPO = "svonstrauss/rocket-basics"
BRANCH = "HEAD"


def _binder_url(urlpath: str) -> str:
    # urlpath examples:
    # - "proxy/8501/"
    # - "labpath=src/Module_01_Foundations/Learn/01_Introduction_to_Rocket_Science.ipynb"
    return f"https://mybinder.org/v2/gh/{REPO}/{BRANCH}?urlpath={urlpath}"


def _binder_labpath(path: str) -> str:
    return f"https://mybinder.org/v2/gh/{REPO}/{BRANCH}?labpath={path}"


def _colab(path: str) -> str:
    return f"https://colab.research.google.com/github/{REPO}/blob/main/{path}"


def _in_binder() -> bool:
    return bool(os.environ.get("JUPYTERHUB_SERVICE_PREFIX"))


def _binder_session_link(port: int) -> str | None:
    """
    In Binder, JupyterHub serves user servers under a prefix like:
      /user/<name>/
    Streamlit apps started via jupyter-server-proxy are exposed at:
      <prefix>proxy/<port>/
    """
    prefix = os.environ.get("JUPYTERHUB_SERVICE_PREFIX")
    if not prefix:
        return None
    if not prefix.endswith("/"):
        prefix += "/"
    return f"{prefix}proxy/{port}/"


st.set_page_config(page_title="Rocket Basics — Dashboard Hub", layout="wide")

st.markdown(
    """
<style>
  .block-container { max-width: 1200px; padding-top: 1.75rem; padding-bottom: 2rem; }
  .rb-card { border: 1px solid rgba(42,51,64,0.85); border-radius: 14px; padding: 16px; background: rgba(11,15,20,0.35); }
  .rb-muted { color: rgba(234,242,255,0.78); }
  .rb-kbd { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 0.9rem; }
</style>
""",
    unsafe_allow_html=True,
)

st.title("Rocket Basics — Dashboard Hub")
st.caption("One place to launch the dashboards and simulations (Modules 1–5).")

choice = st.radio(
    "What do you want to do next?",
    ["Launch dashboards (click around)", "Run simulations locally (full experience)", "Run notebooks (Browser: Binder/Colab)"],
    index=0,
    horizontal=True,
    key="rb_choice",
)


if choice == "Launch dashboards (click around)":
    st.markdown("### Web dashboards (Streamlit)")
    st.markdown(
        "These are the **dashboard-style** experiences. They work best in the browser and are great for quick intuition-building."
    )

    in_binder = _in_binder()

    col1, col2 = st.columns(2, gap="large")
    with col1:
        st.markdown('<div class="rb-card">', unsafe_allow_html=True)
        st.subheader("Module 3 — Propellant Explorer", anchor=False)
        st.markdown(
            "Compare propellants (Isp + density), balance combustion chemistry, and compute Δv with sliders."
        )

        if in_binder:
            same_session = _binder_session_link(8501)
            st.link_button("Open Propellant Explorer (same Binder session)", same_session, key="btn_pe_same")
            st.caption("Tip: this opens faster because it reuses your Binder session.")
        st.link_button("Open Propellant Explorer (new Binder session)", _binder_url("proxy/8501/"), key="btn_pe_new")
        st.markdown(
            "- Local: `streamlit run src/Module_03_Propulsion/Projects/Propellant_Explorer/app.py`\n"
            "- Docs: `src/Module_03_Propulsion/Projects/Propellant_Explorer/README.md`"
        )
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="rb-card">', unsafe_allow_html=True)
        st.subheader("Module 5 — Telemetry Lab", anchor=False)
        st.markdown(
            "Explore time series telemetry, missing data, anomaly detectors, and forecasting baselines with a live scorecard."
        )
        if in_binder:
            same_session = _binder_session_link(8502)
            st.link_button("Open Telemetry Lab (same Binder session)", same_session, key="btn_tl_same")
            st.caption("Tip: this opens faster because it reuses your Binder session.")
        st.link_button("Open Telemetry Lab (new Binder session)", _binder_url("proxy/8502/"), key="btn_tl_new")
        st.markdown(
            "- Local: `streamlit run src/Module_05_Astrophysics_ML/Projects/Telemetry_Lab/app.py`\n"
            "- Docs: `src/Module_05_Astrophysics_ML/Projects/Telemetry_Lab/README.md`"
        )
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("---")
    st.info(
        "Modules 1–2 have **interactive simulations**, but they open Matplotlib windows. "
        "For the best experience, run those locally (next tab)."
    )


elif choice == "Run simulations locally (full experience)":
    st.markdown("### Local simulations (Modules 1–4)")
    st.markdown(
        "These projects are the original **dashboard-style simulators** from Modules 1–3. "
        "They usually open Matplotlib windows / animations and run best on your machine."
    )

    def card(title: str, what: str, run: str, docs_path: str) -> None:
        st.markdown('<div class="rb-card">', unsafe_allow_html=True)
        st.subheader(title, anchor=False)
        st.markdown(f"**What it is:** {what}")
        st.markdown("**Run locally:**")
        st.code(run, language="bash")
        st.markdown(f"**Docs:** `{docs_path}`")
        st.markdown("</div>", unsafe_allow_html=True)

    card(
        "Module 1 — Rocket Ascent Simulator",
        "Launch simulation with thrust, drag, gravity losses, and live telemetry.",
        "cd src/Module_01_Foundations/Projects/Rocket_Ascent_Simulator\npip install -r requirements.txt\npython simulation.py",
        "src/Module_01_Foundations/Projects/Rocket_Ascent_Simulator/README.md",
    )
    card(
        "Module 1 — Conic Orbit Visualizer",
        "Explore circular/elliptic/hyperbolic trajectories and eccentricity.",
        "cd src/Module_01_Foundations/Projects/Conic_Orbit_Visualizer\npip install -r requirements.txt\npython visualizer.py",
        "src/Module_01_Foundations/Projects/Conic_Orbit_Visualizer/README.md",
    )
    card(
        "Module 2 — Satellite Constellation Propagator",
        "Propagate orbits and visualize ground tracks / coverage (GPS, Starlink, etc.).",
        "cd src/Module_02_Orbital_Mechanics/Projects/Starlink_Propagator\npip install -r requirements.txt\npython propagator.py",
        "src/Module_02_Orbital_Mechanics/Projects/Starlink_Propagator/README.md",
    )
    card(
        "Module 2 — Mars Mission Simulator",
        "Transfer geometry, launch windows, transit, and EDL explained step-by-step.",
        "cd src/Module_02_Orbital_Mechanics/Projects/Starship_Trajectory_Planner\npip install -r requirements.txt\npython mission_planner.py\npython porkchop/plotter.py",
        "src/Module_02_Orbital_Mechanics/Projects/Starship_Trajectory_Planner/README.md",
    )
    card(
        "Module 3 — Launch Vehicle Trade Simulator",
        "See how Isp, dry mass, propellant, and mission target affect payload capability.",
        "cd src/Module_03_Propulsion/Projects/Starship_Trade_Simulator\npip install -r requirements.txt\npython trade_simulator.py",
        "src/Module_03_Propulsion/Projects/Starship_Trade_Simulator/README.md",
    )
    card(
        "Module 3 — Constellation Designer",
        "Design constellation shells and visualize coverage geometry.",
        "cd src/Module_03_Propulsion/Projects/Constellation_Designer\npip install -r requirements.txt\npython designer.py",
        "src/Module_03_Propulsion/Projects/Constellation_Designer/README.md",
    )
    card(
        "Module 4 — Crew Safety Simulator",
        "G-loads + vibration response with a mass-spring-damper seat model.",
        "cd src/Module_04_Human_Factors/Projects/Crew_Safety_Simulator\npip install -r requirements.txt\npython simulator.py",
        "src/Module_04_Human_Factors/Projects/Crew_Safety_Simulator/README.md",
    )
    card(
        "Module 4 — Space Policy Risk Calculator",
        "Compare regulatory + operational risk (debris, licensing, spectrum, safety).",
        "cd src/Module_04_Human_Factors/Projects/Space_Policy_Calculator\npip install -r requirements.txt\npython calculator.py",
        "src/Module_04_Human_Factors/Projects/Space_Policy_Calculator/README.md",
    )


else:
    st.markdown("### Notebooks (run in browser)")
    st.markdown("Pick an option:")

    col1, col2 = st.columns(2, gap="large")
    with col1:
        st.markdown('<div class="rb-card">', unsafe_allow_html=True)
        st.subheader("Binder (full Jupyter environment)", anchor=False)
        st.markdown("Best for: **interactive learning** without installing Python.")
        st.link_button(
            "Start Module 1 — Intro to Rocket Science (Binder)",
            _binder_labpath("src/Module_01_Foundations/Learn/01_Introduction_to_Rocket_Science.ipynb"),
            key="btn_binder_m1",
        )
        st.link_button(
            "Start Module 5 — Anomaly Detection (Binder)",
            _binder_labpath("src/Module_05_Astrophysics_ML/Learn/02_Anomaly_Detection_Basics.ipynb"),
            key="btn_binder_m5",
        )
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="rb-card">', unsafe_allow_html=True)
        st.subheader("Colab (fastest click-and-run)", anchor=False)
        st.markdown("Best for: quick experiments, especially on Chromebooks.")
        st.link_button(
            "Start Module 1 — Intro to Rocket Science (Colab)",
            _colab("src/Module_01_Foundations/Learn/01_Introduction_to_Rocket_Science.ipynb"),
            key="btn_colab_m1",
        )
        st.link_button(
            "Start Module 5 — Forecasting Basics (Colab)",
            _colab("src/Module_05_Astrophysics_ML/Learn/03_Forecasting_Basics.ipynb"),
            key="btn_colab_m5",
        )
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("Want the rendered site?")
    st.link_button("Open the Rocket Basics website (GitHub Pages)", "https://svonstrauss.github.io/rocket-basics/", key="btn_site")

