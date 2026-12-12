"""Exact inference and maximum expected utility."""
from functools import lru_cache

from pgmpy.inference import VariableElimination

from src.bayesian_model import ACTIONS, create_bayesian_network


@lru_cache(maxsize=1)
def model():
    return create_bayesian_network()


def evaluate(evidence, stress_weight=40.0):
    inference = VariableElimination(model())
    rows = []
    for action, hours in ACTIONS.items():
        context = {**evidence, "Action": action}
        success = inference.query(["ExamSuccess"], evidence=context, show_progress=False)
        risk = inference.query(["StressRisk"], evidence=context, show_progress=False)
        p_success = float(success.get_value(ExamSuccess="High"))
        p_risk = float(risk.get_value(StressRisk="High"))
        rows.append({
            "action": action, "hours": hours, "success": p_success, "risk": p_risk,
            "utility": 100 * p_success - stress_weight * p_risk - 2.2 * hours,
        })
    # Quantize only for tie detection, then favor the shorter action.
    return sorted(rows, key=lambda row: (-round(row["utility"], 10), row["hours"]))
