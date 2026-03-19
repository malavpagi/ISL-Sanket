from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from collections import deque
import base64
import numpy as np
import cv2
import time

from services.vision import process_frame
from services.predictor import predict
from core.config import *

router = APIRouter()

# Replace with your labels
sign_names = [
    'bye', 'hello', 'no', 'okay', 'rest', 'sit', 'sorry',
    'stand', 'thank_you', 'understand', 'walk', 'yes'
] 

@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()

    sequence_buffer = deque(maxlen=SEQUENCE_LENGTH)
    pred_smoothing = deque(maxlen=SMOOTHING_WINDOW)
    latency = []
    conf = []
    try:
        while True:
            data = await websocket.receive_text()

            # Decode frame
            img_bytes = base64.b64decode(data)
            np_arr = np.frombuffer(img_bytes, np.uint8)
            
            # 1. FIX: Read BGR, then convert to RGB for MediaPipe!
            frame_bgr = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
            if frame_bgr is None:
                await websocket.send_json({"status": "invalid_frame"})
                continue
            
            frame_bgr = cv2.flip(frame_bgr, 1)                                  # TO DO: flip the image properly and it should show on client
            frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)

            start_time = time.perf_counter()
            # Pass the RGB frame to your landmark processor
            landmarks = process_frame(frame_rgb) 
            end_time = time.perf_counter()
            processing_ms = (end_time - start_time) * 1000
            latency.append(processing_ms)
            

            # 2. FIX: Handle the "No Hands" scenario BEFORE appending to the sequence
            if landmarks is None or np.all(landmarks == 0):
                sequence_buffer.clear()
                pred_smoothing.clear()
                await websocket.send_json({"status": "no_hands"})
                continue
                
            # 3. Only append VALID landmarks to the sequence
            sequence_buffer.append(landmarks)

            # 4. Check if we have enough frames to make a prediction
            if len(sequence_buffer) < SEQUENCE_LENGTH:
                await websocket.send_json({"status": "buffering"})
                continue

            sequence = np.array(sequence_buffer)
            prediction = predict(sequence)

            pred_smoothing.append(prediction)
            smoothed = np.mean(pred_smoothing, axis=0)

            class_idx = int(np.argmax(smoothed))
            confidence = float(smoothed[class_idx])
            conf.append(confidence)

            if confidence > THRESHOLD:
                await websocket.send_json({
                    "status": "detected",
                    "sign": sign_names[class_idx],
                    "confidence": confidence
                })
            else:
                await websocket.send_json({"status": "listening"})

    except WebSocketDisconnect:
        print("Client disconnected")
        if latency:
            print(f"Max Latency: {max(latency):.2f} ms")
            print(f"Min Latency: {min(latency):.2f} ms")
        if conf:
            print(f"Max Confidence: {max(conf):.2f}")