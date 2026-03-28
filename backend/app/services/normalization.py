import numpy as np

# =========================
# ✅ INDICES
# =========================
NOSE = 0
LEFT_SHOULDER = 1
RIGHT_SHOULDER = 2
LEFT_ELBOW = 3
RIGHT_ELBOW = 4

LEFT_HAND_START = 5
LEFT_HAND_END = 26

RIGHT_HAND_START = 26
RIGHT_HAND_END = 47


# =========================
# 1. NORMALIZATION (SAFE)
# =========================
def normalize_sequence(seq):
    seq = seq.copy()

    left_shoulder = seq[:, LEFT_SHOULDER, :]
    right_shoulder = seq[:, RIGHT_SHOULDER, :]

    chest = (left_shoulder + right_shoulder) / 2
    seq = seq - chest[:, None, :]

    shoulder_dist = np.linalg.norm(left_shoulder - right_shoulder, axis=1)

    valid_mask = shoulder_dist > 1e-6
    shoulder_dist[~valid_mask] = 1

    seq = seq / shoulder_dist[:, None, None]

    return seq


# =========================
# 2. SHOULDER ALIGNMENT (SAFE)
# =========================
def align_shoulders(seq):
    seq = seq.copy()

    left = seq[:, LEFT_SHOULDER, :2]
    right = seq[:, RIGHT_SHOULDER, :2]

    dx = right[:, 0] - left[:, 0]
    dy = right[:, 1] - left[:, 1]

    valid_mask = (np.linalg.norm(right - left, axis=1) > 1e-6)

    angles = np.zeros(len(seq))
    angles[valid_mask] = np.arctan2(dy[valid_mask], dx[valid_mask])

    for i in range(len(seq)):
        angle = -angles[i]

        cos_val = np.cos(angle)
        sin_val = np.sin(angle)

        x = seq[i, :, 0]
        y = seq[i, :, 1]

        seq[i, :, 0] = x * cos_val - y * sin_val
        seq[i, :, 1] = x * sin_val + y * cos_val

    return seq


# =========================
# 3. HAND EXIST CHECK (SAFE)
# =========================
def hand_exists(hand_frame):
    return not np.all(np.abs(hand_frame) < 1e-6)


# =========================
# 4. DISTANCE FEATURES (SAFE)
# =========================
def compute_distances(seq):
    frames = seq.shape[0]

    left_shoulder = seq[:, LEFT_SHOULDER, :]
    right_shoulder = seq[:, RIGHT_SHOULDER, :]
    chest = (left_shoulder + right_shoulder) / 2
    nose = seq[:, NOSE, :]

    left_hand = seq[:, LEFT_HAND_START:LEFT_HAND_END, :]
    right_hand = seq[:, RIGHT_HAND_START:RIGHT_HAND_END, :]

    lh_chest = np.zeros((frames, 21))
    lh_nose = np.zeros((frames, 21))
    rh_chest = np.zeros((frames, 21))
    rh_nose = np.zeros((frames, 21))

    for i in range(frames):

        if np.all(np.abs(chest[i]) < 1e-6):
            continue

        if hand_exists(left_hand[i]):
            lh_chest[i] = np.linalg.norm(left_hand[i] - chest[i], axis=1)
            lh_nose[i] = np.linalg.norm(left_hand[i] - nose[i], axis=1)

        if hand_exists(right_hand[i]):
            rh_chest[i] = np.linalg.norm(right_hand[i] - chest[i], axis=1)
            rh_nose[i] = np.linalg.norm(right_hand[i] - nose[i], axis=1)

    distances = np.concatenate(
        [lh_chest, lh_nose, rh_chest, rh_nose], axis=1
    )

    return distances


# =========================
# 🔥 FINAL REAL-TIME FUNCTION
# =========================
def normalize_main(seq):
    """
    Input:  (frames, 47, 3)
    Output: (frames, 225)
    """

    # =========================
    # ✅ SAFETY CHECK
    # =========================
    seq = np.array(seq, dtype=np.float32)

    if seq.ndim != 3 or seq.shape[1:] != (47, 3):
        raise ValueError(f"Expected shape (N,47,3), got {seq.shape}")

    frames = seq.shape[0]

    # =========================
    # 🔥 ORIGINAL ADVANCED LOGIC (UNCHANGED)
    # =========================
    seq = normalize_sequence(seq)
    seq = align_shoulders(seq)

    coords = seq.reshape(frames, -1)      # (frames, 141)
    distances = compute_distances(seq)    # (frames, 84)

    final = np.concatenate([coords, distances], axis=1)  # (frames, 225)

    # =========================
    # ✅ FINAL SAFETY CHECK
    # =========================
    if final.shape[1] != 225:
        raise ValueError(f"Expected 225 features, got {final.shape}")

    return final.astype(np.float32)