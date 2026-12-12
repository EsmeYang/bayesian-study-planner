"""Acceptance tests, independent hand calculations, and Google API mocks."""
from datetime import date, datetime, timedelta
from itertools import product
from unittest.mock import Mock
from zoneinfo import ZoneInfo

import numpy as np
import pytest

from src.bayesian_model import ACTIONS, CONCEPTS, STATES
from src.calendar_integration import add_event_to_calendar, create_study_event, get_busy
from src.decision import evaluate, model
from src.scenarios import SCENARIOS, evidence_for
from src.scheduling import earliest_slot, exam_proximity, plan_today, study_window

NOW = datetime(2026, 12, 12, 9, tzinfo=ZoneInfo("America/Vancouver"))
EXAM = date(2026, 12, 15)


def scores_for(name):
    *concepts, stress, days = SCENARIOS[name]
    return evaluate(evidence_for(concepts, stress, "Near" if days <= 7 else "Far"))


def mock_calendar(busy=()):
    service = Mock()
    service.freebusy.return_value.query.return_value.execute.return_value = {
        "calendars": {"primary": {"busy": [
            {"start": start.isoformat(), "end": end.isoformat()} for start, end in busy
        ]}},
    }
    return service


def test_network_size_and_all_cpt_columns():
    assert model().check_model()
    assert len(model().nodes()) == 8
    assert len(model().edges()) == 9
    for cpd in model().get_cpds():
        assert np.allclose(cpd.get_values().sum(axis=0), 1)
        assert np.all((cpd.values >= 0) & (cpd.values <= 1))


def test_hand_calculation():
    rows = {row["action"]: row for row in scores_for("Struggling student")}
    # Baseline success .12, baseline stress .68. Intensive adds .375 and .33.
    assert rows["Intensive Study"]["success"] == pytest.approx(.495)
    assert rows["Intensive Study"]["risk"] == pytest.approx(.98)
    assert rows["Intensive Study"]["utility"] == pytest.approx(-.7)
    assert rows["Rest Day"]["utility"] == pytest.approx(-3.5)


def test_variable_elimination_marginalizes_unobserved_concept():
    rows = evaluate({"Concept1": "Hard/High", "Concept2": "Easy/High",
                     "Stress": "Low", "DaysUntilExam": "Far"})
    rest = next(row for row in rows if row["action"] == "Rest Day")
    assert rest["success"] == pytest.approx(.2 * .795 + .2 * .705 + .3 * .675 + .3 * .585)


@pytest.mark.parametrize(("name", "action"), [
    ("Struggling student", "Intensive Study"),
    ("Intermediate student", "Light Review"),
    ("Advanced student", "Rest Day"),
    ("Difficulty-only: all hard", "Intensive Study"),
])
def test_scenario_policy(name, action):
    assert scores_for(name)[0]["action"] == action


def test_only_difficulty_changes_all_three_actions():
    rows = [evaluate(evidence_for((*concepts,), "Low", "Far"))[0]["action"] for concepts in (
        ("Easy/High", "Easy/High", "Easy/High"),
        ("Hard/High", "Easy/High", "Easy/High"),
        ("Hard/High", "Hard/High", "Hard/High"),
    )]
    assert rows == ["Rest Day", "Light Review", "Intensive Study"]


@pytest.mark.parametrize("concept", CONCEPTS)
def test_independent_mastery_inputs(concept):
    evidence = dict.fromkeys(CONCEPTS, "Hard/Low") | {"Stress": "High", "DaysUntilExam": "Near"}
    before = {row["action"]: row["success"] for row in evaluate(evidence)}
    after = evaluate({**evidence, concept: "Hard/High"})
    assert all(row["success"] > before[row["action"]] for row in after)


def test_256_complete_profiles_maximize_expected_utility():
    root_names = (*CONCEPTS, "Stress", "DaysUntilExam")
    count = 0
    winners = set()
    for states in product(*(STATES[name] for name in root_names)):
        rows = evaluate(dict(zip(root_names, states)))
        assert {row["action"] for row in rows} == set(ACTIONS)
        for row in rows:
            assert 0 <= row["success"] <= 1 and 0 <= row["risk"] <= 1
            assert row["utility"] == pytest.approx(
                100 * row["success"] - 40 * row["risk"] - 2.2 * row["hours"]
            )
        assert rows[0]["utility"] == pytest.approx(max(row["utility"] for row in rows))
        winners.add(rows[0]["action"])
        count += 1
    assert count == 256 and winners == set(ACTIONS)


@pytest.mark.parametrize(("days", "bucket"), [(0, "Near"), (7, "Near"), (8, "Far")])
def test_date_bucket_boundary(days, bucket):
    assert exam_proximity(NOW.date() + timedelta(days=days), NOW.date()) == bucket


def test_past_exam_rejected_and_exam_day_has_no_study_window():
    with pytest.raises(ValueError):
        study_window(NOW, NOW.date() - timedelta(days=1))
    assert study_window(NOW, NOW.date()) is None


def test_unordered_overlapping_busy_intervals_and_exact_boundary():
    hour = lambda h: NOW + timedelta(hours=h)
    assert earliest_slot((hour(0), hour(8)), [(hour(3), hour(6)), (hour(1), hour(4))], 2) == hour(6)


def test_fragmented_calendar_falls_back_to_light_then_to_rest():
    rows = scores_for("Struggling student")
    window = study_window(NOW, EXAM)
    busy = [(NOW + timedelta(hours=offset), NOW + timedelta(hours=offset + 2))
            for offset in (2, 6, 10)]
    _, light = plan_today(rows, window, busy)
    assert light["action"] == "Light Review"
    _, rest = plan_today(rows, window, [window])
    assert rest["action"] == "Rest Day"
    assert create_study_event("Exam", EXAM, rest) is None


@pytest.mark.parametrize(("name", "hours"), [("Struggling student", 5), ("Intermediate student", 1)])
def test_model_to_google_freebusy_and_insert(name, hours):
    window = study_window(NOW, EXAM)
    service = mock_calendar()
    options, plan = plan_today(scores_for(name), window, get_busy(service, *window))
    query = service.freebusy.return_value.query
    query.assert_called_once_with(body={"timeMin": window[0].isoformat(),
                                       "timeMax": window[1].isoformat(),
                                       "items": [{"id": "primary"}]})
    assert options[0]["feasible"]
    event = create_study_event("Exam", EXAM, plan)
    start, end = (datetime.fromisoformat(event[key]["dateTime"]) for key in ("start", "end"))
    assert start > NOW and end - start == timedelta(hours=hours)
    assert end.date() < EXAM
    assert create_study_event(" exam ", EXAM, plan)["id"] == event["id"]
    add_event_to_calendar(service, event, NOW)
    service.events.return_value.insert.assert_called_once_with(calendarId="primary", body=event)
    assert query.call_count == 2


def test_calendar_rejects_conflict_expiry_and_rest_without_inserting():
    _, plan = plan_today(scores_for("Struggling student"), study_window(NOW, EXAM))
    event = create_study_event("Exam", EXAM, plan)
    service = mock_calendar([(NOW, NOW + timedelta(hours=6))])
    for body, now, match in [(event, NOW, "busy"), (event, NOW + timedelta(hours=1), "expired"),
                             (None, NOW, "Rest")]:
        with pytest.raises(ValueError, match=match):
            add_event_to_calendar(service, body, now)
    service.events.assert_not_called()


def test_calendar_errors_fail_closed():
    service = mock_calendar()
    service.freebusy.return_value.query.return_value.execute.return_value = {
        "calendars": {"primary": {"errors": [{"reason": "notFound"}]}}
    }
    with pytest.raises(RuntimeError, match="availability"):
        get_busy(service, *study_window(NOW, EXAM))
    service.events.assert_not_called()


def test_slots_round_up_to_google_calendar_second_precision():
    window = (NOW + timedelta(microseconds=500000), NOW + timedelta(hours=3))
    busy = [(NOW, NOW + timedelta(hours=1, microseconds=500000))]
    assert earliest_slot(window, busy, 1) == NOW + timedelta(hours=1, seconds=1)
    assert earliest_slot(window, [], 1) == NOW + timedelta(seconds=1)
