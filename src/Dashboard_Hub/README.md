# Rocket Basics — Dashboard Hub

This is a **single front door** for Rocket Basics.

It helps learners quickly choose:
- a **web dashboard** (Streamlit) they can click through, or
- a **local simulation** (Matplotlib window) they can run on their machine, or
- a **notebook** they can run in Binder/Colab.

## Run locally

```bash
cd src/Dashboard_Hub
pip install -r requirements.txt
streamlit run app.py
```

## Run in browser (Binder)

If you’re using the repo’s Binder setup, launch the hub here:

- `https://mybinder.org/v2/gh/svonstrauss/rocket-basics/HEAD?urlpath=proxy/8500/`

The Binder hub links will open the other dashboards **in the same session** (faster).

