#Header stuffs
from pathlib import Path
import pandas as pd
import matplotlib as plt

DATA = Path(__file__).parent
apartments = pd.read_csv(DATA / "apartments.csv")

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
#Suppressing scientific notation (e +/- n) with the given formatting in the lambda.
#https://stackoverflow.com/questions/40347689/dataframe-describe-suppress-scientific-notation
print(apartments.describe().apply(lambda x: x.apply('{0:.2f}'.format)))

#Cheapest: 450.000
#Most expensive: 5.460.000
#Average: 3.061.000

#4


#5


#6


#7


#8


#9


#10


#11

