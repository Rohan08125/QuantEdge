from pathlib import Path
from streamlit.testing.v1 import AppTest


def test_dashboard():
    script = Path(__file__).resolve().parents[1] / "dashboard.py"
    app = AppTest.from_file(str(script),default_timeout=120).run()
    assert not app.exception and not app.error
    assert len(app.metric) == 7
    assert app.metric[0].value.endswith("%")
