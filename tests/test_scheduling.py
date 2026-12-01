from datetime import date, datetime, timedelta, timezone
import pytest
from src.scheduling import exam_proximity, validate_session

TODAY = date(2026, 12, 1)
NOW = datetime(2026, 12, 1, 12, tzinfo=timezone.utc)

@pytest.mark.parametrize('days,expected', [(0,'Near'),(7,'Near'),(8,'Far'),(14,'Far')])
def test_proximity(days, expected):
    assert exam_proximity(TODAY + timedelta(days=days), TODAY) == expected

def test_past_exam():
    with pytest.raises(ValueError): exam_proximity(TODAY-timedelta(days=1), TODAY)

def test_valid_session():
    start = NOW+timedelta(hours=1)
    assert validate_session(start,5,TODAY+timedelta(days=1),NOW)==start+timedelta(hours=5)

@pytest.mark.parametrize('start,hours,exam', [(NOW,1,TODAY+timedelta(days=1)),(NOW+timedelta(hours=10),5,TODAY+timedelta(days=1)),(NOW+timedelta(hours=1),1,TODAY),(NOW+timedelta(hours=1),0,TODAY+timedelta(days=1))])
def test_invalid_session(start,hours,exam):
    with pytest.raises(ValueError): validate_session(start,hours,exam,NOW)
