#Header stuff
from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split

DATA = Path(__file__).parent
apartments = pd.read_csv(DATA / "apartments.csv")
churn = pd.read_csv(DATA / "churn.csv")

#1
y = apartments['price_kr']
X = pd.get_dummies(apartments.drop(columns='price_kr'), dtype=int)
print(list(X.columns)) #The 'district' column is now indeed split into 5 columns, with the pattern of "district_Name"

#2
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
print(f'Length of training data: {len(X_train)}, and of test data: {len(X_test)}') #320 rows on X_train, 80 rows on X_test

#3
from sklearn.linear_model import LinearRegression
model = LinearRegression()
model.fit(X_train, y_train)

print(round(model.score(X_test, y_test), 3)) #0.932

#4
print(pd.Series(model.coef_, index=X.columns))
#Like the expected answers expect (lol), there is indeed the values we'd want to see.
#balcony = 146376
#distance_center_km = -108987
#rooms = -59924 (negative).

#5


#6


#7


#8


#9


#10


#11


#12

