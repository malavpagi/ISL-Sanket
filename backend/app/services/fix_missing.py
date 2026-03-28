import numpy as np

def fix_missing(seq):
    """
    Input:  (frames, 47, 3)
    Output: (frames, 47, 3)
    """

    # =========================
    # ✅ SAFETY CHECKS
    # =========================
    seq = np.array(seq, dtype=np.float32)

    if seq.ndim != 3 or seq.shape[1:] != (47, 3):
        raise ValueError(f"Expected shape (N,47,3), got {seq.shape}")

    frames, landmarks, _ = seq.shape
    seq = seq.copy()

    # =========================
    # 🔥 ADVANCED MISSING FIX
    # =========================
    for l in range(landmarks):

        # ✅ Skip completely missing landmark (e.g., unused hand)
        if np.all(np.abs(seq[:, l, :]) < 1e-6):
            continue

        i = 0
        while i < frames:

            # Detect missing
            if (np.abs(seq[i, l, :]) < 1e-6).all():
                start = i

                # Find gap
                while i < frames and (np.abs(seq[i, l, :]) < 1e-6).all():
                    i += 1

                end = i
                gap = end - start

                prev = seq[start - 1, l, :] if start > 0 else None
                next_ = seq[end, l, :] if end < frames else None

                # -------------------------
                # Large gap → skip
                # -------------------------
                if gap > 4:
                    i = end
                    continue

                # -------------------------
                # Fill gap
                # -------------------------
                for j in range(gap):
                    idx = start + j

                    # Small gap → interpolation
                    if gap <= 2 and prev is not None and next_ is not None:
                        alpha = (j + 1) / (gap + 1)
                        seq[idx, l, :] = (1 - alpha) * prev + alpha * next_

                    # Medium gap → hybrid
                    elif gap in [3, 4] and prev is not None and next_ is not None:
                        if j < 2:
                            alpha = (j + 1) / (gap + 1)
                            seq[idx, l, :] = (1 - alpha) * prev + alpha * next_
                        else:
                            seq[idx, l, :] = next_

                    # Only prev available
                    elif prev is not None:
                        seq[idx, l, :] = prev

                    # Only next available
                    elif next_ is not None:
                        seq[idx, l, :] = next_

                    # Edge case fallback
                    else:
                        seq[idx, l, :] = 0

            else:
                i += 1

    return seq