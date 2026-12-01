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
#rooms = -59924

#5
new_apartment = pd.DataFrame([{'area_m2' : 65, 'rooms' : 3, 'floor' : 2, 'year_built' : 1995, 'distance_center_km' : 1.8, 'balcony' : 1, 'monthly_fee_kr' : 3500, 'district_Luthagen' : 1, 'district_Sävja' : 0, 'district_Gottsunda' : 0, 'district_Eriksberg' : 0, 'district_Centrum' : 0}])
print(model.predict(new_apartment[X.columns]).round(3)) #3 296 615.25 = ~ 3 297 000 

#6
print(churn['churned'].value_counts())
#Count on '0': 834 (stayed)
#Count on '1': 166 (left/churned)

#7
from sklearn.linear_model import LogisticRegression

X = churn.drop(columns=['customer_id', 'churned'])
y = churn['churned']
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

log_reg = LogisticRegression(max_iter=1000)
log_reg.fit(X_train, y_train)

print(round(log_reg.score(X_test, y_test), 3)) #0.86

#8
print(log_reg.predict_proba(X_test[:5]).round(3)) #One inner bracket parenthesis shows the probabilities of [staying, leaving/churning]
print(log_reg.predict(X_test[:5]).round(3)) #The apparent threshold is > 0.5, and none of the predictions show a 1, so none of them indicate at any churning.

#9
from sklearn.tree import DecisionTreeClassifier

tree = DecisionTreeClassifier(max_depth=3, random_state=42)
tree.fit(X_train, y_train)
print(round(tree.score(X_test, y_test), 3)) #0.855
#Only slightly lower, but they are very close; if we'd round up one more decimal, it would look the same.

#10
from sklearn.tree import export_text

print(export_text(tree, feature_names=list(X.columns)))
#First column being asked for is 'days_since_last_order' (<= 185.50).

#From the available columns in churn, days_since_last_order makes more sense to look at first than orders_last_year, since it is a more comprehensive number.
#All other columns do not, like newsletter, support_tickets, feel typically non-prio, but rather as additional values.
#(Emphasis on 'feel') 

#11
#https://stackoverflow.com/questions/40758562/can-anyone-explain-me-standardscaler

from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

columns = churn[['orders_last_year', 'avg_order_value']]
scaler = StandardScaler()
scaled = scaler.fit_transform(columns)

kmeans = KMeans(n_clusters=3, n_init=10, random_state=42)
kmeans_prediction = kmeans.fit_predict(scaled)
churn['grouping'] = kmeans_prediction

print(churn.groupby('grouping')[['orders_last_year', 'avg_order_value', 'churned']].mean().round(3))
print(churn['grouping'].value_counts()) #527, 291 and 181 customers.
#Group 0: Fewer orders, most churned.
#Group 1: Many orders, fewest churned.
#Group 2: Pricy orders.

#12
from sklearn.neighbors import KNeighborsClassifier
for k in [1, 5, 15]:
    knn = KNeighborsClassifier(n_neighbors=k)
    knn.fit(X_train, y_train)
    print(f'For {k} amount of neighbors, the score is: {knn.score(X_test, y_test)}')
#1 neighbors: 0.745
#5 neighbors: 0.83
#15 neighbors: 0.83
#In this case, k is best on both 5 and 15 (as they have the same value).