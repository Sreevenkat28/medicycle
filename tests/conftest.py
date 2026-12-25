import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from data.database import initialize_database  # noqa: E402


@pytest.fixture(autouse=True)
def outbox(monkeypatch):
    """No test sends a real email: codes land in this list as (address, code)."""
    from services import auth_service, mailer
    for name in ("ADMIN_USERNAME", "ADMIN_PASSWORD", "MAIL_URL", "MAIL_TOKEN", "SMTP_USER", "SMTP_PASSWORD"):
        monkeypatch.delenv(f"MEDICYCLE_{name}", raising=False)
    auth_service._ADMIN_READY.clear()
    sent = []
    monkeypatch.setattr(mailer, "configured", lambda: True)
    monkeypatch.setattr(mailer, "send_code", lambda to, code, minutes: sent.append((to, code)))
    return sent


@pytest.fixture(autouse=True)
def run_app_py_every_time(monkeypatch):
    """Newer AppTest versions treat a pages/ folder as an old-style app and skip app.py on reruns. The real
    server doesn't once st.navigation has run, so switch that off here too."""
    from streamlit.runtime.pages_manager import PagesManager
    original = PagesManager.__init__

    def init(self, *args, **kwargs):
        PagesManager.uses_pages_directory = False
        original(self, *args, **kwargs)
    monkeypatch.setattr(PagesManager, "__init__", init)


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    """Every test gets its own throw-away database."""
    monkeypatch.setenv("MEDICYCLE_DB", str(tmp_path / "test.db"))
    initialize_database()
    return tmp_path / "test.db"
