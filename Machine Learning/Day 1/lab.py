#Header stuffs
from pathlib import Path
import pandas as pd
import matplotlib as plt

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


#6


#7


#8


#9


#10


#11

