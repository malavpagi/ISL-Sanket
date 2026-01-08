# =========================
# STEP 1: IMPORT LIBRARIES
# =========================

import os
import random
import numpy as np

from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
from tensorflow.keras.utils import to_categorical
from tensorflow.keras.callbacks import EarlyStopping

from sklearn.metrics import accuracy_score, confusion_matrix


# =========================
# STEP 2: FIX RANDOMNESS
# =========================

random.seed(42)
np.random.seed(42)


# =========================
# STEP 3: CONSTANTS
# =========================

DATASET_PATH = "ml/data/processed"
NUM_SIGNS = 60


# =========================
# STEP 4: SPLIT BY PERSON
# =========================

people = sorted(os.listdir(DATASET_PATH))
random.shuffle(people)

train_people = people[:7]
val_people   = people[7:9]
test_people  = people[9:]

print("TRAIN PEOPLE:", train_people)
print("VAL PEOPLE:", val_people)
print("TEST PEOPLE:", test_people)


# =========================
# STEP 5: LOAD DATA FUNCTION
# =========================

def load_data(people_list):
    X = []
    y = []

    for person in people_list:
        person_path = os.path.join(DATASET_PATH, person)

        for sign_id in range(NUM_SIGNS):
            sign_path = os.path.join(person_path, f"sign_{sign_id:02d}")

            for file in os.listdir(sign_path):
                sequence = np.load(os.path.join(sign_path, file))
                X.append(sequence)
                y.append(sign_id)

    return np.array(X), np.array(y)


# =========================
# STEP 6: LOAD DATASETS
# =========================

X_train, y_train = load_data(train_people)
X_val,   y_val   = load_data(val_people)
X_test,  y_test  = load_data(test_people)

print("Train shape:", X_train.shape)
print("Val shape:", X_val.shape)
print("Test shape:", X_test.shape)


# =========================
# STEP 7: ONE-HOT ENCODE LABELS
# =========================

y_train = to_categorical(y_train, NUM_SIGNS)
y_val   = to_categorical(y_val, NUM_SIGNS)
y_test  = to_categorical(y_test, NUM_SIGNS)


# =========================
# STEP 8: BUILD LSTM MODEL
# =========================

model = Sequential()

model.add(LSTM(
    128,
    return_sequences=True,
    input_shape=(X_train.shape[1], X_train.shape[2])
))

model.add(LSTM(64))
model.add(Dropout(0.3))

model.add(Dense(NUM_SIGNS, activation="softmax"))


# =========================
# STEP 9: COMPILE MODEL
# =========================

model.compile(
    optimizer="adam",
    loss="categorical_crossentropy",
    metrics=["accuracy"]
)

# model.summary()


# =========================
# STEP 10: EARLY STOPPING
# =========================

early_stop = EarlyStopping(
    monitor="val_loss",
    patience=10,
    restore_best_weights=True
)


# =========================
# STEP 11: TRAIN MODEL
# =========================

history = model.fit(
    X_train, y_train,
    validation_data=(X_val, y_val),
    epochs=100,
    batch_size=32,
    callbacks=[early_stop]
)


# =========================
# STEP 12: FINAL TEST (ONCE)
# =========================

test_loss, test_acc = model.evaluate(X_test, y_test, verbose=0)
print("\nFINAL TEST ACCURACY:", test_acc)


# =========================
# STEP 13: CONFUSION MATRIX
# =========================

y_true = np.argmax(y_test, axis=1)
y_pred = np.argmax(model.predict(X_test), axis=1)

cm = confusion_matrix(y_true, y_pred)
print("\nCONFUSION MATRIX:\n", cm)
