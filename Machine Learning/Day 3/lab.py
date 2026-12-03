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


#5


#6


#7


#8


#9


#10

