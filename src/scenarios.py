"""Complete evidence fixtures used in the UI, tests, and evaluation."""
CUSTOM = "Custom student"
SCENARIOS = {
    "Struggling student": ("Hard/Low", "Hard/Low", "Hard/Low", "High", 3),
    "Intermediate student": ("Hard/High", "Easy/High", "Easy/High", "Low", 14),
    "Advanced student": ("Easy/High", "Easy/High", "Easy/High", "Low", 14),
    "Difficulty-only: all hard": ("Hard/High", "Hard/High", "Hard/High", "Low", 14),
}


def evidence_for(concepts, stress, days):
    return dict(zip(
        ("Concept1", "Concept2", "Concept3", "Stress", "DaysUntilExam"),
        (*concepts, stress, days), strict=True,
    ))
