import numpy as np

# ---------------- DOWNSAMPLING FUNCTION ----------------
def downsample(sequence, TARGET_FRAME_LEN):
    idx = np.linspace(0, len(sequence) - 1, TARGET_FRAME_LEN).astype(int)
    return [sequence[i] for i in idx]