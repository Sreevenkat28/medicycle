# MediCycle

**Medicine waste reduction & donation platform (prototype).** It connects people who have unused,
unopened medicines with charitable organizations that may be able to use them.

> MediCycle never handles medicine and gives no medical advice. Registering or offering a medicine is
> not approval: only the receiving organization decides, and it arranges any handover itself.

## Features

| Feature | Where |
|---|---|
| Opening story | **Home**: a smooth, scroll-driven animation in seven scenes (cabinet → inside the bottle → one pill → admin check → globe of real cities → handover → donation card). |
| Sign-in first | Signed-out visitors see only **Sign in** and a short **About** page. Every other page needs an account. |
| Accounts and roles | **Sign in**: one account can be a **vendor** (gives medicine), an **organization** (receives medicine), or both, chosen at sign-up. People see only their own role's pages; the admin sees everything and can add a second role to an account. Admins can't sign up; see below. |
| Listing medicine | **Vendor → List an item**: a donation card with medicine, strength, form, quantity, expiry month, batch/lot, manufacturer, 1–3 photos and four safety declarations. |
| Admin review | **Admin → Review queue**: an admin checks the photos, details and expiry against a checklist before an item goes into stock, or rejects it with a note the vendor sees. Admins also verify organizations. |
| Stock and claiming | **Organization → Stock**: verified organizations claim admin-checked items, answer direct offers, post requests and record receipt. |
| Problems and returns | Vendors and organizations can **report a problem** (wrong details, damage, expiry, recall…) or **request a return**. Admins resolve each report with a note. |
| Expiry information | Every item shows its expiry month, days left and the organization's minimum shelf life. Items expire automatically when their month ends. |
| Directory | **Explore**: real, sourced donation and take-back programs plus verified organizations, for 120 cities in 66 countries. |
| Dark mode | The **Dark** switch at the top of every page. |
| About, safety, expiry, sources, FAQ, privacy, terms | **Information**. |

### Free donations only

MediCycle never sells medicine and shows no prices. In most countries, selling medicine without a pharmacy
licence is illegal, so the app supports free donations only.

### Real information only

- `data/directory.py` lists real public programs, each with its website, a source link and the date it
  was checked. MediCycle isn't affiliated with them, so items can't be sent to them through the app.
- Organizations on MediCycle are shown publicly only after an admin verifies them.
- There is no sample or demo data.

### Item lifecycle

```
SUBMITTED ──admin approves──▶ LISTED (in stock) ──claim / offer──▶ ACCEPTED ──received──▶ COMPLETED
    │  ▲                         │  offer ▶ PENDING ──decline──▶ DECLINED ──relist──▶ LISTED
    ▼  └─resubmit── REJECTED ◀───┘ (admin)
Any active state ──▶ WITHDRAWN (vendor) / RETURNED (approved return) / EXPIRED (automatic)
```

### Admin account

There's exactly one admin account, tied to the owner's email, and no admin sign-up. The code holds only a hash
of that email because this repo is public. The account is created the first time the owner's email is used on
the Admin tab, and its password is always this secret:

- **Streamlit Cloud**: App settings → Secrets → `MEDICYCLE_ADMIN_PASSWORD = "a-long-secret"` (10+ characters).
- **Locally**: `export MEDICYCLE_ADMIN_PASSWORD=...`

To use a different admin sign-in, set `MEDICYCLE_ADMIN_USERNAME` as well. Any other admin account loses the role.

The admin can act as every role but sees one at a time: the **View** dropdown in the top bar switches between
Admin, Organization and Vendor, and each view shows only that role's page and buttons.

Never commit the password. To change the admin password, change the secret and restart.

### Email codes

Signing up and every sign-in (admin included) need a 6-digit code sent by email. Codes last 10 minutes, work once
and allow 5 tries. Until email is set up, nobody can sign in.

**Google Apps Script (recommended):** codes are sent from your Gmail, about 100 a day. Follow the steps at the top of
[apps_script/Code.gs](apps_script/Code.gs), then add to Secrets:

```toml
MEDICYCLE_MAIL_URL = "https://script.google.com/macros/s/.../exec"
MEDICYCLE_MAIL_TOKEN = "same value as the script's SECRET"
```

**Or SMTP:**

```toml
MEDICYCLE_SMTP_USER = "sender@gmail.com"
MEDICYCLE_SMTP_PASSWORD = "app-password"   # for Gmail, a Google app password, not the normal one
```

Other providers: also set `MEDICYCLE_SMTP_HOST` and `MEDICYCLE_SMTP_PORT` (465, or 587 for STARTTLS).

### Password reset

Resets use codes instead of email:

- At sign-up, everyone gets a one-time **recovery code**. **Forgot password?** (username + code) sets a
  new password and gives out a new code.
- Lost the code too? An admin can make a **reset code** (Admin → Accounts), valid once for 24 hours.
- Signed-in users can change their password or get a new recovery code under **My account → Security**.

Passwords and codes are hashed with PBKDF2-SHA256, and wrong codes count toward the sign-in lockout.

Passwords are hashed with PBKDF2-SHA256. After 5 failed sign-ins, an account
is locked for 15 minutes. Photos are re-encoded, which strips location data, and only admins and
verified organizations can see them.

## Architecture

```
pages/        Streamlit UI (no SQL)
components/   style (light + dark CSS), opening story (story.py), session (sign-in state), report form, ui building blocks
services/     auth_service, admin_service, issue_service, photos, donation_service, ngo_service, validation, expiry, geo, workflow, availability
data/         SQLite schema (database.py), queries (repository.py), real program directory (directory.py)
tests/        pytest + Streamlit AppTest, with an isolated temp DB per test (221 tests)
```

## Run locally

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
python -m pytest -q
```

Optional environment variables: `MEDICYCLE_DB` (database path), `MEDICYCLE_ADMIN_PASSWORD`, `MEDICYCLE_ADMIN_USERNAME`.

## Deploy

Pushes to `main` run CI (GitHub Actions) and redeploy on Streamlit Community Cloud (`app.py`).
The hosted SQLite file is ephemeral, so accounts, items and photos reset when the app restarts. A real launch needs a managed database.

## Before any real use

See [CHANGELOG.md](CHANGELOG.md). Legal, pharmacy, privacy, partner
verification and authentication decisions (D-01 to D-08) are still open.
