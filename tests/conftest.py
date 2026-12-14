import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from data.database import initialize_database  # noqa: E402


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    """Every test gets its own throw-away database."""
    monkeypatch.setenv("MEDICYCLE_DB", str(tmp_path / "test.db"))
    initialize_database()
    return tmp_path / "test.db"
