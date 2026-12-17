import os
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from groq import Groq
import planner as p
import ai

load_dotenv()
st.set_page_config(page_title="Weekly Meal Planner", page_icon="🥗", layout="wide")
st.title("Weekly meal planner and grocery list")
st.caption("This is not medical or diet advice. Consult a qualified professional for dietary needs.")

def api_key():
    try: return st.secrets["GROQ_API_KEY"]
    except Exception: return os.getenv("GROQ_API_KEY")

file=st.file_uploader("Upload recipes.csv", type="csv")
if not file: st.info("Upload data/recipes.csv to begin."); st.stop()
try:
    raw=pd.read_csv(file)
    df,warnings=p.clean(raw)
except Exception as e:
    st.error(f"Could not use this file. {e}"); st.stop()
st.dataframe(raw, height=220)
for w in warnings: st.warning(w)

a,b,c=st.columns(3)
diet=a.selectbox("Diet", list(p.ALLOWED))
limit=int(b.number_input("Daily calorie limit (kcal)", 500, 5000, 1800, 50))
cuisines=["Any"]+(sorted(df.cuisine.dropna().unique()) if "cuisine" in df else [])
cuisine=c.selectbox("Cuisine", cuisines)
signature=(file.file_id,diet,limit,cuisine)

if st.button("Plan my week", type="primary"):
    st.session_state.pop("result",None)
    pool=p.filter_recipes(df,diet,cuisine)
    problem=p.feasibility(pool,limit)
    if problem: st.error(problem); st.stop()
    if not api_key(): st.error("Add GROQ_API_KEY to .env or Streamlit Secrets."); st.stop()
    client=Groq(api_key=api_key())
    try:
        with st.spinner("Planning and checking your week..."):
            plan=ai.make_plan(client,pool,limit)
    except Exception as e:
        st.error(f"Planning failed: {e}"); st.stop()
    table=p.plan_table(plan,pool)
    try: tips=ai.make_tips(client,table)
    except Exception as e: tips=[]; st.warning(f"Tips unavailable: {e}")
    st.session_state.result=(signature,table,p.grocery_list(table,pool),tips)

result=st.session_state.get("result")
if result and result[0]==signature:
    _,table,grocery,tips=result
    st.subheader("Your week")
    st.dataframe(table.pivot(index="meal_type",columns="day",values="recipe_name").loc[p.MEALS,p.DAYS])
    st.subheader("Daily calories")
    totals=table.groupby("day",sort=False).calories.sum()
    st.dataframe(totals.to_frame().T)
    st.subheader("Prep-ahead tips")
    for t in tips: st.markdown(f"- {t}")
    st.subheader("Grocery list")
    st.dataframe(grocery, hide_index=True)
    st.download_button("Download grocery list (CSV)", grocery.to_csv(index=False), "grocery_list.csv", "text/csv")
