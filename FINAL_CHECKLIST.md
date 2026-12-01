# Final submission gate
1. Rotate exposed OAuth credentials and revoke old tokens. Keep new credentials.json local.
2. Run `python -m pytest -q` in the existing Python 3.12 environment; save actual output.
3. Run `python -m src.evaluation`, `python -m src.utility_experiment`, `python -m src.scenario_evaluation` and compare CSVs with baseline.
4. Run `python -m streamlit run app.py`. Check both scenario defaults, 7/8 day boundary, past session and exam-day rejection. Create a confirmed test event before the exam; verify exact time and remove test event manually.
5. Check repository access and README in a clean clone; verify `git ls-files -- credentials.json token.json` is empty. Never upload private screenshots or the original ZIP.
6. Update the report verification paragraph with actual final results before submitting. No live API or full suite was verified in the packaging environment.
