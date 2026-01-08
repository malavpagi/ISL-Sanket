import os
import numpy as np
from sklearn.model_selection import train_test_split
from tensorflow.keras.utils import to_categorical

SIGNS = ["hello", "thanks"]
DATA_ROOT = "ml/data/processed"

X = []
y = []

label_map = {sign: idx for idx, sign in enumerate(SIGNS)}

for sign in SIGNS:
    sign_dir = os.path.join(DATA_ROOT, sign)
    for f in os.listdir(sign_dir):
        seq = np.load(os.path.join(sign_dir, f))
        X.append(seq)
        y.append(label_map[sign])

X = np.array(X)
y = np.array(y)

print(X.shape, y.shape)
