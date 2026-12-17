"""Groq calls, with re-prompting until the plan passes validation."""
import json, os
from pathlib import Path
from planner import validate, DAYS, MEALS

PROMPTS=Path(__file__).parent/"prompts"
MODEL=os.getenv("GROQ_MODEL","openai/gpt-oss-120b")

def ask(client, prompt):
    r=client.chat.completions.create(model=MODEL, temperature=0.4, reasoning_effort="low",
        max_completion_tokens=3000, response_format={"type":"json_object"},
        messages=[{"role":"user","content":prompt}])
    return json.loads(r.choices[0].message.content or "")

def make_plan(client, pool, limit, tries=4):
    rows=pool[["recipe_id","meal_type","calories","prep_minutes"]].to_csv(index=False)
    base=(PROMPTS/"plan.txt").read_text().replace("{limit}",str(limit)).replace("{recipes}",rows)
    prompt=base; errors=[]
    for _ in range(tries):
        try: plan=ask(client,prompt)
        except json.JSONDecodeError: errors=["Output was not valid JSON."]; plan=None
        else: errors=validate(plan,pool,limit)
        if not errors: return plan
        prompt=(base+f"\nYour previous plan: {json.dumps(plan)}\nIt failed these checks:\n"
                +"\n".join(errors)+"\nReplace only the invalid entries and return the full plan.")
    raise RuntimeError("No valid plan after several attempts: "+"; ".join(errors[:3]))

def make_tips(client, table):
    busy=table.groupby("day",sort=False).prep_minutes.sum().nlargest(3).index
    rows=table[table.day.isin(busy)][["day","meal_type","recipe_name","prep_minutes"]].to_csv(index=False)
    tips=ask(client,(PROMPTS/"tips.txt").read_text().replace("{rows}",rows)).get("tips")
    if not isinstance(tips,list): raise ValueError("Tips came back in the wrong format.")
    return [str(t) for t in tips]
