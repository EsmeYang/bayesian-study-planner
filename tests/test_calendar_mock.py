from unittest.mock import patch
from datetime import datetime, timezone
import pytest
from src.calendar_integration import create_study_event, add_event_to_calendar

@patch('src.calendar_integration.get_calendar_service')
def test_api_insert(service):
    event = create_study_event('Light Review', datetime(2026,12,2,12,tzinfo=timezone.utc))
    api = service.return_value.events.return_value
    api.insert.return_value.execute.return_value = {'id':'test-event'}
    assert add_event_to_calendar(event)['id']=='test-event'
    api.insert.assert_called_once_with(calendarId='primary',body=event)

@patch('src.calendar_integration.get_calendar_service')
def test_rest_never_calls_api(service):
    with pytest.raises(ValueError): add_event_to_calendar(None)
    service.assert_not_called()
