
def landmarks_visualization(mp_draw, mp_holistic, cv2, frame, results, POSE_INDICES, face_indices):
    # Left - Hand landmarks visualization
    if results.left_hand_landmarks:
        mp_draw.draw_landmarks(frame, results.left_hand_landmarks, mp_holistic.HAND_CONNECTIONS)
    
    # Left - Hand landmarks visualization
    if results.right_hand_landmarks:
        mp_draw.draw_landmarks(frame, results.right_hand_landmarks, mp_holistic.HAND_CONNECTIONS)
    
    # Draw Pose points (Nose + Shoulders + Elbows)
    if results.pose_landmarks:
        h, w, _ = frame.shape
        for idx in POSE_INDICES:
            lm = results.pose_landmarks.landmark[idx]
            cv2.circle(frame, (int(lm.x*w), int(lm.y*h)), 6, (0,0,255), -1)        
    
    # Draw Selected Face Points Only
    if results.face_landmarks:
        h, w, _ = frame.shape
        for i in face_indices:
            lm = results.face_landmarks.landmark[i]
            cx, cy = int(lm.x * w), int(lm.y * h)
            cv2.circle(frame, (cx, cy), 3, (0, 255, 0), -1)
            