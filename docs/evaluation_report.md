# BayesStudy — Evaluation Report

**Course:** COSC 329 — Individual Project  
**Project:** Personalized Bayesian Study Planner  
**Author:** Esme Yang  
**Institution:** University of British Columbia Okanagan  
**Date:** November 28, 2026

---

## 1. Evaluation Overview

BayesStudy is a personalized study planning prototype that combines Bayesian probabilistic inference, utility-based decision-making, and Google Calendar integration.

The purpose of this evaluation is to examine the correctness, consistency, sensitivity, and practical functionality of the system.

The evaluation consists of five components:

- Bayesian network sensitivity analysis
- Exhaustive evaluation of all possible student input combinations
- Utility weight sensitivity analysis
- Representative student scenario evaluation
- Automated software testing and manual system verification

The evaluation uses synthetic student profiles and manually defined model parameters rather than real student records. Therefore, the results demonstrate internal model behavior and software correctness, not empirical predictive accuracy.

## 2. Model Overview

The Bayesian network contains eight variables, eight directed edges, and eight conditional probability distributions.

The six input variables are:

- Concept1Difficulty
- Concept2Difficulty
- Concept3Difficulty
- Mastery
- Stress
- DaysUntilExam

The two predicted variables are ExamReadiness and StressRisk.

Variable Elimination is used to calculate posterior probabilities given student evidence. These probabilities are then passed to a decision module that compares three possible study actions.

| Action | Duration | Readiness Adjustment | Stress Adjustment |
|---|---:|---:|---:|
| Intensive Study | 5 hours | +0.25 | +0.15 |
| Light Review | 1 hour | +0.10 | +0.02 |
| Rest Day | 0 hours | 0.00 | −0.20 |

The projected probabilities are constrained to the interval [0, 1].

The baseline utility function is:

**EU(a) = 100R(a) − 30S(a) − 2H(a)**

where:

- R(a) represents projected exam readiness after action a.
- S(a) represents projected stress risk after action a.
- H(a) represents the duration of action a in hours.

The system recommends the action with the highest calculated utility.

## 3. Bayesian Network Sensitivity Analysis

### 3.1 Methodology

A one-variable-at-a-time sensitivity analysis was conducted to examine how each input variable affects the predicted exam readiness and stress risk.

The baseline student profile consisted of three easy concepts, low mastery, low stress, and an exam that was not imminent.

Each input variable was changed independently while all other variables remained constant.

The baseline predicted exam readiness was 65%, and the baseline stress risk was 10%.

### 3.2 Results

| Variable | State Change | Readiness Change | Stress Risk Change |
|---|---|---:|---:|
| Concept1Difficulty | Easy → Hard | −10 pp | 0 pp |
| Concept2Difficulty | Easy → Hard | −10 pp | 0 pp |
| Concept3Difficulty | Easy → Hard | −10 pp | 0 pp |
| Mastery | Low → High | +25 pp | 0 pp |
| Stress | Low → High | −15 pp | +45 pp |
| DaysUntilExam | Far → Near | −15 pp | +25 pp |

*pp = percentage points.*

![Bayesian Network Sensitivity Analysis](../results/sensitivity_analysis.png)

### 3.3 Interpretation

Mastery produced the largest positive change in predicted exam readiness. Increasing concept difficulty reduced predicted readiness, while higher stress and greater exam proximity reduced readiness and increased stress risk.

These results are consistent with the assumptions encoded in the conditional probability distributions.

The analysis also reveals a structural limitation: concept difficulty and mastery do not directly influence StressRisk in the current network.

The results demonstrate that the network responds consistently to its specified relationships. However, they do not establish that these relationships accurately represent real student behavior.

## 4. Exhaustive Evaluation

### 4.1 Methodology

Each of the six input variables has two possible states. Consequently, the complete input space contains:

**2⁶ = 64 possible student profiles**

All 64 profiles were evaluated using Bayesian inference.

For each profile, the expected utilities of Intensive Study, Light Review, and Rest Day were calculated.

This resulted in:

**64 × 3 = 192 action utility evaluations**

### 4.2 Results

| Recommended Action | Number of Profiles | Percentage |
|---|---:|---:|
| Intensive Study | 60 | 93.75% |
| Light Review | 4 | 6.25% |
| Rest Day | 0 | 0.00% |
| **Total** | **64** | **100%** |

The predicted probability ranges were:

| Prediction | Minimum | Maximum |
|---|---:|---:|
| Exam Readiness | 5% | 90% |
| Stress Risk | 10% | 90% |

![Recommendation Distribution](../results/recommendation_distribution.png)

### 4.3 Interpretation

The exhaustive evaluation confirmed that the model generates valid probabilities and action utilities for every supported complete input combination.

However, the recommendation distribution reveals a strong preference for Intensive Study under the baseline utility function.

The readiness benefit assigned to Intensive Study generally outweighs its additional stress and time costs. Consequently, Rest Day is never selected as the highest-utility action under the baseline configuration.

This does not indicate a software implementation failure. Instead, it identifies a limitation of the current utility assumptions.

The distribution represents equally enumerated input combinations rather than the observed distribution of a real student population.

## 5. Utility Weight Sensitivity Analysis

### 5.1 Methodology

To investigate the strong preference for Intensive Study, five alternative utility configurations were evaluated.

The readiness weight was held constant at 100, while the stress penalty and hourly time cost were varied.

Each configuration was evaluated across all 64 student profiles and all three study actions, resulting in 960 action utility evaluations.

### 5.2 Results

| Configuration | Readiness Weight | Stress Weight | Time Weight | Intensive Study | Light Review | Rest Day |
|---|---:|---:|---:|---:|---:|---:|
| Baseline | 100 | 30 | 2 | 60 | 4 | 0 |
| Higher Stress Penalty | 100 | 40 | 2 | 60 | 4 | 0 |
| Higher Time Cost | 100 | 30 | 3 | 16 | 48 | 0 |
| Balanced | 100 | 40 | 3 | 0 | 16 | 48 |
| Wellbeing Focused | 100 | 50 | 3 | 0 | 16 | 48 |

![Utility Weight Sensitivity Analysis](../results/utility_weight_comparison.png)

### 5.3 Interpretation

Increasing the stress penalty from 30 to 40 while maintaining the hourly time cost at 2 did not change the aggregate recommendation distribution.

Increasing the hourly time cost from 2 to 3 substantially reduced the number of Intensive Study recommendations from 60 to 16.

When both the stress penalty and hourly time cost were increased, Rest Day became the dominant recommendation, accounting for 75% of the evaluated profiles.

These findings demonstrate that the decision model is sensitive to the relative importance assigned to readiness, stress, and study time.

None of the five tested configurations recommended all three actions across the evaluated input space.

### 5.4 Final Model Selection

The original utility configuration was retained in the implemented application.

Although alternative configurations produced different recommendation distributions, there is insufficient empirical evidence to establish that any alternative is more appropriate for real students.

A more evenly distributed set of recommendations would not necessarily indicate a more effective decision model.

Future versions could calibrate the utility parameters using student feedback, observed learning outcomes, and individual preferences.

## 6. Representative Student Scenario Evaluation

### 6.1 Methodology

Three predefined student scenarios were evaluated to illustrate how the system responds to different levels of mastery, concept difficulty, stress, and exam proximity.

Unlike the utility weight experiment, this evaluation directly invokes the application's recommendation function.

### 6.2 Prediction Results

| Scenario | Exam Readiness | Stress Risk |
|---|---:|---:|
| Struggling Student | 15% | 90% |
| Average Student | 55% | 10% |
| Well-Prepared Student | 90% | 10% |

![Student Scenario Comparison](../results/scenario_comparison.png)

### 6.3 Decision Results

| Scenario | Intensive Study EU | Light Review EU | Rest Day EU | Recommended Action |
|---|---:|---:|---:|---|
| Struggling Student | 0.00 | −4.60 | −6.00 | Intensive Study |
| Average Student | 62.50 | 59.40 | 55.00 | Intensive Study |
| Well-Prepared Student | 82.50 | 94.40 | 90.00 | Light Review |

![Expected Utility by Scenario](../results/scenario_utilities.png)

### 6.4 Scenario Interpretation

**Struggling Student**

The student has low mastery, high stress, two difficult concepts, and an approaching exam.

The model predicts low exam readiness and high stress risk. Intensive Study achieves the highest utility under the baseline assumptions.

However, the recommendation of a five-hour study session for a highly stressed student highlights an important limitation. A real-world system should incorporate stronger wellbeing considerations and potentially impose limits on intensive study recommendations.

![Struggling Student Interface](screenshots/struggling_student.png)

**Average Student**

The student has low mastery, low stress, one difficult concept, and an exam that is not imminent.

Intensive Study achieves an expected utility of 62.50, compared with 59.40 for Light Review and 55.00 for Rest Day.

The model therefore recommends a five-hour study session.

![Average Student Interface](screenshots/average_student.png)

**Well-Prepared Student**

The student has high mastery, low stress, three easy concepts, and sufficient time before the exam.

Light Review achieves the highest expected utility of 94.40.

Because the student's initial readiness is already high, additional intensive study provides limited modeled benefit while introducing greater stress and time costs.

The recommended action is a one-hour review session.

![Well-Prepared Student Interface](screenshots/well_prepared_student.png)

## 7. System Integration Evaluation

### 7.1 Streamlit Interface

The Streamlit application integrates student profile selection, Bayesian inference, utility comparison, personalized recommendations, and study session scheduling.

The interface supports predefined student scenarios and manually configured student profiles.

Users can inspect the predicted probabilities and compare the expected utilities of all three actions before scheduling a study session.

![Custom Student Interface](screenshots/custom_student.png)

### 7.2 Google Calendar Integration

The Google Calendar integration was verified through actual event creation.

The application generates a calendar event preview based on the recommended action and selected study time. Users are required to confirm the event before submitting it to Google Calendar.

The event preview was verified using a one-hour Light Review session.

![Calendar Event Preview](screenshots/calendar_preview.png)

A separate live integration test successfully created a BayesStudy Light Review event in Google Calendar on November 29, 2026, from 1:24 PM to 2:24 PM.

![Successful Google Calendar Integration](screenshots/calendar_success.png)

This demonstrates that the application can translate a study recommendation into an actual calendar event.

The integration uses OAuth authentication. Credentials and authentication tokens must remain private and must not be committed to the public repository.

## 8. Automated Software Testing

The project uses pytest to verify the correctness of individual modules and evaluation procedures.

| Test Category | Tests Passed |
|---|---:|
| Bayesian Network | 7 |
| Bayesian Inference | 5 |
| Decision Module | 7 |
| Google Calendar Integration | 6 |
| Student Scenarios | 8 |
| Sensitivity Analysis | 7 |
| Exhaustive Evaluation | 8 |
| Scenario Evaluation | 6 |
| **Total** | **54** |

The final test execution produced:

**54 passed, 1 warning in 2.26s**

![Automated Test Results](screenshots/pytest_results.png)

The warning concerns a deprecated component in the pgmpy dependency. It did not cause any test failures.

The automated tests verify:

- Bayesian network structure and validity
- Conditional probability normalization
- Inference probability bounds
- Support for partial evidence
- Expected utility calculations
- Recommendation selection
- Calendar event construction
- Scenario configuration
- Exhaustive input coverage
- Evaluation result consistency

The successful execution of all 54 tests demonstrates that the implemented system satisfies the tested software requirements.

However, passing these tests does not establish the empirical accuracy or educational effectiveness of the model.

## 9. Limitations

### 9.1 Lack of Real Student Data

The Bayesian network parameters and action effects were manually specified rather than estimated from real student records.

Therefore, the predicted probabilities should be interpreted as prototype model estimates rather than calibrated predictions.

### 9.2 Simplified Student Representation

The model uses binary states for concept difficulty, mastery, stress, and exam proximity.

Real student learning behavior is more complex and may require additional variables and more detailed state representations.

### 9.3 Utility Function Sensitivity

The recommendation distribution changes substantially when the stress and time weights are modified.

The baseline utility function strongly favors Intensive Study, while several alternative configurations strongly favor Rest Day.

This highlights the need for empirical calibration and individualized utility preferences.

### 9.4 Simplified Action Effects

The model assumes fixed readiness and stress adjustments for each study action.

In practice, the effects of studying or resting depend on factors such as learning strategies, fatigue, individual ability, and previous study sessions.

### 9.5 Static Model

The current Bayesian network represents a student's state at a particular point in time.

It does not automatically update its parameters based on historical study sessions or observed learning outcomes.

### 9.6 Scheduling Limitations

The current calendar integration allows users to schedule recommended study sessions.

The observed creation of overlapping test events indicates that successful event creation does not necessarily guarantee conflict-free scheduling.

Future versions could incorporate calendar availability checks and more comprehensive duplicate-event prevention.

## 10. Future Improvements

Potential extensions include:

- Learning conditional probability distributions from anonymized student data.
- Calibrating utility weights using student preferences and observed outcomes.
- Incorporating additional wellbeing and fatigue considerations.
- Introducing flexible study durations rather than fixed one-hour and five-hour sessions.
- Extending the Bayesian network into a Dynamic Bayesian Network to represent changes in student knowledge over time.
- Incorporating calendar availability and scheduling conflict detection.
- Conducting user studies to evaluate usability and educational effectiveness.

## 11. Conclusion

BayesStudy successfully integrates Bayesian probabilistic inference, utility-based decision-making, an interactive Streamlit interface, and Google Calendar scheduling.

The evaluation covered all 64 possible complete student input combinations, 192 baseline action utility evaluations, five utility configurations, and three representative student scenarios.

All 54 automated software tests passed, and live Google Calendar event creation was successfully demonstrated.

The results confirm that the prototype operates consistently with its specified model assumptions and tested software requirements.

The evaluation also identified meaningful limitations, particularly the sensitivity of recommendations to utility weights and the lack of empirical calibration.

Overall, BayesStudy demonstrates how Bayesian modeling and decision-theoretic approaches can be integrated into a practical personalized learning support application, while providing a foundation for future data-driven improvements.

## Appendix A — Reproducing the Evaluation

Run the following commands from the project root with the Python virtual environment activated:

```bash
python -m src.evaluation
python -m src.utility_experiment
python -m src.scenario_evaluation
python -m pytest -v
```

To launch the application:

```bash
python -m streamlit run app.py
```

## Appendix B — Generated Evaluation Artifacts

| File | Description |
|---|---|
| sensitivity_analysis.csv | Input variable sensitivity results |
| sensitivity_analysis.png | Sensitivity analysis visualization |
| exhaustive_evaluation.csv | Results for all 64 student profiles |
| recommendation_distribution.png | Baseline recommendation distribution |
| utility_weight_comparison.csv | Results for five utility configurations |
| utility_weight_comparison.png | Utility weight comparison visualization |
| scenario_evaluation.csv | Representative student scenario results |
| scenario_comparison.png | Predicted probability comparison |
| scenario_utilities.png | Expected utility comparison |

The evaluation artifacts are stored in the `results/` directory. Application and testing screenshots are stored in `docs/screenshots/`.