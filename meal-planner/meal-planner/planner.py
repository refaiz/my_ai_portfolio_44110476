"""Pandas logic: loading, filtering, validation, totals. No LLM calls here."""
import re
import pandas as pd

REQUIRED = ["recipe_id","recipe_name","meal_type","diet","calories","ingredients","prep_minutes"]
MEALS = ["Breakfast","Lunch","Dinner"]
DAYS = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]
ALLOWED = {"Vegan":["Vegan"], "Veg":["Veg","Vegan"], "Non-veg":["Non-veg","Veg","Vegan"]}
PLANT = r"(coconut|soy|almond|oat) (milk|cream|yogurt|curd)|peanut butter"
DAIRY = r"\b(milk|curd|paneer|ghee|butter|buttermilk|cheese|yogurt|cream|khoa|whey)\b"

def has_dairy(text):
    return bool(re.search(DAIRY, re.sub(PLANT, "", str(text).lower())))

def parse(text):
    """'rice:80:g;egg:2:pcs' -> list of tuples; None if missing or malformed."""
    if not isinstance(text, str) or not text.strip(): return None
    out=[]
    for item in filter(None, (x.strip() for x in text.split(";"))):
        try:
            name,qty,unit=(p.strip().lower() for p in item.split(":"))
            qty=float(qty)
        except ValueError: return None
        if not name or not unit or not 0 < qty < float("inf"): return None
        if unit=="kg": qty,unit=qty*1000,"g"
        if unit=="l": qty,unit=qty*1000,"ml"
        out.append((name,qty,unit))
    return out or None

def clean(df):
    """Return (usable rows, warnings). Raises ValueError for a wrong file."""
    df=df.rename(columns=lambda c:str(c).strip().lower())
    missing=[c for c in REQUIRED if c not in df.columns]
    if missing: raise ValueError("Missing columns: "+", ".join(missing))
    if df.empty: raise ValueError("The file has no rows.")
    df=df.copy()
    for c in ["recipe_id","recipe_name","meal_type","diet"]:
        df[c]=df[c].astype(str).str.strip()
    for c in ["calories","prep_minutes"]:
        df[c]=pd.to_numeric(df[c],errors="coerce")
    bad=(df.ingredients.map(parse).isna() | ~(df.calories>0) | df.prep_minutes.isna()
         | ~df.meal_type.isin(MEALS) | ~df.diet.isin(list(ALLOWED))
         | df.recipe_id.duplicated(keep=False))
    warn=[f"Skipped {bad.sum()} invalid rows: {', '.join(df[bad].recipe_id)}"] if bad.any() else []
    return df[~bad].reset_index(drop=True), warn

def filter_recipes(df, diet, cuisine="Any"):
    out=df[df.diet.isin(ALLOWED[diet])]
    if diet=="Vegan": out=out[~out.ingredients.map(has_dairy)]
    if cuisine!="Any" and "cuisine" in out: out=out[out.cuisine==cuisine]
    return out

def feasibility(pool, limit):
    for m in MEALS:
        if (pool.meal_type==m).sum()<2:
            return f"Need at least 2 {m} recipes for these choices (to avoid consecutive repeats)."
    low=pool.groupby("meal_type").calories.min().sum()
    if limit<low: return f"Calorie limit too low: the lightest possible day is {low:.0f} kcal."

def validate(plan, pool, limit):
    """plan = {day: {meal: recipe_id}}. Returns a list of errors."""
    if not isinstance(plan,dict): return ["Response is not a JSON object."]
    info=pool.set_index("recipe_id"); errors=[]; prev=set()
    for d in DAYS:
        day=plan.get(d)
        if not isinstance(day,dict): errors.append(f"{d}: missing"); prev=set(); continue
        ids=[]
        for m in MEALS:
            rid=day.get(m)
            if not isinstance(rid,str) or rid not in info.index: errors.append(f"{d} {m}: id {rid} is not in the allowed list")
            elif info.at[rid,"meal_type"]!=m: errors.append(f"{d} {m}: {rid} is not a {m} recipe")
            else:
                ids.append(rid)
                if rid in prev: errors.append(f"{d} {m}: {rid} repeats from the previous day")
        total=info.loc[ids,"calories"].sum()
        if total>limit: errors.append(f"{d}: {total:.0f} kcal exceeds {limit}")
        prev=set(ids)
    return errors

def plan_table(plan, pool):
    t=pd.DataFrame([(d,m,plan[d][m]) for d in DAYS for m in MEALS],columns=["day","meal_type","recipe_id"])
    return t.merge(pool[["recipe_id","recipe_name","calories","prep_minutes"]],on="recipe_id",how="left")

def grocery_list(table, pool):
    ing=pool.set_index("recipe_id").ingredients
    rows=[x for rid in table.recipe_id for x in parse(ing[rid])]
    g=pd.DataFrame(rows,columns=["ingredient","quantity","unit"])
    return g.groupby(["ingredient","unit"],as_index=False).quantity.sum()[["ingredient","quantity","unit"]]
