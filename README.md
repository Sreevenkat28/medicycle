# MediCycle

Educational prototype of a medicine-waste information and donation-coordination concept.

> **DEMO ONLY.** Fictional data only. MediCycle does not accept, approve, assess, store,
> transport or transfer any medicine, and gives no medical, pharmaceutical or legal advice.
> Real workflows stay disabled until legal, pharmacy, privacy, security and partner reviews approve them.

Full specification: [docs/](docs/Sreevenkat_MediCycle_Complete_Technical_Documentation.pdf)

## What it does

| Area | Pages |
|---|---|
| Explore | Home, About, How It Works, Program Directory (search + service-area filter), Safety & Disposal |
| Demo workspace | Demo Inquiry (validated form), Demo Dashboard, Demo Review Queue, Status History |
| Support | Help & FAQ, Privacy Notice (prototype), Terms / Disclaimer (draft) |

- Submit a fictional inquiry and get a `DEMO-XXXXXXXX` reference code (stored in local SQLite).
- Review queue: filter by status, open a record, move it through the allowed demo statuses
  (`NEW → UNDER_REVIEW → REFERRED → CLOSED`, plus `DECLINED`). Every change is logged with a timestamp and actor `DEMO_ADMIN`.
- Dashboard counts are computed from the database and labelled DEMO DATA.
- Three fictional sample inquiries are seeded on first run so the demo is not empty.

## Architecture

```
pages/        Streamlit UI only (no SQL)
components/   shared banner, footer, cards
services/     validation, workflow rules, inquiry/review services
data/         SQLite schema (database.py) + parameterized queries (repository.py)
tests/        pytest + Streamlit AppTest (isolated temp DB per test)
```

Safeguards: server-side allow-lists, parameterized SQL, DB constraints (`is_demo = 1`, status check,
foreign keys), no stack traces shown to users, form contents never logged, labels that look like
emails/phone numbers are rejected, no accounts and no uploads.

## Run locally

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
python -m pytest -q
```

Environment variables (all optional): `MEDICYCLE_DB` (database path), `MEDICYCLE_SEED_SAMPLES=false` (skip sample inquiries).

## Deploy

Pushes to `main` run CI (GitHub Actions) and redeploy on Streamlit Community Cloud
(repo `Sreevenkat28/medicycle`, branch `main`, main file `app.py`). The hosted SQLite file is
ephemeral: demo data resets on restart, which is fine for fictional data and **not** acceptable for real records.

## Known limitations / open decisions

The review queue is a demo screen, not a security boundary. Legal, partner, authentication, hosting
and retention decisions (D-01 to D-08 in the spec) are open and block any real-data use.
