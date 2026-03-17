import numpy as np

def extract_raw_landmarks(results, POSE_INDICES, LIPS, LEFT_EYEBROW, RIGHT_EYEBROW):
    frame_data = np.zeros((79, 4), dtype=np.float32)
    idx = 0

    # -------- POSE (5) --------
    if results.pose_landmarks:
        for p_idx in POSE_INDICES:
            lm = results.pose_landmarks.landmark[p_idx]
            frame_data[idx] = [lm.x, lm.y, lm.z, lm.visibility]
            idx += 1
    else:
        idx += 5

    # -------- LEFT HAND (21) --------
    if results.left_hand_landmarks:
        for lm in results.left_hand_landmarks.landmark:
            frame_data[idx] = [lm.x, lm.y, lm.z, 1.0]
            idx += 1
    else:
        idx += 21

    # -------- RIGHT HAND (21) --------
    if results.right_hand_landmarks:
        for lm in results.right_hand_landmarks.landmark:
            frame_data[idx] = [lm.x, lm.y, lm.z, 1.0]
            idx += 1
    else:
        idx += 21

    # -------- FACE (Lips + Eyebrows) --------
    if results.face_landmarks:
        face = results.face_landmarks.landmark
        # Lips (22) + Eyebrows (10)
        for i in (LIPS + LEFT_EYEBROW + RIGHT_EYEBROW):
            lm = face[i]
            frame_data[idx] = [lm.x, lm.y, lm.z, 1.0]
            idx += 1
    else:
        idx += 32

    return frame_data