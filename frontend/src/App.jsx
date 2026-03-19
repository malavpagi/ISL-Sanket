import { useEffect, useRef, useState } from "react";

function App() {
  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const socketRef = useRef(null);

  const [isCameraOn, setIsCameraOn] = useState(false);
  const [isTranslating, setIsTranslating] = useState(false);
  const [prediction, setPrediction] = useState("System Off");
  const [confidence, setConfidence] = useState("");
  const [stream, setStream] = useState(null);

  // 1. Setup WebSocket once on mount
  useEffect(() => {
    setupWebSocket();
    return () => socketRef.current?.close();
  }, []);

  const setupWebSocket = () => {
    socketRef.current = new WebSocket("ws://localhost:8000/ws");
    socketRef.current.onmessage = (event) => {
      const data = JSON.parse(event.data);
      if (data.status === "detected") {
        setPrediction(data.sign);
        setConfidence((data.confidence * 100).toFixed(1) + "%");
      } else {
        setPrediction(data.status.replace("_", " "));
      }
    };
  };

  // 2. Control Camera (Start/Stop)
  const toggleCamera = async () => {
    if (isCameraOn) {
      // Stop Camera
      stream.getTracks().forEach(track => track.stop());
      videoRef.current.srcObject = null;
      setStream(null);
      setIsCameraOn(false);
      setIsTranslating(false); // Force stop translation if camera is off
      setPrediction("Camera Off");
    } else {
      // Start Camera
      try {
        const newStream = await navigator.mediaDevices.getUserMedia({ video: true });
        videoRef.current.srcObject = newStream;
        setStream(newStream);
        setIsCameraOn(true);
        setPrediction("Camera Ready");
      } catch (err) {
        alert("Could not access camera");
      }
    }
  };

  // 3. Send frames only if BOTH camera and translator are ON
  const sendFrame = () => {
    if (!isCameraOn || !isTranslating || socketRef.current.readyState !== 1) return;

    const ctx = canvasRef.current.getContext("2d");
    ctx.drawImage(videoRef.current, 0, 0, 320, 240);
    const base64 = canvasRef.current.toDataURL("image/jpeg").split(",")[1];
    socketRef.current.send(base64);
  };

  useEffect(() => {
    let interval;
    if (isTranslating && isCameraOn) {
      interval = setInterval(sendFrame, 100);
    }
    return () => clearInterval(interval);
  }, [isTranslating, isCameraOn]);

  return (
    <div style={{ textAlign: "center", fontFamily: "sans-serif" }}>
      <h1>ISL Recognition</h1>

      <div style={{ marginBottom: "20px" }}>
        <button onClick={toggleCamera}>
          {isCameraOn ? "Turn Off Camera" : "Turn On Camera"}
        </button>
        
        <button 
          onClick={() => setIsTranslating(!isTranslating)} 
          disabled={!isCameraOn}
          style={{ marginLeft: "10px" }}
        >
          {isTranslating ? "Stop Translation" : "Start Translation"}
        </button>
      </div>

      <div style={{ position: "relative", display: "inline-block" }}>
        <video ref={videoRef} autoPlay width="320" height="240" style={{ background: "#000" }} />
        {!isCameraOn && <div style={{ position: "absolute", top: "45%", left: "30%", color: "white" }}>Camera is Off</div>}
      </div>
      
      <canvas ref={canvasRef} width="320" height="240" style={{ display: "none" }} />

      <h2 style={{ color: isTranslating ? "green" : "red" }}>
        {isTranslating ? prediction : "Translation Paused"}
      </h2>
      <h3>{isTranslating && confidence}</h3>
    </div>
  );
}

export default App;