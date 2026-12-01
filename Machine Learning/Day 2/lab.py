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


#3


#4


#5


#6


#7


#8


#9


#10


#11


#12

