#Header stuffs
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split

DATA = Path(__file__).parent
digits = load_digits()
churn = pd.read_csv(DATA / "churn.csv")

#1
print(f'shape: {digits.data.shape}, {digits.target[:10]}')
#shape: (1797, 64)
#targets: [0 1 2 3 4 5 6 7 8 9]

# plt.imshow(digits.images[0], cmap='Greys')
# plt.show() 
#shows an 8x8 image of what looks like a 0.

#2
X = digits.data
y = digits.target

from sklearn.linear_model import LogisticRegression

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
log_reg = LogisticRegression(max_iter=5000)
log_reg.fit(X_train, y_train)

print(round(log_reg.score(X_test, y_test), 3))
#0.958

#3
from sklearn.neural_network import MLPClassifier

X /= 16
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

mlp = MLPClassifier(hidden_layer_sizes=(50,), max_iter=1000, random_state=42)
mlp.fit(X_train, y_train)

print(round(mlp.score(X_test, y_test), 3))
#0.983

#4
from sklearn.metrics import confusion_matrix
y_pred = mlp.predict(X_test)

cmx = confusion_matrix(y_test, y_pred)
print(cmx)
#diagonal in the middle is where the number matches with itself.
#the highest confusion aside from these is 4 where the row is 8 and the column is 1, and the second highest is where row 8 is confused for column 9. 

#5
# sizes = [(5,), (20,), (100,), (100,50)]

# for size in sizes:
#     size_mlp = MLPClassifier(hidden_layer_sizes=size, max_iter=1000, random_state=42)
#     size_mlp.fit(X_train, y_train)

#     print(f'size {size}: {round(size_mlp.score(X_test, y_test), 3)}')

#(5,): 0.928 (with ConvergenceWarning), (20,): 0.928, (100,): 0.928, (100,50): 0.928

#6
# plt.plot(mlp.loss_curve_)
# plt.xlabel('epoch')
# plt.ylabel('loss')
# plt.show()

#appearance: a great steep until about halfway through (the epochs), where the decrease is barely visible.

# print(f'no. epochs: {mlp.n_iter_}') #was 353 when i ran through this

#7
import numpy as np

#indexing is still important because it is a one-dimensional array
network_errors = np.where(y_pred != y_test)[0]

print(y_pred[network_errors[0]], y_test[network_errors[0]])

#8
from sklearn.metrics import recall_score

X = churn.drop(columns=['customer_id', 'churned'])
y = churn['churned']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

#before scaling
mlp_task_8 = MLPClassifier(hidden_layer_sizes=(20,), max_iter=1000, random_state=42)
mlp_task_8.fit(X_train, y_train)

y_pred = mlp_task_8.predict(X_test)

print(f'accuracy: {round(mlp_task_8.score(X_test, y_test), 3)}')
print(f'recall: {round(recall_score(y_test, y_pred), 3)}')
#0.85
#0.121

#after scaling
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

pipe = make_pipeline(StandardScaler(), MLPClassifier(hidden_layer_sizes=(20,), max_iter=1000, random_state=42))
pipe.fit(X_train, y_train)

y_pred = pipe.predict(X_test)
print(f'accuracy: {round(pipe.score(X_test, y_test), 3)}')
print(f'recall: {round(recall_score(y_test, y_pred), 3)}')
#0.85
#0.242

#9
print(churn.shape)

#logistic regression > neural network, in this case.
#1. churn is easily categorized, as it is a binary scenario: you churn/leave or you don't. 
#2. a risk with a neural network is that we're overfitting (since we have only 1000 entries), and making a more expensive process than necessary. 

#10
from sklearn.neural_network import MLPRegressor
from sklearn.metrics import r2_score
from sklearn.compose import TransformedTargetRegressor

apartments = pd.read_csv(DATA / "apartments.csv")

y = apartments['price_kr']
X = pd.get_dummies(apartments.drop(columns='price_kr'), dtype=int)

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

#MLPRegressor
mlp_pipe = make_pipeline(StandardScaler(), MLPRegressor(hidden_layer_sizes=(50,50), max_iter=5000, random_state=42))

tt = TransformedTargetRegressor(regressor=mlp_pipe, transformer=StandardScaler())

tt.fit(X_train, y_train)

y_pred = tt.predict(X_test)

print(r2_score(y_test, y_pred)) #~0.91

#LinearRegression
from sklearn.linear_model import LinearRegression

lin_reg = LinearRegression()
lin_reg.fit(X_train, y_train)

y_pred = lin_reg.predict(X_test)

print(r2_score(y_test, y_pred)) #~0.93

#Not a huge difference, but a better result regardless for the linear regression.