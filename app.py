"""BayesStudy Streamlit UI."""
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import streamlit as st

from src.calendar_integration import (
    add_event_to_calendar, create_study_event, get_busy, get_calendar_service,
)
from src.decision import evaluate
from src.scenarios import CUSTOM, SCENARIOS, evidence_for
from src.scheduling import exam_proximity, plan_today, study_window


@st.cache_data
def score(concepts, stress, proximity):
    return evaluate(evidence_for(concepts, stress, proximity))


def select_state(label, options, default, key):
    return st.selectbox(label, options, index=options.index(default), key=key)


def show_exam(index, now, google):
    profile = st.selectbox("Student profile", [CUSTOM, *SCENARIOS], key=f"profile{index}")
    c1, c2, c3, default_stress, days = SCENARIOS.get(
        profile, ("Easy/Low", "Easy/Low", "Easy/Low", "Low", 14)
    )
    key = f"{index}:{profile}"
    title = st.text_input("Exam name", f"Exam {index + 1}", key=f"title:{index}").strip()
    date = st.date_input(
        "Exam date", now.date() + timedelta(days=days), min_value=now.date(), key=f"date:{key}"
    )
    concepts = []
    for number, default in enumerate((c1, c2, c3), start=1):
        difficulty, mastery = default.split("/")
        left, right = st.columns(2)
        with left:
            difficulty = select_state(f"Concept {number} difficulty", ["Easy", "Hard"],
                                      difficulty, f"difficulty:{key}:{number}")
        with right:
            mastery = select_state(f"Concept {number} mastery", ["Low", "High"],
                                   mastery, f"mastery:{key}:{number}")
        concepts.append(f"{difficulty}/{mastery}")
    stress = select_state("Current stress", ["Low", "High"], default_stress, f"stress:{key}")
    proximity = exam_proximity(date, now.date())
    rows = score(tuple(concepts), stress, proximity)
    window = study_window(now, date)
    st.caption(f"{(date - now.date()).days} days until the exam · {proximity}")
    st.write(f"Model recommendation: **{rows[0]['action']}**")

    # Read availability only on demand. The exact result and preview are retained
    # until the user changes their inputs or explicitly refreshes.
    signature = (title, date, tuple(concepts), stress, now.date(), str(now.tzinfo))
    snapshot_key = f"availability:{index}"
    snapshot = st.session_state.get(snapshot_key)
    service = st.session_state.get("google_service")
    if google and window and rows[0]["hours"]:
        if st.button("Check Google Calendar availability", key=f"check:{index}"):
            st.session_state.pop(snapshot_key, None)
            snapshot = None
            try:
                if service is None:
                    service = get_calendar_service()
                    st.session_state["google_service"] = service
                busy = get_busy(service, *window)
                snapshot = (signature, window, busy)
                st.session_state[snapshot_key] = snapshot
            except Exception as error:
                st.error(f"Calendar availability could not be checked. {type(error).__name__}: {error}")
        if snapshot is None or snapshot[0] != signature:
            st.info("Check availability to generate a calendar preview.")
            show_scores(rows)
            return
        _, window, busy = snapshot
    else:
        busy = ()

    options, chosen = plan_today(rows, window, busy)
    show_scores(options)
    if not chosen["hours"]:
        st.success("Today's plan: Rest Day. No study block is booked.")
        return
    if not title:
        st.warning("Enter an exam name to preview the study event.")
        return
    event = create_study_event(title, date, chosen)
    st.success(f"Today's plan: {chosen['action']}")
    start = datetime.fromisoformat(event["start"]["dateTime"])
    end = datetime.fromisoformat(event["end"]["dateTime"])
    st.write(f"{start:%a, %b %d · %H:%M} to {end:%H:%M} ({end:%Z})")
    if not google:
        st.caption("Offline preview assumes an empty calendar.")
        return

    created_key = f"created:{event['id']}"
    created = st.session_state.get(created_key)
    if created is None and st.button("Confirm and add this event", key=f"add:{index}"):
        try:
            created = add_event_to_calendar(service, event, datetime.now(now.tzinfo))
            st.session_state[created_key] = created
            # Require fresh availability in other exam tabs after a booking.
            for stored in list(st.session_state):
                if stored.startswith("availability:") and stored != snapshot_key:
                    del st.session_state[stored]
        except Exception as error:
            st.error(f"The booking could not be confirmed. {type(error).__name__}: {error}")
    if created is not None:
        st.success("Google Calendar event created.")
        if created.get("htmlLink"):
            st.link_button("Open calendar event", created["htmlLink"])


def show_scores(rows):
    st.dataframe([
        {
            "Action": row["action"], "Hours": row["hours"],
            "P(Exam success)": f"{row['success']:.1%}",
            "P(High stress)": f"{row['risk']:.1%}",
            "Expected utility": round(row["utility"], 2),
            **({"Fits today": "Yes" if row["feasible"] else "No"} if "feasible" in row else {}),
        }
        for row in rows
    ], hide_index=True)


st.set_page_config(page_title="BayesStudy", layout="centered")
st.title("BayesStudy")
st.write("Plan today's study around your exam dates, concept mastery, and stress.")
mode = st.sidebar.radio("Calendar mode", ["Offline preview", "Google Calendar"])
timezone_name = st.sidebar.text_input("Time zone", "America/Vancouver")
try:
    now = datetime.now(ZoneInfo(timezone_name))
except (ZoneInfoNotFoundError, ValueError):
    st.error("Enter an IANA time zone, for example America/Vancouver.")
    st.stop()
count = st.sidebar.number_input("Upcoming exams", 1, 5, 1)
st.caption("Study window: 08:00–21:00 local time, before exam day.")
for index, tab in enumerate(st.tabs([f"Exam {number + 1}" for number in range(count)])):
    with tab:
        show_exam(index, now, mode == "Google Calendar")
