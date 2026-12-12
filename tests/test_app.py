from datetime import datetime, timedelta
from unittest.mock import Mock, patch
from zoneinfo import ZoneInfo

from streamlit.testing.v1 import AppTest


def test_streamlit_profiles_and_multiple_exams():
    app = AppTest.from_file("app.py").run()
    assert not app.exception
    app.number_input[0].set_value(2).run()
    app.selectbox(key="profile0").set_value("Struggling student")
    app.selectbox(key="profile1").set_value("Advanced student")
    app.run()
    assert not app.exception
    assert any("Model recommendation: **Intensive Study**" in row.value for row in app.markdown)
    assert any("Model recommendation: **Rest Day**" in row.value for row in app.markdown)


def test_streamlit_google_writes_only_when_confirmed():
    now = datetime.now(ZoneInfo("America/Vancouver"))
    service = Mock()
    service.freebusy.return_value.query.return_value.execute.return_value = {
        "calendars": {"primary": {"busy": []}},
    }
    insert = service.events.return_value.insert
    insert.return_value.execute.return_value = {"id": "mock"}
    # Inject a future interval to make the UI test independent of wall-clock hours.
    with (patch("src.calendar_integration.get_calendar_service", return_value=service),
          patch("src.scheduling.study_window", return_value=(
              now + timedelta(hours=1), now + timedelta(hours=10)))):
        app = AppTest.from_file("app.py").run()
        app.selectbox(key="profile0").set_value("Struggling student")
        app.radio[0].set_value("Google Calendar").run()
        assert not app.exception
        app.button(key="check:0").click().run()
        insert.assert_not_called()
        app.button(key="add:0").click().run()
        assert not app.exception
        insert.assert_called_once()
        app.run()
        insert.assert_called_once()
        assert any("Google Calendar event created" in row.value for row in app.success)
