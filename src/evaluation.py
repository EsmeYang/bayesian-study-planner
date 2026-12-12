"""Generate reproducible scenario, exhaustive-policy and calendar demo evidence."""
import csv
import json
from collections import Counter
from datetime import datetime, timedelta
from itertools import product
from pathlib import Path
from unittest.mock import Mock
from zoneinfo import ZoneInfo

from src.bayesian_model import CONCEPTS, STATES
from src.calendar_integration import add_event_to_calendar, create_study_event, get_busy
from src.decision import evaluate
from src.scenarios import SCENARIOS, evidence_for
from src.scheduling import exam_proximity, plan_today, study_window

INPUTS = (*CONCEPTS, "Stress", "DaysUntilExam")
ACTIONS = ("Intensive Study", "Light Review", "Rest Day")
NOW = datetime(2026, 12, 12, 9, tzinfo=ZoneInfo("America/Vancouver"))


def summarize(evidence, stress_weight=40):
    scores = evaluate(evidence, stress_weight)
    return {
        **evidence,
        **{f"{row['action']} {metric}": round(row[metric], 4)
           for row in scores for metric in ("success", "risk", "utility")},
        "Winner": scores[0]["action"],
    }


def write_csv(path, rows):
    fields = [name for name in rows[0] if all(
        not name.startswith(action + " ") for action in ACTIONS)]
    fields = [name for name in fields if name != "Winner"] + [
        f"{action} {metric}" for action in ACTIONS for metric in ("success", "risk", "utility")
    ] + ["Winner"]
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def demo_calendar(evidence, exam, intervals):
    service = Mock()
    query = service.freebusy.return_value.query
    query.return_value.execute.return_value = {
        "calendars": {"primary": {"busy": [
            {"start": start.isoformat(), "end": end.isoformat()} for start, end in intervals
        ]}},
    }
    insert = service.events.return_value.insert
    insert.return_value.execute.return_value = {"id": "simulated"}
    window = study_window(NOW, exam)
    busy = get_busy(service, *window)
    _, plan = plan_today(evaluate(evidence), window, busy)
    event = create_study_event("Demo exam", exam, plan)
    if event is not None:
        query.return_value.execute.return_value = {"calendars": {"primary": {"busy": []}}}
        add_event_to_calendar(service, event, NOW)
    return {"action": plan["action"], "event": event, "mock_inserts": insert.call_count}


def main():
    output = Path("results")
    output.mkdir(exist_ok=True)
    case_rows = []
    calendar = {}
    for name, (*concepts, stress, days) in SCENARIOS.items():
        exam = NOW.date() + timedelta(days=days)
        evidence = evidence_for(concepts, stress, exam_proximity(exam, NOW.date()))
        case_rows.append({"Scenario": name, "Exam date": exam.isoformat(), **summarize(evidence)})
        calendar[name] = demo_calendar(
            evidence, exam, [(NOW + timedelta(hours=1), NOW + timedelta(hours=3))]
        )
        if name == "Struggling student":
            calendar["Struggling student / fragmented day"] = demo_calendar(
                evidence, exam, [(NOW + timedelta(hours=hours), NOW + timedelta(hours=hours + 2))
                                 for hours in (2, 6, 10)]
            )
    write_csv(output / "scenarios.csv", case_rows)
    evidence_grid = [dict(zip(INPUTS, states)) for states in product(*(STATES[x] for x in INPUTS))]
    write_csv(output / "exhaustive.csv", [summarize(evidence) for evidence in evidence_grid])
    weights = []
    for weight in (25, 40, 55):
        counts = Counter(evaluate(evidence, weight)[0]["action"] for evidence in evidence_grid)
        weights.append({"stress_weight": weight, **{action: counts[action] for action in ACTIONS}})
    with (output / "stress_sensitivity.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(weights[0]))
        writer.writeheader()
        writer.writerows(weights)
    (output / "calendar_demo.json").write_text(json.dumps(calendar, indent=2) + "\n")
    for row in case_rows:
        print(row["Scenario"], "->", row["Winner"])
    print("Policy counts:", weights)


if __name__ == "__main__":
    main()
