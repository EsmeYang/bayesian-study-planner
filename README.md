# BayesStudy
Personalized Bayesian Study Planner · Esme Yang · COSC 329

BayesStudy scores three study actions for an upcoming exam, then proposes the earliest available slot for the highest-utility action that fits today. Each of up to five exams has its own date, three concept difficulty and mastery ratings, and current stress. The plan updates when those inputs change.

## Reproduce locally

From the extracted BayesStudy directory, use Python 3.12. macOS or Linux commands follow. On Windows, activate the environment with `.venv\Scripts\activate`.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -v
python -m src.evaluation
python -m streamlit run app.py
```

In **Offline preview**, switch among Struggling, Intermediate and Advanced. The table always shows all model scores. Actual options depend on local time. For a time-independent demo use the evaluation command, which simulates 09:00 on Dec 12, 2026 in America/Vancouver. **Difficulty-only: all hard** shares the Advanced preset's mastery, stress and exam proximity. Compare it with Advanced and Intermediate to isolate difficulty.

## Connect Google Calendar

1. Install `requirements-google.txt` into the same environment.
2. In Google Cloud, enable Google Calendar API, configure the OAuth consent screen, add your account as a test user where applicable, and create a **Desktop app** OAuth client. Save its downloaded JSON as `credentials.json` alongside `app.py`. Keep it private. See the [Python quickstart](https://developers.google.com/workspace/calendar/api/quickstart/python).
3. Run Streamlit locally and select **Google Calendar**. Use a study-recommending profile before exam day with time remaining in the 08:00–21:00 study window.
4. Select **Check Google Calendar availability** and complete the browser sign-in. The app uses the primary calendar's busy intervals. Review the exact event preview and select **Confirm and add this event**. If availability changes, refresh the plan.
5. Rest takes no calendar action. Offline previews assume an empty calendar. Google mode requires network access, a local browser, and valid credentials. The OAuth service is kept in the app session.

### Reproduce the live integration check

With the same local credentials and Google dependencies, run the following command during the study window. After OAuth consent it books one temporary study event in the primary calendar, checks its title and timestamps by reading it back, and removes it.

```sh
python -m src.live_calendar_check --output results/live_calendar_check.json
```

The December 12, 2026 record in `results/live_calendar_check.json` contains the observed OAuth, FreeBusy, insert, readback and deletion results. It contains no Google account details, credentials, or event identifiers.

## Model and decision

Eight nodes include three concept nodes with four states each (difficulty × mastery), two binary context nodes (stress and exam proximity), a three-state Action root, and two binary outcome nodes (exam success and high stress risk). Near means 0–7 calendar days. The five context inputs and each candidate action are evidence for separate `VariableElimination` queries of the two outcome marginals.

`EU = 100 × P(ExamSuccess=High) − 40 × P(StressRisk=High) − 2.2 × hours`. More utility ranks first, with fewer hours preferred on ties. Actions are Intensive Study (5 h), Light Review (1 h), and Rest Day (0 h). The planner shows the unconstrained winner and selects the best feasible action for today. Google writes require explicit confirmation.

The root priors and formulas for every conditional column are in `src/bayesian_model.py` and in the submission report. CPT values and utility weights express design assumptions. Exam success denotes reaching the student's target performance. The prototype uses no training data.

## Source and evidence map

| Location | Feature or evidence |
| --- | --- |
| `app.py` | Multiple exam inputs, live recommendations, score comparison, calendar confirmation |
| `src/bayesian_model.py` | Network structure, handcrafted priors, conditional probability formulas |
| `src/decision.py` | Built-in exact inference and expected-utility ranking |
| `src/scheduling.py` | Date buckets, study window, conflict-aware slot selection and fallback |
| `src/calendar_integration.py` | OAuth, FreeBusy, event payload and confirmed Events.insert |
| `src/scenarios.py`, `src/evaluation.py` | Profile fixtures, exhaustive evaluation, stress weight sweep, simulated calendar runs |
| `tests/test_system.py` | CPT checks, hand calculations, 256-profile assertions, date and calendar cases |
| `tests/test_app.py` | Streamlit multi-exam and calendar confirmation flows |
| `results/scenarios.csv`, `results/exhaustive.csv` | All profile evidence, posterior probabilities, utilities and model winners |
| `results/stress_sensitivity.csv`, `results/calendar_demo.json` | Policy sensitivity and simulated event payloads |
| `src/live_calendar_check.py`, `results/live_calendar_check.json` | Real Calendar test runner and anonymized result |
| `results/test_run.txt` | Captured pytest transcript |

## Status and limits

- The 25 automated checks passed on Python 3.12.2. pgmpy emitted one upstream deprecation warning. The Streamlit confirmation flow used a mock service. The live runner exercised the same production adapter with desktop OAuth, FreeBusy, Events.insert, Events.get and cleanup. The first live run exposed a sub-second timestamp round-trip mismatch. The scheduler now rounds starts up to whole seconds, and the live rerun and regression test passed.
- The planner looks at today's primary-calendar availability and reevaluates when students return. Exam profiles are session-local. It does not keep a mastery history or optimize across multiple days or exams jointly.
- An event ID is stable for the same exam name, exam date and study day. The app rechecks the proposed interval before writing. Google FreeBusy and Events.insert are separate requests, so an external event can still be added between them.
- A date-only exam input excludes study on the exam date. Google OAuth is for local running. Exam and stress outcomes are simulated; no empirical predictive accuracy or causal effect was measured.
