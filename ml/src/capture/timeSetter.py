import time

def timeSetter(cap, cv2, second):
    start_time = time.time()
    while True:
        seconds_passed = time.time() - start_time
        countdown = second - int(seconds_passed)   # <<Change here - replace 3 with your time
        
        if countdown <= 0:
            break

        ret, frame = cap.read()
        if not ret: 
            break
        
        frame = cv2.flip(frame, 1) # Keep it mirrored
        
        # Display the actual countdown number (3, 2, 1)
        cv2.putText(
            frame,
            f"STARTING IN: {countdown}",
            (50, 80),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.5,
            (0, 0, 255), # Red Color
            3)
        
        cv2.imshow("ISL", frame)
        cv2.waitKey(1)