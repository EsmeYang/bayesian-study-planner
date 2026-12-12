"""Exercise the release against a real primary calendar, then remove its test event."""
import argparse
import json
from datetime import datetime, timedelta
from pathlib import Path
from secrets import token_hex
from zoneinfo import ZoneInfo

from src.calendar_integration import (
    add_event_to_calendar,
    create_study_event,
    get_busy,
    get_calendar_service,
)
from src.decision import evaluate
from src.scenarios import SCENARIOS, evidence_for
from src.scheduling import exam_proximity, plan_today, study_window


def run(timezone_name):
    zone = ZoneInfo(timezone_name)
    service = get_calendar_service()
    now = datetime.now(zone)
    *concepts, stress, days = SCENARIOS["Intermediate student"]
    exam = now.date() + timedelta(days=days)
    window = study_window(now, exam)
    if window is None:
        raise RuntimeError("There is no study window left today in the selected time zone.")

    busy = get_busy(service, *window)
    evidence = evidence_for(concepts, stress, exam_proximity(exam, now.date()))
    _, action = plan_today(evaluate(evidence), window, busy)
    title = f"Live integration test {token_hex(4)}"
    event = create_study_event(title, exam, action)
    if event is None:
        raise RuntimeError("There is no available study block today in the selected time zone.")

    result = {
        "tested_at": now.isoformat(),
        "time_zone": timezone_name,
        "calendar": "primary",
        "oauth_desktop": "passed",
        "freebusy": "passed",
        "action": action["action"],
        "hours": action["hours"],
    }
    created = add_event_to_calendar(service, event, datetime.now(zone))
    event_id = created["id"]
    result["events_insert"] = "passed"
    try:
        actual = service.events().get(calendarId="primary", eventId=event_id).execute()
        for field in ("start", "end"):
            if datetime.fromisoformat(actual[field]["dateTime"]) != datetime.fromisoformat(event[field]["dateTime"]):
                raise RuntimeError(f"Readback mismatch in event {field}.")
        if actual["summary"] != event["summary"] or actual["id"] != event["id"]:
            raise RuntimeError("The event returned by Google does not match the test payload.")
        result["events_get_and_payload_match"] = "passed"
    finally:
        service.events().delete(calendarId="primary", eventId=event_id).execute()
        result["test_event_deleted"] = "passed"
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--timezone", default="America/Vancouver")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = run(args.timezone)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
