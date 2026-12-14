# MediCycle

**Medicine waste reduction & donation platform (prototype).** It connects people who have unused,
unopened medicines with charitable organizations that may be able to use them.

> MediCycle never handles medicine and gives no medical advice. Registering or offering a medicine is
> not approval: only the receiving organization decides, and it arranges any handover itself.

## Features

| Feature | Where |
|---|---|
| Opening story | **Home**: a scroll-driven animation (bottle → pills → one pill → globe of real cities → donation card) that introduces MediCycle. |
| Medicine donation registration | **Donate → Register a donation**: a donation card with a live preview and four safety toggles. After registering, it shows real programs near you. |
| Expiry-date tracking | **Explore → Expiry tracker** and the Home "Expiring soon" list. Items auto-expire when their month passes. |
| Nearby organization directory | **Explore → Programs & organizations**: real, sourced donation and take-back programs plus organizations that joined, for 120 cities in 66 countries. |
| Donation request management | **For Organizations**: organizations join with a password, sign in, post requests, accept or decline offers, and record receipt. **Explore → Needs** shows open requests. |
| Medicine availability dashboard | **Explore → Availability**: totals, charts and a filterable list. |
| Donor self-service | **Donate → Track my donation**: progress stepper, offer, withdraw, relist, full history. |
| About, safety, sources, FAQ, privacy, terms | **Information**. |

### Real information only

- `data/directory.py` lists real public programs, each with its website, a source link and the date it
  was checked. MediCycle isn't affiliated with them, so donors can't send offers to them through the app.
  To add a program, cite an official source.
- Organizations marked "On MediCycle" registered themselves and are labelled as not verified.
- There is no sample or demo data.

### Donation lifecycle

```
LISTED ──offer──▶ PENDING ──accept──▶ ACCEPTED ──receive──▶ COMPLETED
   ▲                 │
   └──relist── DECLINED ◀──decline──┘
Any active state ──▶ WITHDRAWN (donor)  /  EXPIRED (automatic)
```

Each organization can set its own "minimum months before expiry", which is checked when an item is offered.

## Architecture

```
pages/        Streamlit UI (no SQL)
components/   style (CSS), opening story (story.py), ui building blocks (hero, tiles, cards, chips), navigation helpers
services/     validation, expiry, geo, workflow, donation_service, ngo_service, availability
data/         SQLite schema (database.py), queries (repository.py), real program directory (directory.py)
tests/        pytest + Streamlit AppTest, with an isolated temp DB per test (141 tests)
```

## Run locally

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
python -m pytest -q
```

Optional environment variable: `MEDICYCLE_DB` (database path).

## Deploy

Pushes to `main` run CI (GitHub Actions) and redeploy on Streamlit Community Cloud (`app.py`).
The hosted SQLite file is ephemeral, so data resets on restart. A real launch needs a managed database.

## Before any real use

See [CHANGELOG.md](CHANGELOG.md). Legal, pharmacy, privacy, partner
verification and authentication decisions (D-01 to D-08) are still open.
