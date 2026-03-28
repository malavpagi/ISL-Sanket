import numpy as np

# -------------------------------
# 1. Gentle Weighted Smoothing (SAFE)
# -------------------------------
def smooth_sequence_safe(seq, alpha=0.9):
    """
    Input:  (frames, 47, 3)
    Output: (frames, 47, 3)
    """

    seq = np.array(seq, dtype=np.float32)
    seq_smooth = seq.copy()

    for i in range(1, len(seq)):
        # valid landmarks (not near zero)
        valid_mask = ~(np.all(np.abs(seq[i]) < 1e-6, axis=1))

        seq_smooth[i, valid_mask] = (
            alpha * seq[i, valid_mask] +
            (1 - alpha) * seq_smooth[i-1, valid_mask]
        )

    return seq_smooth


# -------------------------------
# 2. Spike Filtering (SAFE)
# -------------------------------
def remove_spikes(seq, threshold=0.05):
    """
    Input:  (frames, 47, 3)
    Output: (frames, 47, 3)
    """

    seq = np.array(seq, dtype=np.float32)
    seq_filtered = seq.copy()

    for i in range(1, len(seq)):
        diff = np.linalg.norm(seq_filtered[i] - seq_filtered[i-1], axis=1)

        # ignore missing landmarks
        valid_mask = ~(np.all(np.abs(seq_filtered[i]) < 1e-6, axis=1))

        mask = (diff > threshold) & valid_mask

        seq_filtered[i, mask] = (
            seq_filtered[i, mask] + seq_filtered[i-1, mask]
        ) / 2.0

    return seq_filtered


# -------------------------------
# 3. FULL PREPROCESS FUNCTION (REAL-TIME READY)
# -------------------------------
def jit_remove(seq):
    """
    Input:  (frames, 47, 3)
    Output: (frames, 47, 3)
    """

    # =========================
    # ✅ SAFETY CHECK
    # =========================
    seq = np.array(seq, dtype=np.float32)

    if seq.ndim != 3 or seq.shape[1:] != (47, 3):
        raise ValueError(f"Expected shape (N,47,3), got {seq.shape}")

    # =========================
    # 🔥 ADVANCED JITTER REMOVAL
    # =========================
    seq = smooth_sequence_safe(seq, alpha=0.9)
    seq = remove_spikes(seq, threshold=0.05)

    return seq