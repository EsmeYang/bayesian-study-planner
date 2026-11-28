from itertools import product
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

from src.decision import ACTIONS, clamp
from src.evaluation import run_exhaustive_evaluation


RESULTS_DIR = Path("results")

WEIGHT_CONFIGURATIONS = {
    "Baseline": (100, 30, 2),
    "Higher Stress Penalty": (100, 40, 2),
    "Higher Time Cost": (100, 30, 3),
    "Balanced": (100, 40, 3),
    "Wellbeing Focused": (100, 50, 3),
}


def calculate_weighted_utility(
    readiness,
    stress,
    action,
    readiness_weight,
    stress_weight,
    time_weight,
):
    settings = ACTIONS[action]

    adjusted_readiness = clamp(
        readiness + settings["readiness_gain"]
    )

    adjusted_stress = clamp(
        stress + settings["stress_change"]
    )

    utility = (
        readiness_weight * adjusted_readiness
        - stress_weight * adjusted_stress
        - time_weight * settings["hours"]
    )

    return round(utility, 2)


def run_utility_experiment():
    profiles = run_exhaustive_evaluation()

    rows = []

    for name, weights in WEIGHT_CONFIGURATIONS.items():

        counts = {
            action: 0
            for action in ACTIONS
        }

        for _, profile in profiles.iterrows():

            utilities = {
                action: calculate_weighted_utility(
                    profile["Exam Readiness"],
                    profile["Stress Risk"],
                    action,
                    *weights,
                )
                for action in ACTIONS
            }

            best_action = max(
                utilities,
                key=utilities.get,
            )

            counts[best_action] += 1

        rows.append({
            "Configuration": name,
            "Readiness Weight": weights[0],
            "Stress Weight": weights[1],
            "Time Weight": weights[2],
            **counts,
        })

    return pd.DataFrame(rows)


def plot_utility_experiment(df):

    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    ax = df.set_index("Configuration")[
        list(ACTIONS.keys())
    ].plot(
        kind="bar",
        stacked=True,
        figsize=(11, 6),
        color=[
            "#2563EB",
            "#10B981",
            "#F59E0B",
        ],
    )

    ax.set_title(
        "BayesStudy - Utility Weight Sensitivity Analysis"
    )

    ax.set_ylabel("Number of Student Profiles")
    ax.set_xlabel("Utility Configuration")
    ax.set_ylim(0, 64)

    plt.xticks(rotation=20, ha="right")
    plt.legend(title="Recommended Action")
    plt.tight_layout()

    plt.savefig(
        RESULTS_DIR / "utility_weight_comparison.png",
        dpi=300,
        bbox_inches="tight",
    )

    plt.close()


def main():

    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    df = run_utility_experiment()

    print("BayesStudy - Utility Weight Experiment")
    print("--------------------------------------")

    print(df.to_string(index=False))

    df.to_csv(
        RESULTS_DIR / "utility_weight_comparison.csv",
        index=False,
    )

    plot_utility_experiment(df)

    print("\nResults saved successfully!")


if __name__ == "__main__":
    main()