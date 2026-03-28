import cv2
import mediapipe as mp
import numpy as np

mp_holistic = mp.solutions.holistic
holistic = mp_holistic.Holistic(
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

def extract(results):
    # Pose landmarks: Nose, L_Shoulder, R_Shoulder, L_Elbow, R_Elbow
    pose = np.zeros((5, 3))
    if results.pose_landmarks:
        pose_indices = [0, 11, 12, 13, 14]
        for i, idx in enumerate(pose_indices):
            lm = results.pose_landmarks.landmark[idx]
            pose[i] = [lm.x, lm.y, lm.z]

    # Left hand
    lh = np.zeros((21, 3))
    if results.left_hand_landmarks:
        for i, lm in enumerate(results.left_hand_landmarks.landmark):
            lh[i] = [lm.x, lm.y, lm.z]

    # Right hand
    rh = np.zeros((21, 3))
    if results.right_hand_landmarks:
        for i, lm in enumerate(results.right_hand_landmarks.landmark):
            rh[i] = [lm.x, lm.y, lm.z]

    # Stack into (47, 3)
    return np.vstack([pose, lh, rh])

def process_frame(frame):
    img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = holistic.process(img_rgb)
    results = extract(results)
    return results