# Final release verification notice

**[Read the Final Project Report](docs/report.md)** · [Final test evidence](results/final_test_results.txt)

The original model and experiment data are unchanged. The following release changes supersede older screenshots and baseline descriptions below.

- Actual exam date input, with Near = 0–7 calendar days (a new explicit design assumption); scenario defaults are 3 or 14 days away.
- Study sessions must start in the future and finish before the exam date, because the exam time is unknown. Same-day exams cannot be scheduled through this conservative rule.
- Rest creates no event and never deletes existing calendar commitments. Duplicate prevention is limited to the current Streamlit session. Calendar conflicts are not checked.
- `src/scheduling.py` contains date rules; `tests/test_scheduling.py` tests boundaries; `tests/test_calendar_mock.py` checks the API request and no-event behavior without OAuth.
- Final local verification: **66 passed, 1 warning in 2.02s** (see [test log](results/final_test_results.txt)). The earlier packaging environment could not independently run the full suite; the local result supersedes that limitation as release evidence.
- Screenshots in `docs/screenshots/` are historical; review and sanitize them before public sharing. No real student data or model training was used.
- Credentials and tokens must be supplied locally, never committed. Revoke exposed tokens and rotate exposed OAuth credentials before use.

# 🧠 BayesStudy — Personalized Bayesian Study Planner

![Python](https://img.shields.io/badge/Python-3.12-blue)
![pgmpy](https://img.shields.io/badge/pgmpy-Bayesian%20Network-orange)
![Streamlit](https://img.shields.io/badge/Streamlit-Web%20App-red)
![Google Calendar](https://img.shields.io/badge/Google%20Calendar-API-4285F4)
**Verification:** 66 tests passed locally; see [final test log](results/final_test_results.txt).
![Status](https://img.shields.io/badge/Status-Evaluated-brightgreen)

A personalized study planning and decision-support system that combines Bayesian inference, expected utility theory, and Google Calendar integration to help students make informed study decisions.

Developed as an individual project for **COSC 329 — Learning Analytics at the University of British Columbia Okanagan (UBCO).**

---

## 1. Project Overview

Students often face difficulties deciding how much time to spend studying, especially when dealing with challenging course material, limited preparation time, and academic stress.

BayesStudy addresses this problem by using a probabilistic model to estimate a student's exam readiness and stress risk. It then applies expected utility theory to compare alternative study actions and recommend the most suitable option under the model's assumptions.

The system provides an interactive Streamlit interface where students can enter their current academic situation, explore personalized recommendations, and schedule study sessions through Google Calendar.

### Project Objectives

- Model uncertainty in student learning and academic preparation.
- Apply Bayesian Networks to represent relationships between student characteristics and learning outcomes.
- Perform probabilistic inference using Variable Elimination.
- Apply expected utility theory to support personalized study decisions.
- Balance academic preparation, stress risk, and study time.
- Provide an interactive and accessible user interface.
- Integrate study recommendations with Google Calendar.
- Evaluate model behavior through systematic experiments and automated testing.
- Identify model limitations and opportunities for future improvement.

### Project Highlights

| Metric | Result |
|---|---:|
| Bayesian Network Variables | 8 |
| Directed Edges | 8 |
| Conditional Probability Distributions | 8 |
| Student Input Variables | 6 |
| Available Study Actions | 3 |
| Exhaustively Evaluated Student Profiles | 64 |
| Baseline Action Utility Evaluations | 192 |
| Utility Weight Configurations | 5 |
| Utility Weight Experiment Evaluations | 960 |
| Representative Student Scenarios | 3 |
| Automated Tests Passed | 66 |
| Automated Test Failures | 0 |
| Live Google Calendar Integration | Verified |

---

## 2. Key Features

| Feature | Description |
|---|---|
| Bayesian Network | Represents relationships between concept difficulty, mastery, stress, exam proximity, and learning outcomes. |
| Bayesian Inference | Estimates exam readiness and stress risk using Variable Elimination. |
| Expected Utility | Evaluates alternative study actions based on projected benefits and costs. |
| Personalized Recommendations | Selects the study action with the highest expected utility. |
| Scenario Simulation | Provides three predefined student profiles for comparison and demonstration. |
| Custom Student Profiles | Allows users to manually configure all six input variables. |
| Interactive Web Application | Allows users to visualize predictions and recommendations using Streamlit. |
| Google Calendar Integration | Creates study sessions through Google Calendar API and OAuth 2.0. |
| User Confirmation | Requires explicit confirmation before creating calendar events. |
| Sensitivity Analysis | Examines the effects of individual input variables on predicted outcomes. |
| Exhaustive Evaluation | Evaluates all 64 possible complete student profiles. |
| Utility Weight Analysis | Compares recommendation distributions across five utility configurations. |
| Experimental Visualization | Generates reproducible charts and CSV results. |
| Automated Testing | Includes 66 passing tests covering modeling, inference, decision logic, calendar event generation, mocked API calls, scheduling validation, scenarios, and evaluation procedures. |

---

## 3. System Architecture

The system follows a modular architecture that separates probabilistic modeling, inference, decision-making, user interaction, evaluation, and external service integration.

```mermaid
flowchart TD
    A[Student Profile / Scenario Selection]
    B[Streamlit User Interface]
    C[Bayesian Network]
    D[Variable Elimination]
    E[Exam Readiness and Stress Risk]
    F[Expected Utility Model]
    G[Personalized Study Recommendation]
    H[Calendar Event Preview]
    I[User Confirmation]
    J[Google Calendar API]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
```

### Architecture Components

| Component | Responsibility |
|---|---|
| `cpt.py` | Defines prior probabilities and conditional probability tables. |
| `bayesian_model.py` | Constructs and validates the Bayesian Network. |
| `inference.py` | Performs probabilistic inference using Variable Elimination. |
| `decision.py` | Calculates expected utility and recommends study actions. |
| `calendar_integration.py` | Handles event generation, OAuth authentication, and Google Calendar API requests. |
| `scenarios.py` | Defines reusable student profiles for scenario simulation. |
| `evaluation.py` | Performs sensitivity analysis and exhaustive evaluation of all 64 student profiles. |
| `utility_experiment.py` | Evaluates the sensitivity of recommendations to different utility weights. |
| `scenario_evaluation.py` | Compares predictions and recommendations across representative student scenarios. |
| `app.py` | Provides the interactive Streamlit interface and integrates the system components. |

This separation improves maintainability, testability, reproducibility, and extensibility.

---

## 4. Bayesian Network

BayesStudy uses a discrete Bayesian Network implemented with the Python `pgmpy` library.

The network contains:

- 8 random variables
- 8 directed edges
- 8 conditional probability distributions
- 6 input variables
- 2 predicted outcome variables

### 4.1 Random Variables

| Variable | Possible States | Description |
|---|---|---|
| Concept1Difficulty | Easy, Hard | Difficulty of the first learning concept. |
| Concept2Difficulty | Easy, Hard | Difficulty of the second learning concept. |
| Concept3Difficulty | Easy, Hard | Difficulty of the third learning concept. |
| Mastery | Low, High | Student's current understanding of the learning material. |
| Stress | Low, High | Student's current perceived academic stress. |
| DaysUntilExam | Near, Far | Relative proximity of the upcoming examination. |
| ExamReadiness | Low, High | Estimated level of examination preparation. |
| StressRisk | Low, High | Estimated risk of elevated academic stress. |

### 4.2 Network Structure

```mermaid
flowchart TD
    C1[Concept 1 Difficulty]
    C2[Concept 2 Difficulty]
    C3[Concept 3 Difficulty]
    M[Mastery]
    S[Stress]
    D[Days Until Exam]

    R[Exam Readiness]
    SR[Stress Risk]

    C1 --> R
    C2 --> R
    C3 --> R
    M --> R
    S --> R
    D --> R

    S --> SR
    D --> SR
```

Exam Readiness depends on all six input variables.

Stress Risk depends on the student's current stress level and exam proximity.

The network is validated using `model.check_model()` to ensure that the graph structure and probability distributions are consistent.

### 4.3 Prior Probability Distributions

The root variables use manually defined prior probabilities.

| Variable | State 1 | Probability | State 2 | Probability |
|---|---|---:|---|---:|
| Concept1Difficulty | Easy | 0.60 | Hard | 0.40 |
| Concept2Difficulty | Easy | 0.50 | Hard | 0.50 |
| Concept3Difficulty | Easy | 0.40 | Hard | 0.60 |
| Mastery | Low | 0.50 | High | 0.50 |
| Stress | Low | 0.60 | High | 0.40 |
| DaysUntilExam | Near | 0.40 | Far | 0.60 |

These probabilities represent prototype assumptions rather than estimates learned from an empirical student dataset.

### 4.4 Conditional Probability Tables

The conditional probability distributions represent the assumed relationships between student characteristics and predicted outcomes.

Exam Readiness is influenced by:

- The number of difficult learning concepts.
- The student's current mastery.
- The student's current stress level.
- The proximity of the examination.

The model assumes that higher mastery generally improves exam readiness, while difficult concepts, elevated stress, and approaching examinations can reduce readiness.

Stress Risk is modeled using the following conditional probabilities:

| Current Stress | Days Until Exam | P(StressRisk = Low) | P(StressRisk = High) |
|---|---|---:|---:|
| Low | Near | 0.65 | 0.35 |
| Low | Far | 0.90 | 0.10 |
| High | Near | 0.10 | 0.90 |
| High | Far | 0.45 | 0.55 |

All conditional probability distributions are validated to ensure that their probabilities sum to one.

For additional information, see the [Bayesian Network Design Documentation](docs/network_design.md).

---

## 5. Bayesian Inference

BayesStudy performs exact probabilistic inference using the Variable Elimination algorithm provided by `pgmpy`.

Given student evidence, the system estimates:

- P(ExamReadiness = High | Evidence)
- P(StressRisk = High | Evidence)

The inference module supports both complete and partial evidence.

### 5.1 Example Student Evidence

```python
student = {
    "Concept1Difficulty": "Hard",
    "Concept2Difficulty": "Easy",
    "Concept3Difficulty": "Hard",
    "Mastery": "Low",
    "Stress": "High",
    "DaysUntilExam": "Near",
}
```

### 5.2 Running Bayesian Inference

```bash
python -m src.inference
```

The example student profile produces the following predictions:

```text
Exam readiness (High): 15.00%
Stress risk (High): 90.00%
```

The results indicate that this student has a relatively low estimated level of exam readiness and a high estimated stress risk under the current model.

### 5.3 Partial Evidence

The inference module can also generate predictions when only some student characteristics are known.

```python
from src.inference import predict_student

result = predict_student({
    "Mastery": "High",
    "Stress": "Low",
})

print(result)
```

Unobserved variables are handled probabilistically through the Bayesian Network rather than requiring every input variable to be specified.

---

## 6. Expected Utility and Decision Making

BayesStudy extends probabilistic inference into a decision-support system using an expected utility approach.

Instead of only predicting a student's academic condition, the system evaluates alternative study actions and selects the action with the highest estimated utility.

### 6.1 Available Study Actions

| Action | Duration | Description |
|---|---:|---|
| Intensive Study | 5 hours | Provides a larger estimated improvement in exam readiness at a higher time and stress cost. |
| Light Review | 1 hour | Provides a moderate estimated improvement with a lower time commitment. |
| Rest Day | 0 hours | Prioritizes recovery and reduced stress without additional study time. |

### 6.2 Action Effect Assumptions

The current prototype uses manually defined adjustments to estimate the potential effects of each action.

| Action | Readiness Adjustment | Stress Risk Adjustment | Study Hours |
|---|---:|---:|---:|
| Intensive Study | +0.25 | +0.15 | 5 |
| Light Review | +0.10 | +0.02 | 1 |
| Rest Day | 0.00 | −0.20 | 0 |

Adjusted probabilities are restricted to the interval [0, 1].

These adjustments are separate from the original Bayesian Network. They represent hypothetical action effects rather than empirically validated causal relationships.

### 6.3 Expected Utility Function

The decision model combines projected exam readiness, projected stress risk, and study duration.

```math
EU(a)=100R_a-30S_a-2H_a
```

Where:

- `a` represents a possible study action.
- `R_a` represents projected exam readiness after action a.
- `S_a` represents projected stress risk after action a.
- `H_a` represents the study duration in hours.

The projected probabilities are calculated as:

```math
R_a=\operatorname{clip}(R+\Delta R_a,0,1)
```

```math
S_a=\operatorname{clip}(S+\Delta S_a,0,1)
```

The utility weights are defined as follows:

| Factor | Weight | Purpose |
|---|---:|---|
| Exam Readiness | +100 | Rewards improved academic preparation. |
| Stress Risk | −30 | Penalizes elevated stress risk. |
| Study Duration | −2 per hour | Represents the time and effort required by an action. |

The action with the highest expected utility is selected.

```math
a^*=\arg\max_a EU(a)
```

Expected utility values are relative decision scores, not probabilities. Therefore, negative utility values are valid.

The utility function can be interpreted as the expected value of an additive utility model under the specified projected probabilities and fixed study duration.

### 6.4 Running the Decision Model

```bash
python -m src.decision
```

Example output:

```text
BayesStudy — Study Recommendation
--------------------------------
Intensive Study: EU = 0.00
Light Review: EU = -4.60
Rest Day: EU = -6.00

Recommended action: Intensive Study
```

In this example, Intensive Study produces the highest expected utility under the specified model assumptions.

### 6.5 Programmatic Usage

```python
from src.decision import recommend_study_action
from src.scenarios import get_scenario

student = get_scenario("Well-Prepared Student")

result = recommend_study_action(student)

print(result["prediction"])
print(result["recommendation"])
print(result["all_actions"])
```

The recommendation function returns the Bayesian predictions, the selected action, and the utility evaluations of all available actions.

---

## 7. Google Calendar Integration

BayesStudy integrates with Google Calendar to convert study recommendations into scheduled study sessions.

The integration uses:

- Google Calendar API v3
- OAuth 2.0 authentication
- Google API Python Client
- Google OAuth libraries

### 7.1 Calendar Scheduling Workflow

```mermaid
flowchart TD
    A[Recommended Study Action]
    B[Select Study Date and Time]
    C[Generate Calendar Event Preview]
    D{User Confirms?}
    E[OAuth Authentication]
    F[Google Calendar API]
    G[Calendar Event Created]
    H[Cancel Scheduling]

    A --> B
    B --> C
    C --> D
    D -->|Yes| E
    E --> F
    F --> G
    D -->|No| H
```

The system generates a preview before creating any calendar event.

Calendar event duration is determined by the recommended study action:

- Intensive Study: 5 hours.
- Light Review: 1 hour.
- Rest Day: No study event is created.

### 7.2 Google Cloud Configuration

To enable Google Calendar integration:

1. Open the [Google Cloud Console](https://console.cloud.google.com/).
2. Create a Google Cloud project.
3. Enable the Google Calendar API.
4. Configure the OAuth consent screen.
5. Add your Google account as a test user if the application is in testing mode.
6. Create an OAuth client with the application type set to Desktop app.
7. Download the OAuth credentials JSON file.
8. Rename the file to `credentials.json`.
9. Place the file in the project root directory.

### 7.3 Authentication and Security

The application uses OAuth 2.0 instead of directly collecting Google account passwords.

The requested permission scope is:

```text
https://www.googleapis.com/auth/calendar.events
```

This scope allows the application to manage calendar events.

The user must explicitly authorize access before the application can create an event.

The following files must remain private:

```text
credentials.json
token.json
client_secret*.json
```

These authentication files must be excluded from version control through `.gitignore`.

Never upload OAuth credentials, access tokens, or refresh tokens to a public repository.

### 7.4 Running Calendar Integration

```bash
python -m src.calendar_integration
```

The command-line demonstration generates an event preview using an example date and time. Update the example date and time in the module before running it if necessary.

Example output:

```text
BayesStudy - Google Calendar Integration
---------------------------------------
Calendar Event Preview
Title: BayesStudy - Light Review
Start: 2026-11-20T14:00:00-08:00
End: 2026-11-20T15:00:00-08:00

Add this event to Google Calendar? (yes/no):
```

If the user enters `no`, no calendar event is created.

If the user enters `yes`, the application authenticates with Google Calendar and attempts to create the event.

Successful API response:

```text
Google Calendar event created successfully!
```

### 7.5 Live Integration Verification

The command-line OAuth authentication and calendar event creation workflow has been successfully tested using a real Google Calendar account.

A subsequent integration test successfully created a one-hour BayesStudy Light Review event on November 29, 2026.

The event appeared in Google Calendar with the expected title, start time, end time, and description.


This demonstrates that BayesStudy can translate a model-generated study recommendation into an actual scheduled calendar event.

---

## 8. Streamlit Web Application

BayesStudy provides an interactive web interface developed using Streamlit.

The interface integrates the Bayesian Network, inference engine, expected utility model, student scenarios, and Google Calendar scheduling into a single application.

### 8.1 Student Profile Configuration

Users can configure the following input variables:

- Concept 1 Difficulty
- Concept 2 Difficulty
- Concept 3 Difficulty
- Current Mastery
- Current Stress
- Exam Date (automatically converted to Near for 0–7 days, Far for 8+ days)

Users can either configure a custom student profile or select a predefined scenario.


### 8.2 Bayesian Prediction Dashboard

The dashboard displays:

- Probability of high exam readiness.
- Probability of high stress risk.
- Visual progress indicators for both predicted outcomes.

### 8.3 Expected Utility Visualization

The application provides:

- A bar chart comparing the expected utility of all available study actions.
- Projected exam readiness.
- Projected stress risk.
- Study duration.
- Expected utility scores.

These visualizations allow users to understand why a particular study action is recommended.

### 8.4 Personalized Study Recommendation

The system displays:

- The recommended study action.
- Recommended study duration.
- Expected utility score.
- A short explanation of the recommendation.


### 8.5 Interactive Calendar Scheduling

Users can select a study date and start time directly within the application.

The application generates a calendar event preview based on the recommended study action.

The Google Calendar submission button requires explicit user confirmation.


The current prototype does not guarantee conflict-free scheduling. Users should review their existing calendar commitments before creating a study session.

### 8.6 Model Transparency

The application presents information about the Bayesian Network, expected utility function, and underlying model assumptions.

The system is intended to provide transparent decision support rather than definitive academic or mental health assessments.

---

## 9. Student Scenario Simulation

BayesStudy includes three predefined student scenarios to demonstrate how different academic conditions affect predictions and study recommendations.

### 9.1 Scenario 1 — Struggling Student

| Input | Value |
|---|---|
| Concept 1 Difficulty | Hard |
| Concept 2 Difficulty | Easy |
| Concept 3 Difficulty | Hard |
| Mastery | Low |
| Stress | High |
| Days Until Exam | Near |

Observed results:

| Output | Result |
|---|---|
| Exam Readiness | 15% |
| Stress Risk | 90% |
| Recommended Action | Intensive Study |
| Study Duration | 5 hours |
| Expected Utility | 0.00 |


The model identifies a student with low readiness and high stress risk.

Intensive Study achieves the highest utility under the baseline assumptions. However, recommending a five-hour study session to a highly stressed student highlights an important limitation of the current decision model.

### 9.2 Scenario 2 — Average Student

| Input | Value |
|---|---|
| Concept 1 Difficulty | Easy |
| Concept 2 Difficulty | Hard |
| Concept 3 Difficulty | Easy |
| Mastery | Low |
| Stress | Low |
| Days Until Exam | Far |

Observed results:

| Output | Result |
|---|---|
| Exam Readiness | 55% |
| Stress Risk | 10% |
| Recommended Action | Intensive Study |
| Study Duration | 5 hours |
| Expected Utility | 62.50 |


The student has moderate predicted readiness and relatively low stress risk. Under the baseline utility function, Intensive Study provides the highest estimated utility.

### 9.3 Scenario 3 — Well-Prepared Student

| Input | Value |
|---|---|
| Concept 1 Difficulty | Easy |
| Concept 2 Difficulty | Easy |
| Concept 3 Difficulty | Easy |
| Mastery | High |
| Stress | Low |
| Days Until Exam | Far |

Observed results:

| Output | Result |
|---|---|
| Exam Readiness | 90% |
| Stress Risk | 10% |
| Recommended Action | Light Review |
| Study Duration | 1 hour |
| Expected Utility | 94.40 |


Because the student's initial readiness is already high, additional intensive study provides limited modeled benefit while introducing greater stress and time costs.

The model therefore recommends a shorter review session.

### 9.4 Scenario Comparison

| Scenario | Exam Readiness | Stress Risk | Recommendation |
|---|---:|---:|---|
| Struggling Student | 15% | 90% | Intensive Study |
| Average Student | 55% | 10% | Intensive Study |
| Well-Prepared Student | 90% | 10% | Light Review |

The predefined scenarios provide reproducible examples for automated testing, system evaluation, and project demonstrations.

These scenarios are synthetic examples and should not be interpreted as empirical evidence of real-world educational effectiveness.

---

## 10. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Core application development. |
| pgmpy | Bayesian Network construction and probabilistic inference. |
| NumPy | Numerical computation and probability manipulation. |
| pandas | Tabular data processing and experimental result management. |
| Matplotlib | Experimental data visualization and evaluation charts. |
| Streamlit | Interactive web application development. |
| Google Calendar API | External calendar event scheduling. |
| OAuth 2.0 | Secure user authorization. |
| Google API Python Client | Communication with Google Calendar services. |
| pytest | Automated software testing. |
| Git and GitHub | Version control and project documentation. |
| Markdown | Technical documentation and evaluation reporting. |

---

## 11. Project Structure

```text
bayesian-study-planner/
├── app.py
├── README.md
├── requirements.txt
├── .gitignore
│
├── src/
│   ├── cpt.py
│   ├── bayesian_model.py
│   ├── inference.py
│   ├── decision.py
│   ├── calendar_integration.py
│   ├── scheduling.py
│   ├── scenarios.py
│   ├── evaluation.py
│   ├── utility_experiment.py
│   └── scenario_evaluation.py
│
├── tests/
│   ├── test_bayesian_model.py
│   ├── test_inference.py
│   ├── test_decision.py
│   ├── test_calendar_integration.py
│   ├── test_calendar_mock.py
│   ├── test_scheduling.py
│   ├── test_scenarios.py
│   ├── test_evaluation.py
│   └── test_scenario_evaluation.py
│
├── docs/
│   ├── network_design.md
│   ├── report.md
│   ├── evaluation_report.md
│   └── screenshots/
│       ├── average_student.png
│       ├── calendar_preview.png
│       ├── calendar_success.png
│       ├── custom_student.png
│       ├── pytest_results.png
│       ├── struggling_student.png
│       └── well_prepared_student.png
│
└── results/
    ├── final_test_results.txt
    ├── baseline/
    │   ├── decision_original.txt
    │   ├── exhaustive_evaluation.csv
    │   └── recommendation_distribution.png
    ├── sensitivity_analysis.csv
    ├── sensitivity_analysis.png
    ├── exhaustive_evaluation.csv
    ├── recommendation_distribution.png
    ├── utility_weight_comparison.csv
    ├── utility_weight_comparison.png
    ├── scenario_evaluation.csv
    ├── scenario_comparison.png
    └── scenario_utilities.png
```

Local-only authentication files:

```text
credentials.json
token.json
```

These files must not be included in the public repository.

---

## 12. Installation

### 12.1 Clone the Repository

```bash
git clone https://github.com/EsmeYang/bayesian-study-planner.git
cd bayesian-study-planner
```

### 12.2 Create a Virtual Environment

```bash
python3 -m venv .venv
```

Activate the virtual environment on macOS or Linux:

```bash
source .venv/bin/activate
```

For Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 12.3 Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 12.4 Configure Google Calendar

Google Calendar integration requires a locally configured OAuth client.

Follow the Google Cloud configuration instructions in Section 7.

The Bayesian prediction, expected utility, scenario simulation, and evaluation features can be used without authorizing Google Calendar access.

---

## 13. Running the Application

### Run the Bayesian Network

```bash
python -m src.bayesian_model
```

### Run Bayesian Inference

```bash
python -m src.inference
```

### Run Expected Utility Decision Making

```bash
python -m src.decision
```

### Run Google Calendar Integration

```bash
python -m src.calendar_integration
```

### Launch the Streamlit Web Application

```bash
python -m streamlit run app.py
```

Open the application in your browser:

[http://localhost:8501](http://localhost:8501)

### Application Usage

1. Select a predefined student scenario or configure a custom student profile.
2. Click **Generate Recommendation**.
3. Review the Bayesian prediction results.
4. Compare the expected utility of the available study actions.
5. Review the personalized study recommendation.
6. Select a study date and start time if scheduling is desired.
7. Review the generated calendar event preview.
8. Confirm and submit the event to Google Calendar.

To stop the local Streamlit server, press `Ctrl + C` in the terminal.

---

## 14. Model Evaluation

BayesStudy includes a systematic evaluation framework to examine model behavior, decision sensitivity, and software correctness.

The evaluation consists of four main experimental components:

1. Bayesian Network sensitivity analysis.
2. Exhaustive evaluation of all complete student input combinations.
3. Utility weight sensitivity analysis.
4. Representative student scenario evaluation.

See the [Final Project Report](docs/report.md) for the final release and the [Evaluation Report](docs/evaluation_report.md) for historical experiment details.

### 14.1 Bayesian Network Sensitivity Analysis

A one-variable-at-a-time sensitivity analysis evaluates how each of the six input variables influences predicted exam readiness and stress risk.

The baseline profile consists of:

- Three easy concepts.
- Low mastery.
- Low stress.
- An exam that is not imminent.

The baseline predicted exam readiness is 65%, and the baseline predicted stress risk is 10%.

Each input variable is changed independently while the other variables remain constant.

| Variable | State Change | Readiness Change | Stress Risk Change |
|---|---|---:|---:|
| Concept1Difficulty | Easy → Hard | −10 pp | 0 pp |
| Concept2Difficulty | Easy → Hard | −10 pp | 0 pp |
| Concept3Difficulty | Easy → Hard | −10 pp | 0 pp |
| Mastery | Low → High | +25 pp | 0 pp |
| Stress | Low → High | −15 pp | +45 pp |
| DaysUntilExam | Far → Near | −15 pp | +25 pp |

*pp = percentage points.*

![Bayesian Network Sensitivity Analysis](results/sensitivity_analysis.png)

**Key findings:**

- Mastery produces the largest positive change in predicted exam readiness.
- Increasing concept difficulty reduces predicted readiness.
- Higher stress reduces readiness and increases stress risk.
- Greater exam proximity reduces readiness and increases stress risk.
- Concept difficulty and mastery do not directly influence StressRisk in the current network.

These results are consistent with the relationships encoded in the conditional probability distributions.

They demonstrate internal model consistency rather than empirically established educational relationships.

### 14.2 Exhaustive Evaluation

Each of the six input variables has two possible states.

The complete input space therefore contains:

```math
2^6=64
```

All 64 possible complete student profiles were evaluated.

For each profile, the expected utilities of all three study actions were calculated.

```math
64\times3=192
```

This resulted in 192 baseline action utility evaluations.

#### Recommendation Distribution

| Recommended Action | Profiles | Percentage |
|---|---:|---:|
| Intensive Study | 60 | 93.75% |
| Light Review | 4 | 6.25% |
| Rest Day | 0 | 0.00% |
| **Total** | **64** | **100%** |

![Recommendation Distribution](results/recommendation_distribution.png)

#### Predicted Probability Ranges

| Prediction | Minimum | Maximum |
|---|---:|---:|
| Exam Readiness | 5% | 90% |
| Stress Risk | 10% | 90% |

The exhaustive evaluation confirmed that the model generates valid probabilities and action utilities for every supported complete input combination.

However, the baseline decision model strongly favors Intensive Study.

The readiness benefit assigned to Intensive Study generally outweighs its additional stress and time costs. Consequently, Rest Day is never selected under the baseline configuration.

This finding identifies a limitation of the current utility assumptions rather than an implementation failure.

The recommendation distribution represents equally enumerated input combinations, not the observed distribution of a real student population.

### 14.3 Utility Weight Sensitivity Analysis

To investigate the strong preference for Intensive Study, five utility configurations were evaluated.

The readiness weight was held constant at 100, while the stress penalty and hourly time cost were varied.

Each configuration was evaluated across all 64 student profiles and all three study actions.

```math
5\times64\times3=960
```

This resulted in 960 action utility evaluations within the weight comparison experiment.

| Configuration | Readiness Weight | Stress Weight | Time Weight | Intensive Study | Light Review | Rest Day |
|---|---:|---:|---:|---:|---:|---:|
| Baseline | 100 | 30 | 2 | 60 | 4 | 0 |
| Higher Stress Penalty | 100 | 40 | 2 | 60 | 4 | 0 |
| Higher Time Cost | 100 | 30 | 3 | 16 | 48 | 0 |
| Balanced | 100 | 40 | 3 | 0 | 16 | 48 |
| Wellbeing Focused | 100 | 50 | 3 | 0 | 16 | 48 |

![Utility Weight Sensitivity Analysis](results/utility_weight_comparison.png)

#### Key Findings

- Increasing the stress penalty from 30 to 40 without changing the hourly time cost does not change the aggregate recommendation distribution.
- Increasing the hourly time cost from 2 to 3 reduces Intensive Study recommendations from 60 to 16.
- Increasing both the stress penalty and hourly time cost causes Rest Day to become the dominant recommendation.
- None of the five tested configurations recommends all three actions across the evaluated input space.
- The recommendation distribution is sensitive to the relative importance assigned to readiness, stress, and study time.

#### Final Model Selection

The original utility configuration is retained in the implemented application.

Although alternative configurations produce different recommendation distributions, there is insufficient empirical evidence to establish that any alternative is more appropriate for real students.

A more evenly distributed set of recommendations would not necessarily indicate a more effective decision model.

Future versions could calibrate utility parameters using student feedback, observed learning outcomes, and individual preferences.

### 14.4 Representative Student Scenario Evaluation

The three predefined student scenarios were evaluated using the application's actual recommendation function.

#### Prediction Results

| Student Profile | Exam Readiness | Stress Risk |
|---|---:|---:|
| Struggling Student | 15% | 90% |
| Average Student | 55% | 10% |
| Well-Prepared Student | 90% | 10% |

![Student Scenario Comparison](results/scenario_comparison.png)

#### Expected Utility Results

| Scenario | Intensive Study EU | Light Review EU | Rest Day EU | Recommendation |
|---|---:|---:|---:|---|
| Struggling Student | 0.00 | −4.60 | −6.00 | Intensive Study |
| Average Student | 62.50 | 59.40 | 55.00 | Intensive Study |
| Well-Prepared Student | 82.50 | 94.40 | 90.00 | Light Review |

![Expected Utility by Scenario](results/scenario_utilities.png)

The scenario evaluation demonstrates that the system can produce different predictions and recommendations based on student characteristics.

It also highlights the importance of evaluating the assumptions underlying the recommendation mechanism.

### 14.5 Reproducing the Experiments

Run the following commands from the project root:

```bash
python -m src.evaluation
python -m src.utility_experiment
python -m src.scenario_evaluation
```

The experimental scripts generate CSV files and visualization charts in the `results/` directory.

### 14.6 Generated Evaluation Artifacts

| File | Description |
|---|---|
| `sensitivity_analysis.csv` | Input variable sensitivity results. |
| `sensitivity_analysis.png` | Sensitivity analysis visualization. |
| `exhaustive_evaluation.csv` | Results for all 64 complete student profiles. |
| `recommendation_distribution.png` | Baseline recommendation distribution. |
| `utility_weight_comparison.csv` | Results for five utility configurations. |
| `utility_weight_comparison.png` | Utility weight comparison visualization. |
| `scenario_evaluation.csv` | Representative student scenario results. |
| `scenario_comparison.png` | Predicted probability comparison. |
| `scenario_utilities.png` | Expected utility comparison. |

The original decision model and baseline experimental results are preserved in the `results/baseline/` directory.

### 14.7 Evaluation Summary

The experiments demonstrate that BayesStudy operates consistently with its specified model assumptions.

The evaluation also identifies meaningful limitations, particularly the sensitivity of recommendations to utility weights and the lack of empirical calibration.

These experiments use synthetic student profiles and manually specified parameters. They do not establish real-world predictive accuracy or educational effectiveness.

---

## 15. Automated Testing

The project uses `pytest` to validate the correctness of its core components and evaluation procedures.

### 15.1 Run All Tests

```bash
python -m pytest -v
```

For a more concise test summary:

```bash
python -m pytest -q
```

### 15.2 Current Test Results

```text
66 passed, 1 warning in 2.02s
```

All 66 implemented automated tests passed in the final local release verification.


The warning is related to a deprecated component in the `pgmpy` dependency and did not cause any test failures.

### 15.3 Test Coverage by Component

| Component | Number of Tests | Status |
|---|---:|---|
| Bayesian Network | 7 | Passed |
| Bayesian Inference | 5 | Passed |
| Expected Utility and Decision Making | 7 | Passed |
| Calendar Event Generation | 6 | Passed |
| Student Scenario Simulation | 8 | Passed |
| Sensitivity Analysis | 7 | Passed |
| Exhaustive Evaluation | 8 | Passed |
| Scenario Evaluation | 6 | Passed |
| Scheduling and date validation | 10 | Passed |
| Mock Calendar API | 2 | Passed |
| **Total** | **66** | **Passed** |

### 15.4 Bayesian Network Testing

Tests verify:

- Bayesian Network validity.
- Correct number of random variables.
- Correct number of directed edges.
- Correct number of conditional probability distributions.
- Probability normalization.
- Parent relationships for Exam Readiness.
- Parent relationships for Stress Risk.

### 15.5 Bayesian Inference Testing

Tests verify:

- Predicted probabilities remain within valid bounds.
- Higher stress increases predicted stress risk.
- Higher mastery improves predicted exam readiness.
- Correct predictions for a fully observed student profile.
- Support for partial evidence.

### 15.6 Expected Utility Testing

Tests verify:

- Availability of all three study actions.
- Correct study durations.
- Expected utility calculation.
- Valid adjusted probabilities.
- Handling of invalid study actions.
- Selection of the highest-utility recommendation.
- Return of all available action evaluations.

### 15.7 Calendar Integration Testing

Tests verify:

- Correct Intensive Study event duration.
- Correct Light Review event duration.
- No study event generation for Rest Day.
- Required calendar event fields.
- Handling of invalid actions.
- Timezone validation.

These automated tests validate event generation without making live Google Calendar API requests.

OAuth authentication and actual calendar event creation are evaluated separately through manual integration testing.

### 15.8 Scenario Simulation Testing

Tests verify:

- Availability of all three predefined scenarios.
- Correct number of student input variables.
- Handling of invalid scenario names.
- Protection of original scenario data through copying.
- Expected recommendation for the Struggling Student scenario.
- Expected recommendation for the Well-Prepared Student scenario.
- Higher readiness for the Well-Prepared Student compared with the Struggling Student.
- Successful recommendation generation for all predefined scenarios.

### 15.9 Sensitivity Analysis Testing

Tests verify:

- Evaluation of all six input variables.
- Positive effect of mastery on predicted readiness.
- Negative effect of stress on predicted readiness.
- Positive effect of stress on predicted stress risk.
- Increased stress risk when the exam is near.
- Valid probability bounds.
- Preservation of the original baseline profile.

### 15.10 Exhaustive Evaluation Testing

Tests verify:

- Evaluation of all 64 complete student profiles.
- Absence of duplicate input profiles.
- Valid prediction probability bounds.
- Valid recommended study actions.
- Selection of the highest calculated utility.
- Availability of different recommendations across the input space.
- Absence of missing evaluation values.
- Finite utility scores.

### 15.11 Scenario Evaluation Testing

Tests verify:

- Evaluation of all three predefined scenarios.
- Unique scenario names.
- Valid prediction probability bounds.
- Selection of the highest calculated utility.
- Consistency between recommended actions and study durations.
- Absence of missing evaluation values.

### 15.12 Testing Limitations

The passing test count demonstrates that the implemented test cases succeeded.

It does not represent measured code coverage, guarantee the absence of all defects, or establish the empirical accuracy of the Bayesian model.

The utility weight comparison is evaluated through reproducible experimental execution rather than a dedicated automated test module.

---

## 16. Learning Analytics and Educational Applications

BayesStudy demonstrates how Learning Analytics techniques can support personalized academic decision-making.

The project combines three major concepts.

### Probabilistic Modeling

Bayesian Networks represent uncertainty and dependencies between student characteristics and learning outcomes.

### Decision Support

Expected utility theory provides a structured approach to comparing alternative study actions under uncertainty.

### Personalized Learning

Different student profiles can generate different predictions and recommendations, allowing the system to adapt its output to individual academic situations.

### Potential Educational Applications

- Personalized study planning.
- Examination preparation support.
- Student self-regulated learning.
- Academic workload management.
- Exploration of relationships between mastery, difficulty, and stress.
- Educational decision-support system prototypes.

BayesStudy is intended as a Learning Analytics prototype rather than a validated academic or mental health assessment tool.

---

## 17. Model Assumptions and Limitations

The current implementation has several limitations.

### 17.1 Manually Defined Probabilities

The Bayesian Network uses handcrafted prior and conditional probability distributions rather than probabilities estimated from real student data.

The resulting probabilities should be interpreted as prototype model estimates rather than calibrated predictions.

### 17.2 Simplified Student Representation

The model represents mastery, stress, concept difficulty, and exam proximity using binary states.

Real student characteristics are more complex and may require additional variables or continuous measurements.

### 17.3 Hypothetical Action Effects

The effects of Intensive Study, Light Review, and Rest Day are represented through manually defined probability adjustments.

These effects have not been established through controlled educational experiments.

### 17.4 Fixed Utility Weights

The utility function uses fixed weights for readiness, stress risk, and study duration.

Different students may have different preferences and priorities.

The utility weight experiment demonstrates that changing these weights can substantially alter the recommendation distribution.

### 17.5 Recommendation Imbalance

Under the baseline utility configuration, Intensive Study is recommended for 60 of the 64 complete student profiles.

Rest Day is never selected.

This highlights the need for future utility calibration and stronger consideration of student wellbeing.

In particular, a high-stress student should not automatically be encouraged to undertake an intensive study session without considering individual circumstances.

### 17.6 Limited Personalization

Personalization is currently based on user-provided student characteristics rather than historical learning behavior or continuously updated student records.

### 17.7 Static Bayesian Model

The current Bayesian Network represents a student's state at a particular point in time.

It does not automatically update its parameters based on previous study sessions or observed learning outcomes.

### 17.8 Calendar Scheduling Limitations

The application does not automatically guarantee conflict-free scheduling or optimize study sessions across multiple days.

Calendar submission requires user authorization and an available Google Calendar connection.

Persistent duplicate-event prevention and comprehensive calendar availability checking remain opportunities for future improvement.

### 17.9 Evaluation Limitations

The system has been evaluated through automated tests, synthetic student scenarios, exhaustive input enumeration, sensitivity analysis, and manual integration testing.

Further evaluation using real student data would be required to assess predictive accuracy, usability, and educational effectiveness.

---

## 18. Development Roadmap

| Week | Milestone | Status |
|---|---|---|
| Week 8 | Python environment setup and Bayesian Network construction | Completed |
| Week 9 | Variable Elimination and probabilistic inference | Completed |
| Week 10 | Expected utility and personalized study recommendations | Completed |
| Week 11 | Google Calendar API and OAuth integration | Completed |
| Week 12 | Streamlit interface and student scenario simulation | Completed |
| Week 13 | Model evaluation, system testing, and presentation preparation | Completed (baseline) |
| Week 14 | Final documentation, project refinement, and submission | Implemented; final local verification pending |

### Current Development Status

The core Bayesian inference engine, expected utility decision model, student scenario simulation, Google Calendar integration, and interactive Streamlit application have been implemented.

Completed evaluation and testing activities include:

- Sensitivity analysis of all six input variables.
- Exhaustive evaluation of all 64 complete student profiles.
- 192 baseline action utility evaluations.
- Five utility weight configurations and 960 action utility evaluations.
- Three representative student scenario evaluations.
- Live Google Calendar event creation.
- 66 passing automated tests.
- Five experimental visualization charts.
- Four experimental CSV datasets.
- Seven application and testing screenshots.
- A comprehensive evaluation report.

The remaining development tasks focus on final presentation preparation, documentation review, and project submission.

---

## 19. Future Improvements

Potential future extensions include:

### Data-Driven Bayesian Modeling

- Learn Bayesian Network parameters from anonymized educational datasets.
- Introduce more detailed mastery and stress levels.
- Incorporate additional variables such as fatigue, learning strategies, and available study time.
- Validate predicted probabilities against observed student outcomes.

### Personalized Decision Making

- Allow students to customize utility weights.
- Calibrate action effects using student feedback.
- Incorporate stronger wellbeing considerations.
- Introduce flexible study durations rather than fixed one-hour and five-hour sessions.
- Explore more comprehensive sensitivity analysis of probability distributions and decision parameters.

### Dynamic Student Modeling

- Extend the Bayesian Network into a Dynamic Bayesian Network.
- Incorporate historical learning behavior.
- Track changes in student mastery over time.
- Update recommendations based on completed study sessions.

### Scheduling Improvements

- Support multiple courses and examinations.
- Automatically detect calendar scheduling conflicts.
- Generate multi-day personalized study schedules.
- Improve persistent duplicate-event prevention.

### Software Quality and Evaluation

- Expand automated testing to cover the Streamlit interface.
- Expand mocked Google Calendar API integration tests to cover OAuth failures.
- Add dedicated automated tests for utility weight experiments.
- Conduct user studies to evaluate usability and recommendation quality.
- Assess educational effectiveness using real learning outcomes.

---

## 20. Documentation and Resources

### Project Documentation

| Document | Description |
|---|---|
| [README.md](README.md) | Project overview, architecture, installation, usage, evaluation, and testing. |
| [Network Design](docs/network_design.md) | Bayesian Network structure, probability distributions, and modeling assumptions. |
| [Final Project Report](docs/report.md) | Complete final report, model design, evaluation, testing, discussion and reproduction. |
| [Evaluation Report](docs/evaluation_report.md) | Complete experimental methodology, results, interpretations, limitations, and future improvements. |
| [Experimental Results](results/) | Reproducible experimental datasets and visualizations. |

### Technical References

- [pgmpy Documentation](https://pgmpy.org/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [Google Calendar API Documentation](https://developers.google.com/workspace/calendar/api)
- [Google Calendar API Python Quickstart](https://developers.google.com/workspace/calendar/api/quickstart/python)
- [Google OAuth 2.0 Documentation](https://developers.google.com/identity/protocols/oauth2)
- [Matplotlib Documentation](https://matplotlib.org/stable/)
- [pandas Documentation](https://pandas.pydata.org/docs/)
- [pytest Documentation](https://docs.pytest.org/)
- [Python Documentation](https://docs.python.org/3/)

The project also applies concepts introduced in COSC 329, including Bayesian Networks, probabilistic inference, uncertainty modeling, and expected utility theory.

---

## 21. AI Assistance

Generative AI assistance was used during development to support:

- Implementation planning.
- Python code development.
- Debugging and troubleshooting.
- Automated test design.
- Streamlit interface development.
- Google Calendar integration guidance.
- Experimental evaluation design.
- Interpretation of model sensitivity results.
- Technical documentation.

The implementation was developed and tested locally, with automated tests, reproducible experiments, and manual execution used to verify system behavior.

The reported experimental results are based on actual local program executions.

---

## 22. Conclusion

BayesStudy successfully integrates Bayesian probabilistic inference, utility-based decision-making, an interactive Streamlit interface, and Google Calendar scheduling into a personalized learning support prototype.

The project demonstrates how probabilistic models can represent uncertainty in student learning and how decision-theoretic approaches can translate model predictions into actionable recommendations.

The evaluation covers all 64 possible complete student input combinations, 192 baseline action utility evaluations, five utility weight configurations, and three representative student scenarios.

All 66 automated software tests passed, and live Google Calendar event creation was successfully demonstrated.

The evaluation confirms that the prototype operates consistently with its specified assumptions and tested software requirements.

It also identifies important limitations, including manually specified probabilities, fixed action effects, and sensitivity to utility weights.

Overall, BayesStudy provides a practical demonstration of Learning Analytics concepts while establishing a foundation for future data-driven and wellbeing-aware personalized study planning.

---

## 23. Author

**Esme Yang**

Computer Science — Bachelor of Science

University of British Columbia Okanagan

COSC 329 — Learning Analytics

GitHub: [EsmeYang](https://github.com/EsmeYang)

---

**BayesStudy — Turning uncertainty into personalized study decisions.**