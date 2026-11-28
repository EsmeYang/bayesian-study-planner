import math

import pytest

from src.evaluation import (
    BASELINE,
    VARIABLE_STATES,
    run_sensitivity_analysis,
    run_exhaustive_evaluation,
)


# ==========================================
# Sensitivity Analysis Tests
# ==========================================


def test_six_variables_evaluated():
    df = run_sensitivity_analysis()
    assert len(df) == 6


def test_mastery_improves_readiness():
    df = run_sensitivity_analysis()

    row = df[df["Variable"] == "Mastery"].iloc[0]

    assert row["Readiness Change"] > 0
    assert row["Readiness Change"] == pytest.approx(0.25)


def test_stress_reduces_readiness():
    df = run_sensitivity_analysis()

    row = df[df["Variable"] == "Stress"].iloc[0]

    assert row["Readiness Change"] < 0


def test_stress_increases_stress_risk():
    df = run_sensitivity_analysis()

    row = df[df["Variable"] == "Stress"].iloc[0]

    assert row["Stress Change"] > 0


def test_exam_proximity_increases_stress_risk():
    df = run_sensitivity_analysis()

    row = df[df["Variable"] == "DaysUntilExam"].iloc[0]

    assert row["Stress Change"] > 0


def test_probability_bounds():
    df = run_sensitivity_analysis()

    columns = [
        "Readiness Before",
        "Readiness After",
        "Stress Before",
        "Stress After",
    ]

    for column in columns:
        assert df[column].between(0, 1).all()


def test_baseline_not_modified():
    original = BASELINE.copy()

    run_sensitivity_analysis()

    assert BASELINE == original


# ==========================================
# Exhaustive Evaluation Tests
# ==========================================


@pytest.fixture(scope="module")
def exhaustive_results():
    return run_exhaustive_evaluation()


def test_all_64_profiles_evaluated(exhaustive_results):
    assert len(exhaustive_results) == 64


def test_no_duplicate_profiles(exhaustive_results):
    variables = list(VARIABLE_STATES.keys())

    assert not exhaustive_results.duplicated(
        subset=variables
    ).any()


def test_exhaustive_probability_bounds(exhaustive_results):
    assert exhaustive_results[
        "Exam Readiness"
    ].between(0, 1).all()

    assert exhaustive_results[
        "Stress Risk"
    ].between(0, 1).all()


def test_all_recommendations_valid(exhaustive_results):
    valid_actions = {
        "Intensive Study",
        "Light Review",
        "Rest Day",
    }

    assert set(
        exhaustive_results["Recommended Action"]
    ).issubset(valid_actions)


def test_recommendations_maximize_utility(exhaustive_results):
    for _, row in exhaustive_results.iterrows():

        action = row["Recommended Action"]

        best_utility = max(
            row["Intensive Study EU"],
            row["Light Review EU"],
            row["Rest Day EU"],
        )

        assert row[f"{action} EU"] == pytest.approx(
            best_utility
        )

        assert row[
            "Best Expected Utility"
        ] == pytest.approx(best_utility)


def test_recommendations_are_personalized(exhaustive_results):
    assert exhaustive_results[
        "Recommended Action"
    ].nunique() > 1


def test_no_missing_values(exhaustive_results):
    assert not exhaustive_results.isna().any().any()


def test_all_utilities_are_finite(exhaustive_results):
    columns = [
        "Intensive Study EU",
        "Light Review EU",
        "Rest Day EU",
    ]

    for column in columns:
        assert all(
            math.isfinite(value)
            for value in exhaustive_results[column]
        )