"""Smoke tests verifying all six Streamlit pages render cleanly in Light and Dark themes."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP_DIR = Path(__file__).resolve().parents[1]

PAGES = [
    "Home.py",
    "pages/02_Product_Reliability.py",
    "pages/03_Failure_Quality.py",
    "pages/04_Warranty_Analytics.py",
    "pages/05_Survival_Statistics.py",
    "pages/06_8D_Problem_Solving.py",
]


@pytest.mark.parametrize("rel_path", PAGES)
@pytest.mark.parametrize("theme", ["Light", "Dark"])
def test_page_renders_without_exception(rel_path: str, theme: str) -> None:
    at = AppTest.from_file(str(APP_DIR / rel_path), default_timeout=60)
    at.session_state["ve_theme"] = theme
    at.run()
    assert not at.exception, f"Exception on {rel_path} ({theme}): {at.exception}"
