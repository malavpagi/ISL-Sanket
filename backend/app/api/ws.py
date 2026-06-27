from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from collections import deque
import base64
import numpy as np
import cv2
import asyncio

from services.vision import process_frame
from services.preprocess import preprocess_frames
from services.predictor import predict
from core.config import *

router = APIRouter()

sign_names = ['blood', 'bye', 'call', 'cold', 'come', 'cough', 'fever', 'go', 'headache',
 'hello', 'help', 'here', 'i', 'medicine', 'mouth', 'no', 'okay', 'pain', 'repeat',
 'rest', 'sit', 'sorry', 'stand', 'thank_you', 'today', 'tomorrow', 'understand',
 'wait', 'walk', 'yes']



@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    MAX_MISSES = 10
    no_hand_counter = 0 
    # SEQUENCE_LENGTH is 50
    sequence_buffer = deque(maxlen=SEQUENCE_LENGTH)
    # Reduce smoothing window to make it better
    pred_smoothing = deque(maxlen=SMOOTHING_WINDOW) 

    try:
        while True:
            # 1. CATCH-UP: Skip old frames if we are lagging
            data = await websocket.receive_text()
            while True:
                try:
                    data = await asyncio.wait_for(websocket.receive_text(), timeout=0.005)
                except:
                    break

            # 2. Decode & Process
            img_bytes = base64.b64decode(data)
            np_arr = np.frombuffer(img_bytes, np.uint8)
            frame_bgr = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
            if frame_bgr is None: continue
            
            # FIX 2: Convert to RGB for MediaPipe (Unless vision.py already does this)
            frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
            frame_rgb = cv2.flip(frame_rgb, 1)
            
            # Pass RGB frame to Mediapipe
            landmarks = process_frame(frame_rgb) 

            # 3. SMART RESET: If no hands, wipe everything
            # FIX 1: Check ONLY the hand landmarks (Index 15 to 140)
            if landmarks is None or np.all(landmarks[5:] == 0):
                no_hand_counter += 1

                if no_hand_counter > MAX_MISSES:
                    sequence_buffer.clear() # Wipe the 50 frames
                    pred_smoothing.clear()  # Wipe the average
                    await websocket.send_json({"status": "no_hands"})
                    no_hand_counter = 0
                continue
            no_hand_counter = 0    
            sequence_buffer.append(landmarks)
            # 4. PREDICTION
            if len(sequence_buffer) < SEQUENCE_LENGTH:
                # Tell the user how close we are to 50
                await websocket.send_json({"status": f"Buffering... {len(sequence_buffer)}/50"})
                continue

            # Predict using the sliding window (last 50 frames)
            sequence = np.array(sequence_buffer)
            # print(sequence.shape)
            sequence = preprocess_frames(sequence)
            prediction = predict(sequence)
            pred_smoothing.append(prediction)

            smoothed = np.mean(pred_smoothing, axis=0)
            class_idx = int(np.argmax(smoothed))
            confidence = float(smoothed[class_idx])
            # print("class_idx:", class_idx)
            # print("len(sign_names):", len(sign_names))

            # 5. Partial Flush
            if confidence > THRESHOLD:
                await websocket.send_json({
                    "status": "detected",
                    "sign": sign_names[class_idx],
                    "confidence": confidence
                })
                                
            else:
                await websocket.send_json({"status": "listening"})
            sequence_buffer.popleft()

    except WebSocketDisconnect:
        print("Disconnected")