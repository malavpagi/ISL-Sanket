import cv2
import mediapipe as mp
import numpy as np
import os

from downsample import downsample
from timeSetter import timeSetter
from landmark_extractor import extract_raw_landmarks
from landmarks_visualization import landmarks_visualization

# ---------------- CONFIG ----------------
SIGN_NAME = input("Enter the current sign name: ").lower()
NUM_SAMPLES = 10
FRAMES_PER_SAMPLE = 50  #<<             do all the changes here.
TARGET_FRAME_LEN = 50   #<<             It will never change.
SAVE_DIR = f"C:/Users/malav/My_Storage/Projects/ISL/ml/data/raw/person_000(malav)/{SIGN_NAME}"
os.makedirs(SAVE_DIR, exist_ok=True)


# ---------------- LANDMARK INDICES ----------------
POSE_INDICES = [0,11, 12, 13, 14]    # Nose + Shoulders + Elbows = 5
LIPS = [61,146,91,181,84,17,314,405,321,375,291,78,95,88,178,87,14,317,402,318,324,308]
LEFT_EYEBROW = [70,63,105,66,107]
RIGHT_EYEBROW = [336,296,334,293,300]
 
 
# ---------------- MEDIAPIPE SETUP ----------------
mp_draw = mp.solutions.drawing_utils
mp_holistic = mp.solutions.holistic
holistic = mp_holistic.Holistic(static_image_mode=False,min_detection_confidence=0.7,min_tracking_confidence=0.7)


# ---------------- OPENCV SETUP ----------------
# cap = cv2.VideoCapture(0)
cap = cv2.VideoCapture("http://192.168.1.7:4747/video")
cv2.namedWindow("ISL", cv2.WINDOW_NORMAL)
sample_count = 0    #<<<<<<<<<<<<<<<<<<<<<<<<<<< here change the sample number
print("Press 's' to start recording, 'q' to quit")


# ---------------- MAIN LOOP ----------------
while cap.isOpened() and sample_count < NUM_SAMPLES:
    ret, frame = cap.read()
    if not ret: break

    frame = cv2.flip(frame, 1)
    cv2.imshow("ISL", frame)
    key = cv2.waitKey(1)

    if key == ord('s'):
        sequence = []
        print(f"Recording sample {sample_count + 1}")

        # --- IMPROVED 3 SECOND TIMER ---
        timeSetter(cap, cv2, 3)             #<< time Setter function

        # Loop for Collecting frames for sample
        while len(sequence) < FRAMES_PER_SAMPLE:
            ret, frame = cap.read()
            if not ret: break

            frame = cv2.flip(frame, 1)                #<<<<<<<<<<<<<<<<<<
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = holistic.process(rgb)

            # Extract RAW (79,4)
            frame_landmarks = extract_raw_landmarks(results, POSE_INDICES, LIPS, LEFT_EYEBROW, RIGHT_EYEBROW)            #<< Landmark extractor function
            sequence.append(frame_landmarks)

            # Optional visualization
            face_indices = LIPS + LEFT_EYEBROW + RIGHT_EYEBROW
            landmarks_visualization(mp_draw, mp_holistic, cv2, frame, results, POSE_INDICES, face_indices)    #<< Visualization function

            frame = cv2.resize(frame, (960, 720))
            cv2.imshow("ISL", frame)
            cv2.waitKey(1)
            
        if len(sequence) == FRAMES_PER_SAMPLE:
            if len(sequence)==100:
                print("Downsampling happenning...")
                sequence = downsample(sequence,TARGET_FRAME_LEN) #Downsampling to 50  
            if len(sequence)==50:
                print("sample has 50 frames.")
            else:
                print("Warning :- Downsampling has not done correctly.")
        else :
            print("Warning :- Sample lenght does not match the fixed sample length.")    

        while True:
            key = cv2.waitKey(1)
            if key == ord('m'):
                np.save(f"{SAVE_DIR}/sample_{sample_count:03d}.npy",
                    np.array(sequence, dtype=np.float32))
                sample_count += 1
                print("Data Stored...")
                break
            elif key == ord('r'):
                print("Sample RESET.")
                break

    elif key == ord('q'):
        break


cap.release()
cv2.destroyAllWindows()
holistic.close()