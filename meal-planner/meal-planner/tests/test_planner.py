import sys, copy; sys.path.insert(0,".")
import pandas as pd, planner as p

df,_=p.clean(pd.read_csv("data/recipes.csv"))
pool=p.filter_recipes(df,"Vegan","Indian")
ids={m:pool[pool.meal_type==m].recipe_id.tolist() for m in p.MEALS}
plan={d:{m:ids[m][i%2] for m in p.MEALS} for i,d in enumerate(p.DAYS)}

def test_01_rows(): assert len(df)>=60
def test_02_missing_column():
    try: p.clean(df.drop(columns="diet")); assert False
    except ValueError: pass
def test_03_empty_file():
    try: p.clean(df.head(0)); assert False
    except ValueError: pass
def test_04_missing_ingredients():
    x=df.copy(); x.loc[0,"ingredients"]=None
    out,w=p.clean(x); assert len(out)==len(df)-1 and w
def test_05_low_limit(): assert "too low" in p.feasibility(pool,300)
def test_06_vegan_no_dairy(): assert not p.filter_recipes(df,"Vegan").ingredients.map(p.has_dairy).any()
def test_07_valid_plan(): assert p.validate(plan,pool,2000)==[]
def test_08_unknown_id():
    x=copy.deepcopy(plan); x["Mon"]["Lunch"]="R999"; assert p.validate(x,pool,2000)
def test_09_consecutive_repeat():
    x=copy.deepcopy(plan); x["Tue"]=x["Mon"]; assert p.validate(x,pool,2000)
def test_10_over_calories(): assert p.validate(plan,pool,500)
def test_11_grocery_totals():
    t=pd.DataFrame({"recipe_id":["A","A","B"]})
    r=pd.DataFrame({"recipe_id":["A","B"],"ingredients":["rice:80:g","rice:1:kg"]})
    assert p.grocery_list(t,r).quantity.tolist()==[1160]
