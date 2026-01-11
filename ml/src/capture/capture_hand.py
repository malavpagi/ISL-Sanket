import cv2
import mediapipe as mp
import numpy as np
import os
import time

SIGN_NAME = "emergency"        # Current sign
NUM_SAMPLES = 10           # Number of samples
FRAMES_PER_SAMPLE = 50     # Number of frames per sample to track (50 or 100)


SAVE_DIR = f"ml/data/raw/person_002(harsh)/{SIGN_NAME}"      # Save path 
os.makedirs(SAVE_DIR, exist_ok=True)


#Function to Downsampling
######################################################
def downsample(sequence):
    idx = np.linspace(0, len(sequence) - 1, 50).astype(int)
    return [sequence[i] for i in idx]
######################################################


# Function to normalize Landmarks
######################################################
def normalize_hand(one_hand_landmarks):
    wrist = one_hand_landmarks.landmark[0]  # wrist MCP
    ref = one_hand_landmarks.landmark[9]    # middle finger MCP
    scale = np.sqrt(
        (ref.x - wrist.x)**2 + 
        (ref.y - wrist.y)**2 +
        (ref.z - wrist.z)**2  
    ) + 1e-6
    normalized = []

    for lm in one_hand_landmarks.landmark:
        normalized.extend([ (lm.x - wrist.x) / scale , (lm.y - wrist.y) / scale , (lm.z - wrist.z) / scale ])

    return normalized
######################################################


mp_draw = mp.solutions.drawing_utils    # visualization of landmarks

# Hand detection system configurations (Mediapipe)
mp_hands = mp.solutions.hands 
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=2,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)


# OpenCV Video capture
cap = cv2.VideoCapture(0)
cv2.namedWindow("ISL", cv2.WINDOW_NORMAL)

sample_count = 0      # Sample counter 

print("Press 's' to start recording, 'q' to quit")

# Loop for {NUM_SAMPLES} samples
while cap.isOpened() and sample_count < NUM_SAMPLES:
    ret, frame = cap.read()
    if not ret:
        break
    
    frame = cv2.flip(frame, 1)
    cv2.imshow("ISL", frame)
    key = cv2.waitKey(1)

    if key == ord('s'):
        sequence = []
        print(f"Recording sample {sample_count + 1}")
        
        
        # 3 SECOND TIMER 
        start = time.time()
        while time.time() - start < 3:
            ret, frame = cap.read()
            frame = cv2.flip(frame, 1)

            cv2.putText(
                frame,
                "START IN 3s",
                (50, 80),
                cv2.FONT_HERSHEY_SIMPLEX,
                1.5,
                (0, 0, 255),
                3
            )

            cv2.imshow("ISL", frame)
            cv2.waitKey(1)


        # Loop for Collecting frames for sample
        while len(sequence) < FRAMES_PER_SAMPLE:
            ret, frame = cap.read()
            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            result = hands.process(rgb)

            frame_landmarks = []
            if result.multi_hand_landmarks and result.multi_handedness:
                hands_data = {"Left": None, "Right": None}

                for idx, hand_landmarks in enumerate(result.multi_hand_landmarks):
                    mp_draw.draw_landmarks(
                        frame, # we have to show image throught opencv so we use opencv's image so , we use oencv's image
                        hand_landmarks,
                        mp_hands.HAND_CONNECTIONS  # predefined list of landmark pair to connect points
                    )
                    label = result.multi_handedness[idx].classification[0].label
                    hands_data[label] = normalize_hand(hand_landmarks)

                for side in ["Left", "Right"]:
                    if hands_data[side]:
                        frame_landmarks.extend(hands_data[side])
                    else:
                        frame_landmarks.extend([0.0] * 63)
            else:
                frame_landmarks.extend([0.0] * 126)
    
            sequence.append(frame_landmarks)

            frame = cv2.resize(frame, (960, 720))
            cv2.imshow("ISL", frame)
            cv2.waitKey(1)
            
        if len(sequence)==100:
            print("Downsampling happenning...")
            sequence = downsample(sequence) #Downsampling to 50
        
        if len(sequence)==50:
            print("sample has 50 frames.")
        else:
            print("Warning :- Sample has more then 50 frames.")
            
        while(True):
            key = cv2.waitKey(1)
            if(key==ord('m')):
                # Saving 50 frames in .npy file 
                np.save(
                    f"{SAVE_DIR}/sample_{sample_count:03d}.npy",
                    np.array(sequence)
                )
                sample_count += 1
                print("Data Stored...") 
                break
            elif(key==ord('r')):
                print("Sample has been RESET.")
                break
            # print("loop running.")

    elif key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
