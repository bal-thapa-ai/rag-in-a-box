Tests are intentionally lightweight integration checks that validate the API contract.

How to run:
1) Ensure OPENAI_API_KEY is set in your environment (or .env)
2) Install dev deps:
   pip install -r requirements.txt
   pip install pytest
3) Run:
   pytest -q

Notes:
- Tests automatically skip if OPENAI_API_KEY is not set.
- These tests validate the scoring contract: sources[].score is a similarity score in [0.0, 1.0].
