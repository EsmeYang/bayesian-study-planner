import pytest

from src.scenario_evaluation import (
    run_scenario_evaluation,
)


@pytest.fixture(scope="module")
def scenario_results():
    return run_scenario_evaluation()


def test_all_three_scenarios_evaluated(
    scenario_results
):
    assert len(scenario_results) == 3


def test_scenario_names_unique(
    scenario_results
):
    assert scenario_results["Scenario"].is_unique


def test_scenario_probability_bounds(
    scenario_results
):
    assert scenario_results[
        "Exam Readiness"
    ].between(0, 1).all()

    assert scenario_results[
        "Stress Risk"
    ].between(0, 1).all()


def test_scenario_recommendations_maximize_utility(
    scenario_results
):
    for _, row in scenario_results.iterrows():

        best_utility = max(
            row["Intensive Study EU"],
            row["Light Review EU"],
            row["Rest Day EU"],
        )

        assert row[
            "Best Expected Utility"
        ] == pytest.approx(best_utility)

        action = row["Recommended Action"]

        assert row[
            f"{action} EU"
        ] == pytest.approx(best_utility)


def test_scenario_hours_match_recommendations(
    scenario_results
):
    expected_hours = {
        "Intensive Study": 5,
        "Light Review": 1,
        "Rest Day": 0,
    }

    for _, row in scenario_results.iterrows():

        assert row["Recommended Hours"] == (
            expected_hours[row["Recommended Action"]]
        )


def test_scenario_results_have_no_missing_values(
    scenario_results
):
    assert not scenario_results.isna().any().any()