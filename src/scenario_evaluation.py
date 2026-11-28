from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

from src.scenarios import SCENARIOS, get_scenario
from src.decision import recommend_study_action


RESULTS_DIR = Path("results")


def run_scenario_evaluation():

    rows = []

    for name in SCENARIOS:

        evidence = get_scenario(name)

        result = recommend_study_action(evidence)

        prediction = result["prediction"]

        utilities = {
            action["action"]: action["expected_utility"]
            for action in result["all_actions"]
        }

        recommendation = result["recommendation"]

        rows.append({
            "Scenario": name,
            "Exam Readiness": prediction[
                "exam_readiness_high"
            ],
            "Stress Risk": prediction[
                "stress_risk_high"
            ],
            "Intensive Study EU": utilities[
                "Intensive Study"
            ],
            "Light Review EU": utilities[
                "Light Review"
            ],
            "Rest Day EU": utilities[
                "Rest Day"
            ],
            "Recommended Action": recommendation[
                "action"
            ],
            "Recommended Hours": recommendation[
                "hours"
            ],
            "Best Expected Utility": recommendation[
                "expected_utility"
            ],
        })

    return pd.DataFrame(rows)


def plot_scenario_comparison(df):

    ax = df.set_index("Scenario")[
        ["Exam Readiness", "Stress Risk"]
    ].mul(100).plot(
        kind="bar",
        figsize=(10, 6),
        color=["#2563EB", "#F97316"],
        width=0.6,
    )

    ax.set_title(
        "BayesStudy - Student Scenario Comparison"
    )

    ax.set_ylabel("Probability (%)")
    ax.set_xlabel("")
    ax.set_ylim(0, 110)

    for container in ax.containers:
        ax.bar_label(
            container,
            fmt="%.0f%%",
            padding=3,
        )

    plt.xticks(rotation=0)
    plt.legend()
    plt.tight_layout()

    plt.savefig(
        RESULTS_DIR / "scenario_comparison.png",
        dpi=300,
        bbox_inches="tight",
    )

    plt.close()


def plot_scenario_utilities(df):

    ax = df.set_index("Scenario")[
        [
            "Intensive Study EU",
            "Light Review EU",
            "Rest Day EU",
        ]
    ].plot(
        kind="bar",
        figsize=(11, 6),
        color=[
            "#2563EB",
            "#10B981",
            "#F59E0B",
        ],
    )

    ax.set_title(
        "BayesStudy - Expected Utility by Scenario"
    )

    ax.set_ylabel("Expected Utility")
    ax.set_xlabel("")
    ax.axhline(0, color="black", linewidth=0.8)

    for container in ax.containers:
        ax.bar_label(
            container,
            fmt="%.1f",
            padding=3,
            fontsize=9,
        )

    plt.xticks(rotation=0)
    plt.legend()
    plt.tight_layout()

    plt.savefig(
        RESULTS_DIR / "scenario_utilities.png",
        dpi=300,
        bbox_inches="tight",
    )

    plt.close()


def main():

    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    df = run_scenario_evaluation()

    print("BayesStudy - Scenario Evaluation")
    print("--------------------------------")

    print(df.round(4).to_string(index=False))

    df.to_csv(
        RESULTS_DIR / "scenario_evaluation.csv",
        index=False,
    )

    plot_scenario_comparison(df)
    plot_scenario_utilities(df)

    print("\nResults saved successfully!")


if __name__ == "__main__":
    main()