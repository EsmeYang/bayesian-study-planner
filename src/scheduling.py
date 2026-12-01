"""Date and scheduling rules, independent of Google credentials."""
from datetime import datetime, timedelta, timezone

NEAR_DAYS = 7


def exam_proximity(exam_date, today):
    days = (exam_date - today).days
    if days < 0:
        raise ValueError('Exam date cannot be in the past.')
    return 'Near' if days <= NEAR_DAYS else 'Far'


def validate_session(start, hours, exam_date, now):
    if start.tzinfo is None or now.tzinfo is None:
        raise ValueError('Timezone-aware times are required.')
    if hours <= 0:
        raise ValueError('Rest does not require a study event.')
    if start <= now:
        raise ValueError('Please select a future start time.')
    end = (start.astimezone(timezone.utc) + timedelta(hours=hours)).astimezone(start.tzinfo)
    if end.date() >= exam_date:
        raise ValueError('Study must finish before the exam date (exam time is unknown).')
    return end
