"""Creates the synthetic data/recipes.csv (81 rows)."""
import pandas as pd
# cuisine -> meal -> [(name, ingredients)]; order: 3 Vegan, 3 Veg, 3 Non-veg
D = {
"Indian": {
"Breakfast":["Poha|poha:80:g;peanut:20:g;onion:50:g","Vegetable Upma|rava:80:g;carrot:40:g;onion:40:g","Idli Sambar|idli batter:200:g;toor dal:30:g;tomato:50:g",
 "Curd Poha|poha:70:g;curd:100:g;cucumber:40:g","Paneer Paratha|wheat flour:80:g;paneer:60:g;ghee:5:g","Masala Oats with Milk|oats:60:g;milk:200:ml;carrot:30:g",
 "Egg Bhurji Toast|egg:2:pcs;bread:2:pcs;onion:40:g","Chicken Paratha|wheat flour:80:g;chicken:80:g;onion:30:g","Masala Omelette|egg:3:pcs;onion:40:g;tomato:40:g"],
"Lunch":["Chana Masala Rice|chickpea:80:g;rice:80:g;tomato:80:g","Rajma Rice|rajma:80:g;rice:80:g;onion:60:g","Sambar Rice|rice:90:g;toor dal:50:g;carrot:50:g",
 "Curd Rice|rice:80:g;curd:150:g;cucumber:50:g","Palak Paneer Roti|spinach:150:g;paneer:100:g;wheat flour:80:g","Veg Pulao Raita|rice:90:g;peas:50:g;curd:100:g",
 "Chicken Curry Rice|chicken:150:g;rice:80:g;tomato:80:g","Fish Curry Rice|fish:150:g;rice:80:g;coconut milk:80:ml","Egg Curry Roti|egg:2:pcs;wheat flour:80:g;onion:60:g"],
"Dinner":["Dal Roti|toor dal:60:g;wheat flour:80:g;tomato:50:g","Vegetable Khichdi|rice:60:g;moong dal:40:g;carrot:50:g","Aloo Gobi Roti|potato:100:g;cauliflower:150:g;wheat flour:80:g",
 "Paneer Bhurji Roti|paneer:100:g;wheat flour:70:g;capsicum:50:g","Dal Makhani Rice|urad dal:60:g;butter:10:g;rice:70:g","Kadhi Rice|curd:150:g;besan:30:g;rice:70:g",
 "Pepper Chicken Roti|chicken:150:g;wheat flour:70:g;onion:60:g","Tandoori Fish Salad|fish:150:g;curd:30:g;cucumber:80:g","Keema Peas Roti|mutton:100:g;peas:60:g;wheat flour:70:g"]},
}
base = {
"Breakfast":["Fruit Oat Bowl|oats:60:g;banana:1:pcs;soy milk:200:ml","Avocado Toast|bread:2:pcs;avocado:1:pcs;tomato:50:g","Chia Pudding|chia seed:30:g;coconut milk:150:ml;mango:80:g",
 "Yogurt Parfait|yogurt:150:g;oats:40:g;banana:1:pcs","Cheese Sandwich|bread:2:pcs;cheese:40:g;tomato:50:g","Berry Smoothie|milk:250:ml;berries:100:g;oats:30:g",
 "Scrambled Eggs|egg:3:pcs;bread:1:pcs;spinach:40:g","Chicken Sandwich|bread:2:pcs;chicken:80:g;lettuce:30:g","Tuna Toast|bread:2:pcs;tuna:80:g;cucumber:40:g"],
"Lunch":["Chickpea Salad|chickpea:120:g;cucumber:80:g;olive oil:10:ml","Tofu Rice Bowl|tofu:120:g;rice:80:g;carrot:60:g","Lentil Soup|lentil:80:g;carrot:60:g;bread:2:pcs",
 "Cheese Veg Pasta|pasta:90:g;cheese:30:g;capsicum:80:g","Greek Salad Pita|feta cheese:60:g;cucumber:100:g;pita:1:pcs","Paneer Noodles|noodles:80:g;paneer:80:g;cabbage:80:g",
 "Chicken Rice Bowl|chicken:150:g;rice:80:g;broccoli:80:g","Tuna Pasta|tuna:100:g;pasta:90:g;tomato:80:g","Egg Fried Rice|egg:2:pcs;rice:90:g;peas:50:g"],
"Dinner":["Vegetable Stir Fry|broccoli:100:g;tofu:100:g;rice:60:g","Tomato Basil Pasta|pasta:80:g;tomato:150:g;olive oil:10:ml","Bean Vegetable Stew|beans:80:g;potato:100:g;carrot:60:g",
 "Mushroom Risotto|rice:80:g;mushroom:100:g;butter:10:g","Spinach Cheese Wrap|tortilla:1:pcs;spinach:80:g;cheese:40:g","Veg Cream Soup|cream:40:ml;carrot:100:g;bread:2:pcs",
 "Grilled Chicken Veg|chicken:180:g;broccoli:100:g;olive oil:10:ml","Baked Fish Potato|fish:150:g;potato:150:g;olive oil:8:ml","Prawn Noodles|prawn:120:g;noodles:70:g;cabbage:60:g"]}
D["Mediterranean"] = D["Asian"] = base
rows=[]
for c,meals in D.items():
    for meal,items in meals.items():
        for i,s in enumerate(items):
            name,ing=s.split("|")
            if c=="Asian": name="Asian-style "+name; ing+=";soy sauce:10:ml"
            if c=="Mediterranean": name="Mediterranean "+name; ing+=";lemon:1:pcs"
            kcal={"Breakfast":300,"Lunch":480,"Dinner":420}[meal]+(i%3)*50+(i//3)*20
            rows.append([f"R{len(rows)+1:03}",name,meal,["Vegan","Veg","Non-veg"][i//3],kcal,ing,10+(i*7+len(rows))%40,c])
pd.DataFrame(rows,columns="recipe_id recipe_name meal_type diet calories ingredients prep_minutes cuisine".split()).to_csv("data/recipes.csv",index=False)
