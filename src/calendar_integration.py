"""Google Calendar adapter. The offline demonstration needs no Google packages."""
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
SCOPES = [
    "https://www.googleapis.com/auth/calendar.events",
    "https://www.googleapis.com/auth/calendar.events.freebusy",
]


def get_calendar_service():
    """Authorize a local Google Desktop OAuth client."""
    credentials_file = BASE_DIR / "credentials.json"
    if not credentials_file.is_file():
        raise FileNotFoundError("Place your Desktop OAuth credentials.json beside app.py.")
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build

    flow = InstalledAppFlow.from_client_secrets_file(str(credentials_file), SCOPES)
    credentials = flow.run_local_server(
        port=0, authorization_prompt_message=None, timeout_seconds=300
    )
    return build("calendar", "v3", credentials=credentials, cache_discovery=False)


def get_busy(service, start, end):
    response = service.freebusy().query(body={
        "timeMin": start.isoformat(), "timeMax": end.isoformat(),
        "items": [{"id": "primary"}],
    }).execute()
    primary = response["calendars"]["primary"]
    if primary.get("errors"):
        raise RuntimeError("Google Calendar could not report primary-calendar availability.")
    return [(datetime.fromisoformat(row["start"]), datetime.fromisoformat(row["end"]))
            for row in primary["busy"]]


def create_study_event(title, exam_date, plan):
    """Create the confirmed action's event body. Rest has no event."""
    start = plan["start"]
    if start is None:
        return None
    end = (start.astimezone(timezone.utc) + timedelta(hours=plan["hours"])).astimezone(start.tzinfo)
    identity = f"{title.strip().casefold()}|{exam_date.isoformat()}|{start.date().isoformat()}"
    return {
        "id": sha256(identity.encode()).hexdigest(),
        "summary": f"BayesStudy - {title} - {plan['action']}",
        "description": f"Study session for the {exam_date.isoformat()} exam.",
        "start": {"dateTime": start.isoformat()},
        "end": {"dateTime": end.isoformat()},
        "transparency": "opaque",
    }


def add_event_to_calendar(service, event, now):
    """Recheck the exact previewed interval before inserting an event."""
    if event is None:
        raise ValueError("Rest does not create a study event.")
    start = datetime.fromisoformat(event["start"]["dateTime"])
    end = datetime.fromisoformat(event["end"]["dateTime"])
    if now >= start:
        raise ValueError("The preview has expired. Refresh the plan.")
    if get_busy(service, start, end):
        raise ValueError("The previewed slot is now busy. Refresh the plan.")
    return service.events().insert(calendarId="primary", body=event).execute()
