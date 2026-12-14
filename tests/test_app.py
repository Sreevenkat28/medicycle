from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parent.parent
PAGES = ["about", "how_it_works", "directory", "safety_disposal"]


@pytest.mark.parametrize("page", PAGES)
def test_page_renders_with_demo_banner(page):
    at = AppTest.from_file(str(ROOT / "pages" / f"{page}.py"), default_timeout=15).run()
    assert not at.exception
    assert any("DEMO ONLY" in w.value for w in at.warning)


def test_directory_empty_state():
    at = AppTest.from_file(str(ROOT / "pages" / "directory.py"), default_timeout=15).run()
    at.text_input(key="directory_search").set_value("zzz-no-match").run()
    assert any("No sample programs match" in i.value for i in at.info)


def test_entry_point_renders_home():
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=15).run()
    assert not at.exception
    assert at.title[0].value == "MediCycle"
    assert any("DEMO ONLY" in w.value for w in at.warning)
