import numpy as np
import tensorflow as tf

model = tf.keras.models.load_model("models/isl_model_with_batch_size_4_unit_45 (1).keras")

def predict(sequence):
    sequence = np.expand_dims(sequence, axis=0)
    return model.predict(sequence, verbose=0)[0]