# MediCycle

**Medicine waste reduction & donation platform (prototype).** It connects people who have unused,
unopened medicines with charitable organizations that may be able to use them.

> **Prototype.** The organizations are fictional samples and are not verified. Do not enter
> personal information. Registering or offering a medicine is not approval: only the receiving
> organization decides, and it arranges any handover itself. MediCycle never handles medicine and
> gives no medical advice.

## Features

| Feature | Where |
|---|---|
| Medicine donation registration | **Register a Donation**: validated form with four safety declarations. Expired items are rejected. You get a reference code and a private manage code. |
| Expiry-date tracking | **Expiry Tracker**: every active item in expiry bands (expired, ≤30, ≤90, ≤180, later days). Items auto-expire when their month passes. |
| Nearby NGO directory | **Nearby Organizations**: pick your city to sort organizations by distance, with search and a radius filter. |
| Donation request management | **Organization Requests** board and the **Organization Workspace**: organizations post needs, accept or decline offers, and record receipt. Donors can offer against a request. |
| Medicine availability dashboard | **Medicine Availability**: totals and charts by medicine, city and expiry, plus a filterable list of listings. |
| Donor self-service | **My Donation**: look up a donation with your codes, offer it, withdraw it, relist it after a decline, and see its full history. |

### Donation lifecycle

```
LISTED ──offer──▶ PENDING ──accept──▶ ACCEPTED ──receive──▶ COMPLETED
   ▲                 │
   └──relist── DECLINED ◀──decline──┘
Any active state ──▶ WITHDRAWN (donor)  /  EXPIRED (automatic)
```

Each organization can set its own "minimum months before expiry" (a sample rule), which is checked when an item is offered.

Try it: on **My Donation**, use reference `DON-DEMO0001` with manage code `demo1-code1` (fictional sample).

## Architecture

```
pages/        Streamlit UI (no SQL)
components/   banner, footer, cards, table rows
services/     validation, expiry, geo, workflow, donation_service, ngo_service, availability
data/         SQLite schema (database.py), parameterized queries (repository.py), sample seed
tests/        pytest + Streamlit AppTest, with an isolated temp DB per test (147 tests)
```

## Run locally

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
python -m pytest -q
```

Optional environment variables: `MEDICYCLE_DB` (database path), `MEDICYCLE_SEED_SAMPLES=false`.

## Deploy

Pushes to `main` run CI (GitHub Actions) and redeploy on Streamlit Community Cloud (`app.py`).
The hosted SQLite file is ephemeral, so data resets on restart. A real launch needs a managed database.

## Before any real use

See [CHANGELOG.md](CHANGELOG.md) and the spec in [docs/](docs/). Legal, pharmacy, privacy, partner
verification and authentication decisions (D-01 to D-08) are still open.
