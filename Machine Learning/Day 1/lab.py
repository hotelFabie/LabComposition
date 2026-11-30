#Header stuffs
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

DATA = Path(__file__).parent
apartments = pd.read_csv(DATA / "apartments.csv")

#Non-provided header. Added to suppress the default scientific notation of float numbers. 
#https://stackoverflow.com/questions/21137150/format-suppress-scientific-notation-from-pandas-aggregation-results
pd.options.display.float_format = '{:.2f}'.format

#1
#- Install libraries in the terminal: skikitlearn, pandas, matplotlib [DONE]
#- File name is lab.py. [DONE] 
import sklearn

print(sklearn.__version__) #1.9.1
print(pd.__version__) #3.0.5

#2
print(apartments.head(5)) #Gottsunda 1973, Sävja 1970, Gottsunda 1947, Luthagen 1996, Luthagen 1963
print(apartments.shape) #400, 9

#3
print(apartments.describe())

#Cheapest: 450.000
#Most expensive: 5.460.000
#Average: 3.061.000

#4
print(apartments.groupby('district')['price_kr'].mean().sort_values(ascending=False))

#Highest average price: Centrum, about 3 410 000 kr
#Lowest average price: Sävja, about 2 719 000 kr

#5
#The label is the 'price_kr'. A label is what we want to predict, and the first sentence in the question says
#that this is what we want to predict.

#Three columns that could be used as features: 
#1. 'area_m2' : In a real life scenario, usually the area is of interest because it says how much space you get based for the given price.
#2. 'balcony' : A potential balcony can cause the price to increase; considerably a factor that increases quality of life.
#3. 'distance_center_km' : The closer you are to everything, the higher the price often is. 

#price_kr is a regression. We know the price is a price, there is no questioning about it. 
#We are not looking for a case where something can or can't be something in order to classify it.
#Again, the price is the price, it is a number and not a category/classification.

#6
#Determine if each case is supervised or unsupervised.
#Determine if it is regression or classification if it is supervised.

#a) Tomorrow's temperature: 
# Supervised (Trained on earlier data to predict). Regression (It is a number).

#b) Sort emails into spam / not spam: 
# Supervised (Based off of earlier mails). Classification (Insert into a spam category).

#c) Find groups of similar customers w.o. any labels: 
# Unsupervised (No labels = Not having a cheat sheet answer at disposal).

#d) Guess how many minutes a delivery will take:
# Supervised (Has earlier entries as an answer key). Regression (Looking for a number).

#e) Decide if a photo shows a cat or a dog:
# Supervised (Has been trained on data giving indicators for traits or patterns that cats and dogs have). 
# Classification (Group into one of two possible options). 

#f) Find unusual bank transactions without knowing which ones are fraud:
# Unsupervised (Not knowing what is correct or not; finds patterns by itself).

#7
'''
x = apartments['area_m2']
y = apartments['price_kr']
plt.scatter(x, y)

plt.xlabel('area per square meter')
plt.ylabel('price (in swedish crowns / kr)')

plt.show()
#I see a somewhat linear lump/cloud going from the bottom left and towards the top right.
#The trend shows that generally, the price is higher the bigger the area.
#Not a 100% linear spread. A bit more spread out by the smaller and bigger values.
'''

#8
from sklearn.linear_model import LinearRegression

X = apartments[['area_m2']]
y = apartments['price_kr']

model = LinearRegression()
model.fit(X, y)

print(f'Coefficient: {model.coef_}') #~38172
print(f'Intercept: {model.intercept_}') #~494 000

#The coefficient means how many Swedish crowns (kr) are added per square meter (area_m2).
#Since the value we use as base is the intercept (494 000), the coefficient times amount of square meter is what is added
#to the intercept to get a complete price value. So, it is an increase of about 38172 kr / m^2.

#9
#I had this first, and it passed, but it warned about feature names not being included.
# import numpy as np
# X_new = np.array([[70]])

#Since we could use a DataFrame for the previous X variable, and DataFrame showing that a dictionary could be passed, this seemed
#to do the trick.
X_new = pd.DataFrame({'area_m2' : [70]})

print(f'Task 9 prediction: {model.predict(X_new).round(1)}') #~3 166 355

#10
#Predict the price of three apaartments in one call.
X_task_10 = pd.DataFrame({'area_m2' : [30, 70, 120]})

predictions = model.predict(X_task_10)

print(f'Task 10 prediction: {predictions}')
#~1 639 000, ~3 166 000, ~5 075 000

coef_growth_1 = (predictions[1] - predictions[0]) / model.coef_
coef_growth_2 = (predictions[2] - predictions[1]) / model.coef_
print(f'Growth between predictions for 30m^2 and 70m^2: {coef_growth_1} * coef') #Exactly 40 
print(f'Growth between predictions for 70m^2 and 120m^2: {coef_growth_2} * coef') #Exactly 50
#The precision should indicate that, yes, the difference matches with the coefficient.

#11
X = apartments[['area_m2', 'distance_center_km']]
y = apartments['price_kr']

model_task_11 = LinearRegression()
model_task_11.fit(X, y)

X_new_1 = pd.DataFrame({'area_m2' : [70], 'distance_center_km' : [1]})
X_new_2 = pd.DataFrame({'area_m2' : [70], 'distance_center_km' : [8]})

prediction_1 = model_task_11.predict(X_new_1)
prediction_2 = model_task_11.predict(X_new_2)

print(f'Price at 1 km distance from center: {prediction_1[0]}, and at 8 km distance: {prediction_2[0]}') #3 503 000 and #2 714 000
print(f'Price difference: {(prediction_1[0] - prediction_2[0]).round(1)}') #~789 000 kr cheaper 8 km away from the center, compared to 1 km away from the center.