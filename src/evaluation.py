from pathlib import Path

from itertools import product

from src.decision import calculate_expected_utility

import matplotlib.pyplot as plt
import pandas as pd

from src.inference import predict_student


RESULTS_DIR = Path("results")


BASELINE = {
    "Concept1Difficulty": "Easy",
    "Concept2Difficulty": "Easy",
    "Concept3Difficulty": "Easy",
    "Mastery": "Low",
    "Stress": "Low",
    "DaysUntilExam": "Far",
}


VARIABLE_STATES = {
    "Concept1Difficulty": ["Easy", "Hard"],
    "Concept2Difficulty": ["Easy", "Hard"],
    "Concept3Difficulty": ["Easy", "Hard"],
    "Mastery": ["Low", "High"],
    "Stress": ["Low", "High"],
    "DaysUntilExam": ["Far", "Near"],
}


def run_sensitivity_analysis():
    rows = []

    for variable, states in VARIABLE_STATES.items():

        evidence_a = BASELINE.copy()
        evidence_b = BASELINE.copy()

        evidence_a[variable] = states[0]
        evidence_b[variable] = states[1]

        result_a = predict_student(evidence_a)
        result_b = predict_student(evidence_b)

        readiness_change = (
            result_b["exam_readiness_high"]
            - result_a["exam_readiness_high"]
        )

        stress_change = (
            result_b["stress_risk_high"]
            - result_a["stress_risk_high"]
        )

        rows.append({
            "Variable": variable,
            "From": states[0],
            "To": states[1],
            "Readiness Before": result_a[
                "exam_readiness_high"
            ],
            "Readiness After": result_b[
                "exam_readiness_high"
            ],
            "Readiness Change": readiness_change,
            "Stress Before": result_a[
                "stress_risk_high"
            ],
            "Stress After": result_b[
                "stress_risk_high"
            ],
            "Stress Change": stress_change,
        })

    return pd.DataFrame(rows)


def plot_sensitivity_analysis(df):

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(11, 6))

    positions = range(len(df))
    width = 0.35

    ax.bar(
        [x - width / 2 for x in positions],
        df["Readiness Change"] * 100,
        width,
        label="Exam Readiness",
        color="#2563EB",
    )

    ax.bar(
        [x + width / 2 for x in positions],
        df["Stress Change"] * 100,
        width,
        label="Stress Risk",
        color="#F97316",
    )

    ax.set_xticks(list(positions))
    ax.set_xticklabels(
        df["Variable"],
        rotation=25,
        ha="right",
    )

    ax.axhline(0, color="black", linewidth=0.8)

    ax.set_ylabel("Change in Probability (pp)")
    ax.set_title("BayesStudy - Sensitivity Analysis")
    ax.legend()
    ax.grid(axis="y", alpha=0.2)

    fig.tight_layout()

    fig.savefig(
        RESULTS_DIR / "sensitivity_analysis.png",
        dpi=300,
        bbox_inches="tight",
    )

    plt.close(fig)

def run_exhaustive_evaluation():

    variables = list(VARIABLE_STATES.keys())

    combinations = product(
        *[VARIABLE_STATES[v] for v in variables]
    )

    actions = [
        "Intensive Study",
        "Light Review",
        "Rest Day",
    ]

    rows = []

    for profile_id, combination in enumerate(
        combinations, start=1
    ):

        evidence = dict(zip(variables, combination))

        prediction = predict_student(evidence)

        readiness = prediction["exam_readiness_high"]
        stress_risk = prediction["stress_risk_high"]

        utilities = {}

        for action in actions:

            result = calculate_expected_utility(
                readiness,
                stress_risk,
                action,
            )

            utilities[action] = result[
                "expected_utility"
            ]

        recommended_action = max(
            utilities,
            key=utilities.get,
        )

        rows.append({
            "Profile ID": profile_id,
            **evidence,
            "Exam Readiness": readiness,
            "Stress Risk": stress_risk,
            "Intensive Study EU": utilities[
                "Intensive Study"
            ],
            "Light Review EU": utilities[
                "Light Review"
            ],
            "Rest Day EU": utilities[
                "Rest Day"
            ],
            "Recommended Action": recommended_action,
            "Best Expected Utility": utilities[
                recommended_action
            ],
        })

    return pd.DataFrame(rows)

def plot_recommendation_distribution(df):

    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    actions = [
        "Intensive Study",
        "Light Review",
        "Rest Day",
    ]

    counts = (
        df["Recommended Action"]
        .value_counts()
        .reindex(actions, fill_value=0)
    )

    fig, ax = plt.subplots(figsize=(9, 6))

    bars = ax.bar(
        counts.index,
        counts.values,
        color=[
            "#2563EB",
            "#10B981",
            "#F59E0B",
        ],
        width=0.55,
    )

    for bar, count in zip(bars, counts.values):

        percentage = count / len(df) * 100

        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.5,
            f"{count} ({percentage:.1f}%)",
            ha="center",
            fontsize=11,
        )

    ax.set_title(
        "BayesStudy - Recommendation Distribution"
    )

    ax.set_ylabel("Number of Student Profiles")

    ax.set_ylim(
        0,
        max(counts.values) + 8,
    )

    ax.grid(axis="y", alpha=0.2)

    fig.tight_layout()

    fig.savefig(
        RESULTS_DIR /
        "recommendation_distribution.png",
        dpi=300,
        bbox_inches="tight",
    )

    plt.close(fig)

def main():

    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    print("BayesStudy - Sensitivity Analysis")
    print("---------------------------------")

    sensitivity_df = run_sensitivity_analysis()

    print(
        sensitivity_df.round(4).to_string(
            index=False
        )
    )

    sensitivity_df.to_csv(
        RESULTS_DIR / "sensitivity_analysis.csv",
        index=False,
    )

    plot_sensitivity_analysis(sensitivity_df)

    print("\nBayesStudy - Exhaustive Evaluation")
    print("----------------------------------")

    exhaustive_df = run_exhaustive_evaluation()

    exhaustive_df.to_csv(
        RESULTS_DIR / "exhaustive_evaluation.csv",
        index=False,
    )

    plot_recommendation_distribution(
        exhaustive_df
    )

    print(
        f"Total student profiles: "
        f"{len(exhaustive_df)}"
    )

    print(
        f"Total action evaluations: "
        f"{len(exhaustive_df) * 3}"
    )

    print("\nRecommendation Distribution:")

    counts = exhaustive_df[
        "Recommended Action"
    ].value_counts()

    for action in [
        "Intensive Study",
        "Light Review",
        "Rest Day",
    ]:

        count = counts.get(action, 0)

        percentage = (
            count / len(exhaustive_df) * 100
        )

        print(
            f"{action}: "
            f"{count} ({percentage:.2f}%)"
        )

    print("\nProbability Ranges:")

    print(
        "Exam Readiness:",
        exhaustive_df["Exam Readiness"].min(),
        "to",
        exhaustive_df["Exam Readiness"].max(),
    )

    print(
        "Stress Risk:",
        exhaustive_df["Stress Risk"].min(),
        "to",
        exhaustive_df["Stress Risk"].max(),
    )

    print("\nResults saved successfully!")


if __name__ == "__main__":
    main()