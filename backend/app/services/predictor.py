import numpy as np
from keras.models import Sequential
from keras.layers import LSTM, Dropout, Dense

# 1. LOAD MODEL WEIGHTS ONCE ON STARTUP
# Option A:
# model = tf.keras.models.load_model("path/to/your/model.h5")

# Option B:
model = Sequential()
model.add(LSTM(128, return_sequences=True, input_shape=(50, 225)))
model.add(Dropout(0.5))
model.add(LSTM(64))
model.add(Dropout(0.5))
model.add(Dense(64, activation='relu'))
model.add(Dense(30, activation='softmax'))

model.load_weights("C:/Users/malav/My_Storage/Projects/ISL/backend/app/models/model_z4.weights.h5")

model.compile(
    optimizer='adam',
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

def predict(sequence):
    sequence_input = np.expand_dims(sequence, axis=0)
    
    prediction_array = model.predict(sequence_input, verbose=0)[0]
    
    return prediction_array