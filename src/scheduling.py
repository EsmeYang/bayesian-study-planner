"""Find today's earliest feasible slot for the highest-utility action."""
from datetime import datetime, time, timedelta, timezone


def exam_proximity(exam_date, today):
    days = (exam_date - today).days
    if days < 0:
        raise ValueError("Choose today or a future exam date.")
    return "Near" if days <= 7 else "Far"


def study_window(now, exam_date):
    if now.utcoffset() is None:
        raise ValueError("Use a timezone-aware current time.")
    exam_proximity(exam_date, now.date())
    if now.date() == exam_date:
        return None
    opening = datetime.combine(now.date(), time(8), tzinfo=now.tzinfo)
    closing = datetime.combine(now.date(), time(21), tzinfo=now.tzinfo)
    earliest = max(opening, now + timedelta(minutes=15))
    return (earliest, closing) if earliest < closing else None


def ceil_second(moment):
    """Round up to Calendar event precision without entering a busy interval."""
    if moment.microsecond:
        moment = moment.replace(microsecond=0) + timedelta(seconds=1)
    return moment


def earliest_slot(window, busy, hours):
    if window is None:
        return None
    start, stop = (moment.astimezone(timezone.utc) for moment in window)
    start = ceil_second(start)
    duration = timedelta(hours=hours)
    for left, right in sorted((left.astimezone(timezone.utc), right.astimezone(timezone.utc))
                              for left, right in busy):
        if right <= start:
            continue
        if start + duration <= min(left, stop):
            return start.astimezone(window[0].tzinfo)
        start = ceil_second(max(start, right))
    return start.astimezone(window[0].tzinfo) if start + duration <= stop else None


def plan_today(rows, window, busy=()):
    options = []
    for row in rows:
        hours = row["hours"]
        start = earliest_slot(window, busy, hours) if hours else None
        options.append({**row, "start": start, "feasible": not hours or start is not None})
    return options, next(option for option in options if option["feasible"])
