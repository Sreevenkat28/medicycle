# Changelog and deviations from the specification

## 0.10.2 — Tab key, admin buttons and tests

- Pressing Tab after typing a password no longer sends an empty password. Enter now submits these forms too.
- My account's "Open … page" buttons work in every admin view: they switch to that view first.
- In Admin view, Home's main button is "Review items" instead of "Claim medicine", which led nowhere.
- Tests now cover email codes, the sign-in lock, per-role pages and admin views, and match the current app.

## 0.10.1 — Admin views stick

- Picking Organization or Vendor now really hides the Admin page; the chosen view was being reset when the page changed.

## 0.10.0 — Admin views

- The admin picks a view (Admin, Organization or Vendor) from a dropdown in the top bar instead of seeing every role's pages side by side. Each view shows only that role's page and buttons; switching jumps straight to that page.

## 0.9.5 — Autofill in dark mode

- Email and password boxes filled in by the browser stay dark with light text, so typed or saved details are visible.

## 0.9.4 — Dark mode readability

- Expander headers (e.g. "Forgot password?", FAQ items) no longer turn near-white after a click in dark mode, which hid their text.
- Help (?) pop-ups are dark in dark mode instead of bright white.
- The finished-step dot in the stepper has stronger contrast.

## 0.9.3 — Softer slide

- Sliding is a little slower (0.65 s) with a small bounce at the end.

## 0.9.2 — macOS-style sliding

- The highlight glides between tabs and between top-menu pages, and the new content slides in.
- Turned off for people whose device is set to reduce motion.

## 0.9.1 — Story on the sign-in page

- The opening story plays beside the sign-in form (below it on phones), and is still on Home.

## 0.9.0 — Admin access everywhere, clearer dark mode

- The admin can use the vendor and organization pages as well. An organization the admin sets up is verified at once.
- Everyone else sees only the pages and buttons for their own role and can't add roles themselves; the admin can
  (Admin → Accounts → Add a role). Signing up as both vendor and organization still works.
- Dark mode redone for current Streamlit: readable messages, hints, fields, switches and buttons on a softer background.

## 0.8.1 — Codes through Google Apps Script

- Codes can be sent by a Google Apps Script (`apps_script/Code.gs`) from the owner's Gmail, set with
  `MEDICYCLE_MAIL_URL` and `MEDICYCLE_MAIL_TOKEN`. SMTP still works as an alternative.

## 0.8.0 — Email verification codes

- Sign-up needs an email, and the account is created only after its 6-digit code is entered.
- Every sign-in, admin included, needs the password and then an emailed code. Email or username both work.
- Codes are hashed, last 10 minutes, work once and allow 5 tries. Sending is rate limited.
- Resetting a password no longer signs you in directly.
- Needs `MEDICYCLE_SMTP_USER` and `MEDICYCLE_SMTP_PASSWORD`. Schema v5 keeps existing accounts.

## 0.7.1 — Owner's admin account

- The admin account is tied to the owner's email (stored as a hash) and created on its first sign-in. Only
  `MEDICYCLE_ADMIN_PASSWORD` is needed; `MEDICYCLE_ADMIN_USERNAME` is now optional. The default `admin` account is gone.

## 0.7.0 — Sign in first

- Signed-out visitors see only a dedicated **Sign in** page and a short **About** page (with privacy and terms
  in short). Home, Explore, Information and the role pages aren't available until someone signs in.
- Simpler sign-in page: one centred form per role, with "Forgot password?" and "Create an account" folded away.
- Signing out returns to the sign-in page.

## 0.6.1 — Password reset

- **Recovery code** given at sign-up (shown once, stored hashed). **Forgot password?** on Sign in resets the
  password with the username and code, then gives out a fresh code.
- **Admin reset codes**: one-time and valid for 24 hours, for people who lost their recovery code.
- **My account → Security**: change your password or make a new recovery code.
- Wrong codes count toward the sign-in lockout. The admin password still comes from the secret.
- Schema v4 adds the recovery columns in place, so accounts from v3 are kept.

## 0.6.0 — Accounts, admin review, returns, dark mode

- **Three roles**: vendor (gives medicine), organization (receives medicine) and admin. One account can be
  both vendor and organization. Admins can't sign up; the account comes from the `MEDICYCLE_ADMIN_PASSWORD` secret.
- **Admin review before stock**: every item needs 1–3 photos plus batch, manufacturer and expiry details.
  An admin checks it against a checklist and approves it into stock or rejects it with a note.
- **Organization verification**: new organizations stay hidden and can't claim items until an admin verifies them.
- **Claiming from stock**, direct offers and requests for verified organizations.
- **Problems and returns**: vendors and organizations can report problems or request returns, and admins resolve them.
- **Expiry information** on every item: days left, the end-of-month rule and the organization's minimum.
- **Dark mode** switch.
- **Smoother story** with seven scenes (adds the admin check and the handover). Motion is eased with
  frame-rate-independent damping, heavy SVG filters are gone, and animation pauses off-screen.
- **Free donations only**: there is no selling and no prices.
- Security: PBKDF2 passwords, sign-in lockout, server-side role checks, sanitized photos.
- Schema v3: the old database is replaced automatically. The Donate and For Organizations pages are now
  replaced by Vendor, Organization, Admin and Sign in.

## 0.5.0 — Real information, opening story, worldwide

- **All fictional content removed.** No sample organizations, demo donations or demo codes. The
  directory now lists 12 real donation and take-back programs (US, Italy, France, Spain, Portugal, UK,
  Canada, Australia, India), each with its website, a source link and a "last checked" date.
- **Organizations join for real**: password sign-up and sign-in (PBKDF2-hashed), shown as self-registered
  and not verified. Only joined organizations can receive offers or post requests.
- **Opening story** on Home: a scroll-driven animation from a medicine bottle, into the pills, to one
  pill that opens into a globe of real cities, ending on a donation card.
- **Donation card**: the registration form is now styled as a card. After registering, donors see real
  programs in their country.
- **120 cities in 66 countries**. Programs that cover your whole country sort first.
- Information gains a **Sources** tab. The old demo database is replaced automatically (schema v2).

## 0.4.0 — Redesign

- New Apple-inspired look: big gradient hero headlines, stat tiles, rounded cards, pill buttons and
  tabs, a dark feature band, a horizontal "expiring soon" scroller and subtle animations.
- The sidebar is replaced by a top navigation bar with five pages: Home, Donate, Explore,
  For Organizations and Information.
- **Home** is interactive: live stats, a "Near you" city picker with the nearest organizations, and
  quick actions.
- **Donate** combines registering (with a live preview card) and tracking (with a progress stepper).
- **Explore** combines organizations, needs, availability and the expiry tracker as tabs.
- **Information** gathers About, How it works, Safety & disposal, FAQ, Privacy and Terms in one tab
  group.
- The project-documentation page and its links were removed from the app.

## 0.3.0 — Working donation platform (owner's brief)

The owner asked for the product in the original brief rather than the spec's inquiry-only demo:
donation registration, expiry-date tracking, a nearby NGO directory, donation request management
and a medicine availability dashboard. This **deliberately goes beyond spec v2.0 section 4.1**,
where real medicine listing was out of scope.

Safeguards kept from the spec:
- Organizations are fictional samples, labelled "FICTIONAL SAMPLE — NOT VERIFIED".
- No personal data is collected (no names, phone numbers, addresses, prescriptions). Text that
  looks like an email or phone number is rejected.
- MediCycle never judges suitability. Donors make four declarations (sealed, no refrigeration,
  not controlled, not recalled). Expired items are rejected and active items auto-expire.
- Only the organization accepts or declines, and any handover happens outside MediCycle.
- The organization workspace is a demo with no real sign-in (decision D-04 is still open).
- Donors have no accounts. A private manage code (stored as a SHA-256 hash) proves ownership.

Still blocking any real launch: decisions D-01 to D-08 (legal, partners, authentication, hosting,
retention, verification, support).

## 0.2.0 — Spec milestones M3–M5
Demo inquiry, review queue, dashboard and status history (replaced in 0.3.0).

## 0.1.0 — Spec milestones M1–M2
Scaffold and public information pages.
