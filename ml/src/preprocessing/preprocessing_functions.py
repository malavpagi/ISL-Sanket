import numpy as np

def temporal_smooth(sequence, window=5):
    smoothed = np.zeros_like(sequence)

    for t in range(sequence.shape[0]):
        start = max(0, t - window // 2)
        end = min(sequence.shape[0], t + window // 2 + 1)
        smoothed[t] = np.mean(sequence[start:end], axis=0)

    return smoothed

def compute_mean_std(sequences):
    all_data = np.concatenate(sequences, axis=0)
    mean = all_data.mean(axis=0)
    std = all_data.std(axis=0) + 1e-6
    return mean, std


def standardize(sequence, mean, std):
    return (sequence - mean) / std
