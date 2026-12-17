# Weekly Meal Planner & Grocery List (AI-32)
**Problem:** plan 7 days x 3 meals by diet, calories and cuisine, and build one grocery list.
**Dataset:** synthetic, 81 rows (`data/recipes.csv`, made by `make_data.py`). Calories are illustrative.
An extra `cuisine` column supports the cuisine choice. Mediterranean and Asian rows share base recipes.
**Model:** `openai/gpt-oss-120b` on Groq (change with `GROQ_MODEL`).

## Run
    python -m venv .venv
    .venv\Scripts\activate        # Mac/Linux: source .venv/bin/activate
    pip install -r requirements.txt
    copy .env.example .env        # Mac/Linux: cp; then add your key
    streamlit run app.py
Tests: `pip install pytest` then `pytest`

## AI workflow and prompts
pandas filters recipes -> only id, meal type, calories and prep time go to `prompts/plan.txt` ->
Python validates -> errors are re-prompted (up to 4 attempts) -> `prompts/tips.txt` writes tips
for the 3 busiest days. All totals are computed with pandas.

Diet rule: Veg includes Vegan recipes; Non-veg includes all.

## Test results and improvement
See `test-log.md`.

## Responsible AI
Not medical diet advice. Vegan plans are filtered for dairy words. No personal data is used.

## Deploy
Push to GitHub, create an app at share.streamlit.io with `app.py`, and add under Secrets:
`GROQ_API_KEY = "your_key"`

**Live app link:** _add after deployment_
