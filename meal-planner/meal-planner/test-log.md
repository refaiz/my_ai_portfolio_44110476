# Test log
## Offline tests (`pytest`, no API key needed)
| # | Input | Result |
|---|---|---|
|1|Sample CSV has 60+ rows|PASS|
|2|Missing column|PASS|
|3|Empty file|PASS|
|4|Recipe with missing ingredients|PASS|
|5|Calorie limit too low|PASS|
|6|Vegan pool has no dairy|PASS|
|7|Valid plan accepted|PASS|
|8|Unknown recipe_id rejected|PASS|
|9|Consecutive repeat rejected|PASS|
|10|Over-calorie day rejected|PASS|
|11|Grocery totals with kg to g|PASS|

## Live tests (run in the app, then fill in)
| Diet / cuisine / limit | Result | Notes |
|---|---|---|
|Vegan / Any / 1600| | |
|Veg / Indian / 1800| | |
|Non-veg / Asian / 2000| | |
|Veg / Mediterranean / 1400| | |

## Prompt change and re-test
Idea: add to prompts/plan.txt "Before answering, add up each day's calories and fix any day over the limit."
Run the same live input 5 times before and after.
Before (valid runs):
After (valid runs):
Did it help?
