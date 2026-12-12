"""Handcrafted Bayesian network. Each CPT column is generated from its parents."""
from itertools import product

from pgmpy.factors.discrete import TabularCPD
from pgmpy.models import DiscreteBayesianNetwork

CONCEPTS = ("Concept1", "Concept2", "Concept3")
ACTIONS = {"Rest Day": 0, "Light Review": 1, "Intensive Study": 5}
STATES = {
    **{concept: ("Easy/High", "Easy/Low", "Hard/High", "Hard/Low")
       for concept in CONCEPTS},
    "Stress": ("Low", "High"),
    "DaysUntilExam": ("Near", "Far"),
    "Action": tuple(ACTIONS),
    "ExamSuccess": ("Low", "High"),
    "StressRisk": ("Low", "High"),
}
PRIORS = {
    "Concept1": (.30, .30, .20, .20),
    "Concept2": (.25, .25, .25, .25),
    "Concept3": (.20, .20, .30, .30),
    "Stress": (.60, .40),
    "DaysUntilExam": (.40, .60),
    "Action": (1 / 3, 1 / 3, 1 / 3),
}


def clamp(probability):
    return round(min(.98, max(.02, probability)), 10)


def exam_success(concept1, concept2, concept3, stress, days, action):
    concepts = (concept1, concept2, concept3)
    hard = sum(state.startswith("Hard/") for state in concepts)
    low = sum(state.endswith("/Low") for state in concepts)
    baseline = .87 - .12 * hard - .09 * low - .08 * (stress == "High") - .04 * (days == "Near")
    gain = {
        "Rest Day": .045,
        "Light Review": .10 + .012 * hard + .01 * low,
        "Intensive Study": .21 + .035 * hard + .02 * low,
    }
    return clamp(baseline + gain[action])


def stress_risk(stress, days, action):
    near = days == "Near"
    high = stress == "High"
    baseline = .10 + .16 * near + .38 * high + .04 * (near and high)
    change = {
        "Rest Day": -.18,
        "Light Review": .025,
        "Intensive Study": .17 + .10 * near + .06 * high,
    }
    return clamp(baseline + change[action])


def conditional_cpd(variable, parents, probability):
    high = [probability(*states) for states in product(*(STATES[p] for p in parents))]
    return TabularCPD(
        variable, 2, [[1 - value for value in high], high],
        evidence=list(parents), evidence_card=[len(STATES[p]) for p in parents],
        state_names={name: list(STATES[name]) for name in (variable, *parents)},
    )


def create_bayesian_network():
    stress_parents = ("Stress", "DaysUntilExam", "Action")
    outcomes = {
        "ExamSuccess": (CONCEPTS + stress_parents, exam_success),
        "StressRisk": (stress_parents, stress_risk),
    }
    model = DiscreteBayesianNetwork(
        (parent, outcome)
        for outcome, (parents, _) in outcomes.items()
        for parent in parents
    )
    model.add_cpds(*(
        TabularCPD(name, len(prior), [[p] for p in prior],
                   state_names={name: list(STATES[name])})
        for name, prior in PRIORS.items()
    ))
    model.add_cpds(*(conditional_cpd(name, *arguments) for name, arguments in outcomes.items()))
    model.check_model()
    return model
