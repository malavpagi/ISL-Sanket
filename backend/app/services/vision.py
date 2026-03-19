import cv2
import mediapipe as mp
import numpy as np

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=2,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

def extract_and_normalize(results):
    lh = np.zeros(63) 
    rh = np.zeros(63)

    if results.multi_hand_landmarks:
        for i, hand_lms in enumerate(results.multi_hand_landmarks):
            label = results.multi_handedness[i].classification[0].label
            
            # Extract raw coordinates
            coords = np.array([[lm.x, lm.y, lm.z] for lm in hand_lms.landmark]).flatten()
            
            # --- NEW NORMALIZATION LOGIC ---
            wrist_x = coords[0]
            wrist_y = coords[1]
            wrist_z = coords[2]
            
            # Calculate hand size (Wrist to Middle finger MCP)
            # landmarks 0 and 9 (indices 0,1,2 and 27,28,29)
            hand_size = np.linalg.norm(coords[0:3] - coords[27:30]) + 1e-6
            
            coords_norm = np.copy(coords)
            for j in range(0, 63, 3):
                # X: Wrist-relative + Scale
                coords_norm[j] = (coords[j] - wrist_x) / hand_size
                
                # Y: Wrist-relative + Scale + ADD WRIST_Y (To preserve height)
                coords_norm[j+1] = ((coords[j+1] - wrist_y) / hand_size) + wrist_y
                
                # Z: Wrist-relative + Scale
                coords_norm[j+2] = (coords[j+2] - wrist_z) / hand_size
            
            if label == 'Left':
                lh = coords_norm
            else:
                rh = coords_norm

    return np.concatenate([lh, rh])

def process_frame(frame):
    img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)
    return extract_and_normalize(results)