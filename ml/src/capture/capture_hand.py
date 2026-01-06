import cv2
import mediapipe as mp
import numpy as np
import os

SIGN_NAME = "hello"        # change per sign
NUM_SAMPLES = 10
FRAMES_PER_SAMPLE = 50

SAVE_DIR = f"ml/data/raw/{SIGN_NAME}"
os.makedirs(SAVE_DIR, exist_ok=True)

######################################################
def normalize_hand(one_hand_landmarks):
    wrist = one_hand_landmarks.landmark[0]
    normalized = []

    for lm in one_hand_landmarks.landmark:
        normalized.extend([ lm.x - wrist.x, lm.y - wrist.y, lm.z - wrist.z ])

    return normalized
######################################################

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=2,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

cap = cv2.VideoCapture(0)
cv2.namedWindow("ISL", cv2.WINDOW_NORMAL)

sample_count = 0

print("Press 's' to start recording, 'q' to quit")

while cap.isOpened() and sample_count < NUM_SAMPLES:
    ret, frame = cap.read()
    if not ret:
        break

    cv2.imshow("ISL", frame)
    key = cv2.waitKey(1)

    if key == ord('s'):
        sequence = []
        print(f"Recording sample {sample_count + 1}")

        while len(sequence) < FRAMES_PER_SAMPLE:
            ret, frame = cap.read()
            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            result = hands.process(rgb)

            frame_landmarks = []
            if result.multi_hand_landmarks:
                for one_hand_landmarks in result.multi_hand_landmarks:
                    frame_landmarks.extend(normalize_hand(one_hand_landmarks))
                    
                if len(result.multi_hand_landmarks) == 1:
                    frame_landmarks.extend([0.0] * 63)
            else:
                frame_landmarks.extend([0.0] * 126)
            
            sequence.append(frame_landmarks)

            frame = cv2.resize(frame, (960, 720))
            cv2.imshow("ISL", frame)
            cv2.waitKey(1)

        np.save(
            f"{SAVE_DIR}/sample_{sample_count:03d}.npy",
            np.array(sequence)
        )
        sample_count += 1

    elif key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
