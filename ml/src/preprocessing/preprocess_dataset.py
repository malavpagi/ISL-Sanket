import os
import numpy as np
from preprocessing_functions import temporal_smooth, compute_mean_std, standardize

RAW_DIR = "ml/data/raw/hello"
OUT_DIR = "ml/data/processed/hello"

os.makedirs(OUT_DIR, exist_ok=True)

sequences = []
files = sorted(os.listdir(RAW_DIR))

# Load all
for f in files:
    seq = np.load(os.path.join(RAW_DIR, f))
    seq = temporal_smooth(seq)
    sequences.append(seq)

# Compute dataset stats
mean, std = compute_mean_std(sequences)

np.save("ml/data/processed/mean.npy", mean)
np.save("ml/data/processed/std.npy", std)

# Apply standardization
for f, seq in zip(files, sequences):
    seq = standardize(seq, mean, std)
    np.save(os.path.join(OUT_DIR, f), seq)
