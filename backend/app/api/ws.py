from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from collections import deque
import base64
import numpy as np
import cv2
import asyncio

from services.vision import process_frame
from services.predictor import predict
from core.config import *

router = APIRouter()

sign_names = ['bye', 'hello', 'no', 'okay', 'rest', 'sit', 'sorry',
              'stand', 'thank_you', 'understand', 'walk', 'yes'] 

@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()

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
            frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
            if frame is None: continue
            
            frame = cv2.flip(frame, 1)
            landmarks = process_frame(frame) 

            # 3. SMART RESET: If no hands, wipe everything
            if landmarks is None or np.all(landmarks == 0):
                sequence_buffer.clear() # Wipe the 50 frames
                pred_smoothing.clear()  # Wipe the average
                await websocket.send_json({"status": "no_hands"})
                continue
                
            sequence_buffer.append(landmarks)

            # 4. PREDICTION
            if len(sequence_buffer) < SEQUENCE_LENGTH:
                # Tell the user how close we are to 50
                await websocket.send_json({"status": f"Buffering... {len(sequence_buffer)}/50"})
                continue

            # Predict using the sliding window (last 50 frames)
            sequence = np.array(sequence_buffer)
            prediction = predict(sequence)
            pred_smoothing.append(prediction)

            smoothed = np.mean(pred_smoothing, axis=0)
            class_idx = int(np.argmax(smoothed))
            confidence = float(smoothed[class_idx])

            # 5. Partial Flush
            if confidence > THRESHOLD:
                await websocket.send_json({
                    "status": "detected",
                    "sign": sign_names[class_idx],
                    "confidence": confidence
                })
                
                # Change depending on model avg accuracy
                if confidence > 0.90:
                    for _ in range(10): 
                        if sequence_buffer: sequence_buffer.popleft()
            else:
                await websocket.send_json({"status": "listening"})

    except WebSocketDisconnect:
        print("Disconnected")