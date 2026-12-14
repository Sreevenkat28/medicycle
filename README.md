# MediCycle

Educational prototype of a medicine-waste information and donation-coordination concept.

> **DEMO ONLY.** Fictional data only. MediCycle does not accept, approve, assess, store,
> transport or transfer any medicine, and gives no medical or legal advice.

Full specification: [docs/](docs/Sreevenkat_MediCycle_Complete_Technical_Documentation.pdf)

## Run locally

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
python -m pytest -q
```

## Status

Milestones M1 (scaffold) and M2 (public pages) are done. Next: demo inquiry (M3),
dashboard and review queue (M4).

## Deploy

Pushes to `main` run CI (GitHub Actions) and auto-redeploy on Streamlit Community Cloud
(main file: `app.py`).
