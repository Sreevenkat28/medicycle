"""Real, publicly documented medicine donation and take-back programs.

Every entry comes from the program's own website or an official/press source (source_url) and was
checked on LAST_CHECKED. MediCycle is not affiliated with any of them. Rules change, so the app always
tells people to check the program's own site before acting. To add a program, cite a source."""

LAST_CHECKED = "2026-12-13"

DONATE = "donate"
DISPOSE = "dispose"
KIND_LABEL = {DONATE: "Accepts donations", DISPOSE: "Safe disposal"}

# coverage: national | regional (a state/province) — lat/lon is the region's or country's centre,
# used only for "nearest first" sorting, not as an address.
PROGRAMS = [
    {
        "name": "SIRUM",
        "kind": DONATE, "country": "United States", "coverage": "national",
        "region": "United States (by mail; state rules vary)", "lat": 39.8283, "lon": -98.5795,
        "description": "Nonprofit that redistributes unused, unexpired medicine to safety-net clinics, "
                       "which give it to patients who couldn't otherwise afford it.",
        "accepts": "Surplus unexpired medicine from organizations and, where state law allows, individuals.",
        "how_to": "Check eligibility and request a shipping label on their website.",
        "website": "https://sirum.org/", "min_months": 0,
        "source_url": "https://www.aarp.org/health/drugs-supplements/info-2022/how-to-donate-prescription-drugs.html",
    },
    {
        "name": "SafeNetRx (Iowa Drug Donation Repository)",
        "kind": DONATE, "country": "United States", "coverage": "regional",
        "region": "Iowa, United States", "lat": 41.5868, "lon": -93.6250,
        "description": "Iowa's state prescription drug donation repository. Donated medicine goes to "
                       "uninsured and underinsured patients.",
        "accepts": "Unopened, unexpired medicines from individuals, pharmacies and medical facilities "
                   "(state rules apply; drop boxes are not used).",
        "how_to": "Contact them before donating: toll-free 1-866-282-5817 or their website.",
        "website": "https://www.safenetrx.org/", "min_months": 0,
        "source_url": "https://hhs.iowa.gov/public-health/rural-health/safenetrx",
    },
    {
        "name": "I-DROP (Illinois Drug Reuse Opportunity Program)",
        "kind": DONATE, "country": "United States", "coverage": "regional",
        "region": "Illinois, United States", "lat": 39.7817, "lon": -89.6501,
        "description": "Illinois Department of Public Health program that lets eligible unused prescription "
                       "drugs be donated and redistributed to Illinois residents in need.",
        "accepts": "Eligible prescription medicines that are unused, unexpired and in sealed, tamper-evident "
                   "packaging, through participating pharmacies and providers.",
        "how_to": "Find a participating provider on the IDPH I-DROP page.",
        "website": "https://dph.illinois.gov/topics-services/prevention-wellness/i-drop.html", "min_months": 0,
        "source_url": "https://dph.illinois.gov/topics-services/prevention-wellness/i-drop.html",
    },
    {
        "name": "Banco Farmaceutico — Recupero Farmaci Validi",
        "kind": DONATE, "country": "Italy", "coverage": "national",
        "region": "Italy (participating pharmacies in many cities)", "lat": 42.5, "lon": 12.5,
        "description": "Since 2013, Fondazione Banco Farmaceutico collects valid, unexpired medicines at "
                       "pharmacies and passes them to charities that care for people in need.",
        "accepts": "Unused medicines stored correctly, with at least 8 months before expiry.",
        "how_to": "Drop them in the collection box at a pharmacy showing the project's logo.",
        "website": "https://www.bancofarmaceutico.org/", "min_months": 8,
        "source_url": "https://www.quotidianosanita.it/scienza-e-farmaci/banco-farmaceutico-al-via-progetto-innamorati-della-solidariet-per-recupero-farmaci-validi/",
    },
    {
        "name": "DEA National Prescription Drug Take Back",
        "kind": DISPOSE, "country": "United States", "coverage": "national",
        "region": "United States", "lat": 39.8283, "lon": -98.5795,
        "description": "Twice-yearly Take Back Days (April and October), plus year-round authorized "
                       "collection sites, for safe disposal of unwanted medicines.",
        "accepts": "Unwanted or expired medicines for disposal, including controlled substances at "
                   "authorized sites.",
        "how_to": "Find a collection site on the DEA Take Back Day website.",
        "website": "https://www.dea.gov/takebackday", "min_months": 0,
        "source_url": "https://en.wikipedia.org/wiki/Drug_disposal",
    },
    {
        "name": "Return Unwanted Medicines (NatRUM)",
        "kind": DISPOSE, "country": "Australia", "coverage": "national",
        "region": "Australia (participating pharmacies)", "lat": -25.2744, "lon": 133.7751,
        "description": "Australian Government-funded program: return expired and unwanted medicines to any "
                       "participating pharmacy, free.",
        "accepts": "Prescription, over-the-counter, herbal and pet medicines, creams and liquids. "
                   "No sharps or needles.",
        "how_to": "Take them to a community pharmacy (not hospital pharmacies). Remove outer packaging.",
        "website": "https://www.health.gov.au/our-work/return-unwanted-medicines-project", "min_months": 0,
        "source_url": "https://www.health.gov.au/our-work/return-unwanted-medicines-project",
    },
    {
        "name": "Cyclamed",
        "kind": DISPOSE, "country": "France", "coverage": "national",
        "region": "France (all pharmacies)", "lat": 46.6034, "lon": 1.8883,
        "description": "Non-profit take-back scheme for household medicines, founded in 1993.",
        "accepts": "Unused or expired medicines, returned free at any pharmacy.",
        "how_to": "Take them to any pharmacy. Put cardboard boxes and leaflets in your recycling bin.",
        "website": "https://www.cyclamed.org/", "min_months": 0,
        "source_url": "https://www.connexionfrance.com/practical/what-to-do-with-your-unused-or-expired-medicine-in-france/729754",
    },
    {
        "name": "SIGRE (Punto SIGRE)",
        "kind": DISPOSE, "country": "Spain", "coverage": "national",
        "region": "Spain (pharmacies with a Punto SIGRE)", "lat": 40.4637, "lon": -3.7492,
        "description": "Non-profit system for collecting medicine leftovers and packaging at pharmacies.",
        "accepts": "Medicines you no longer need or that have expired, with their packaging.",
        "how_to": "Drop them at the Punto SIGRE container in a pharmacy.",
        "website": "https://www.sigre.es/", "min_months": 0, "source_url": "https://www.sigre.es/",
    },
    {
        "name": "Valormed",
        "kind": DISPOSE, "country": "Portugal", "coverage": "national",
        "region": "Portugal (pharmacies)", "lat": 39.3999, "lon": -8.2245,
        "description": "Non-profit that manages the return of medicine packaging and leftovers via pharmacies.",
        "accepts": "Expired or unused medicines and their packaging.",
        "how_to": "Return them to a pharmacy's Valormed container.",
        "website": "https://www.valormed.pt/", "min_months": 0, "source_url": "https://www.valormed.pt/",
    },
    {
        "name": "Health Products Stewardship Association",
        "kind": DISPOSE, "country": "Canada", "coverage": "national",
        "region": "Canada (participating provinces and pharmacies)", "lat": 56.1304, "lon": -106.3468,
        "description": "Not-for-profit that runs medication return programs at participating pharmacies.",
        "accepts": "Unused and expired medicines (check your province on their website).",
        "how_to": "Find a participating pharmacy on their website.",
        "website": "https://healthsteward.ca/", "min_months": 0, "source_url": "https://healthsteward.ca/",
    },
    {
        "name": "NHS community pharmacy returns",
        "kind": DISPOSE, "country": "United Kingdom", "coverage": "national",
        "region": "United Kingdom (community pharmacies)", "lat": 54.0, "lon": -2.5,
        "description": "NHS guidance: take unused or out-of-date medicines to a community pharmacy rather "
                       "than binning or flushing them.",
        "accepts": "Unused or out-of-date medicines and inhalers.",
        "how_to": "Take them to any community pharmacy, without outer cardboard or paper bags.",
        "website": "https://nhssomerset.nhs.uk/medicines-waste-homepage/medicines-waste-for-patients/",
        "min_months": 0,
        "source_url": "https://nhssomerset.nhs.uk/medicines-waste-homepage/medicines-waste-for-patients/",
    },
    {
        "name": "nPROUD (Kerala Drugs Control Department)",
        "kind": DISPOSE, "country": "India", "coverage": "regional",
        "region": "Kerala, India", "lat": 10.8505, "lon": 76.2711,
        "description": "Kerala government program (launched 2025) to collect unused and expired medicines "
                       "from homes for safe disposal.",
        "accepts": "Unused and expired household medicines.",
        "how_to": "Use the blue collection boxes or scheduled home collection where the program runs.",
        "website": "https://medicaldialogues.in/news/industry/pharma/kerala-health-minister-veena-george-to-inaugurate-first-ever-project-on-collection-disposal-of-expired-medicines-143709",
        "min_months": 0,
        "source_url": "https://medicaldialogues.in/news/industry/pharma/kerala-health-minister-veena-george-to-inaugurate-first-ever-project-on-collection-disposal-of-expired-medicines-143709",
    },
]
