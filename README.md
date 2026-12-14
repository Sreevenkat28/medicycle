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
| Medicine donation registration | **Donate → Register a donation**: step-by-step form with a live preview card and four safety toggles. Expired items are rejected. You get a reference code and a private manage code. |
| Expiry-date tracking | **Explore → Expiry tracker** and the **Home** "Expiring soon" scroller. Items auto-expire when their month passes. |
| Nearby NGO directory | **Explore → Organizations** (city, search, radius) and the **Home** "Near you" city picker. "Donate to them" pre-fills the form. |
| Donation request management | **Explore → Needs** ("I have this" pre-fills the form) and **For Organizations**: post needs, accept or decline offers, record receipt. |
| Medicine availability dashboard | **Explore → Availability**: totals, charts and a filterable list. |
| Donor self-service | **Donate → Track my donation**: a progress stepper, plus offer, withdraw, relist and full history. |
| About, safety, FAQ, privacy, terms | **Information**: one page with tabs. |

The app uses a top navigation bar with five pages (Home, Donate, Explore, For Organizations,
Information) and a clean, Apple-inspired design (`components/style.py`).

### Donation lifecycle

```
LISTED ──offer──▶ PENDING ──accept──▶ ACCEPTED ──receive──▶ COMPLETED
   ▲                 │
   └──relist── DECLINED ◀──decline──┘
Any active state ──▶ WITHDRAWN (donor)  /  EXPIRED (automatic)
```

Each organization can set its own "minimum months before expiry" (a sample rule), which is checked when an item is offered.

Try it: on **Donate → Track my donation**, use reference `DON-DEMO0001` with manage code `demo1-code1` (fictional sample).

## Architecture

```
pages/        Streamlit UI (no SQL)
components/   style (CSS), ui building blocks (hero, tiles, cards, chips), navigation helpers
services/     validation, expiry, geo, workflow, donation_service, ngo_service, availability
data/         SQLite schema (database.py), parameterized queries (repository.py), sample seed
tests/        pytest + Streamlit AppTest, with an isolated temp DB per test (134 tests)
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

See [CHANGELOG.md](CHANGELOG.md). Legal, pharmacy, privacy, partner
verification and authentication decisions (D-01 to D-08) are still open.
