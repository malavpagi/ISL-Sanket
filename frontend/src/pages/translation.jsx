import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";

// Import extracted components and utilities
import { IconCamera, IconCameraOff, IconPlay, IconPause } from "../components/Icons";
import { getStatusConfig, getCardGlow } from "../utils/statusHelpers";

export default function Translation() {
  const navigate = useNavigate(); // Hook for navigation

  const videoRef  = useRef(null);
  const canvasRef = useRef(null);
  const socketRef = useRef(null);

  const[isCameraOn, setIsCameraOn] = useState(false);
  const [isTranslating, setIsTranslating] = useState(false);
  const [prediction, setPrediction] = useState("—");
  const[confidence, setConfidence] = useState(null);   // null = hidden
  const[stream, setStream] = useState(null);

  /* 1 — WebSocket setup ─────────────────────────────────────────────────── */
  useEffect(() => {
    setupWebSocket();
    // Cleanup WebSocket when the user leaves the page
    return () => {
      if (socketRef.current) {
        socketRef.current.close();
      }
    };
  },[]);

  const setupWebSocket = () => {
    socketRef.current = new WebSocket("ws://localhost:8000/ws");
    socketRef.current.onmessage = (event) => {
      const data = JSON.parse(event.data);
      if (data.status === "detected") {
        setPrediction(data.sign);
        setConfidence((data.confidence * 100).toFixed(1));
      } else {
        setPrediction(data.status.replace("_", " "));
        setConfidence(null);
      }
    };
  };

  /* 2 — Camera toggle ───────────────────────────────────────────────────── */
  const toggleCamera = async () => {
    if (isCameraOn) {
      stream.getTracks().forEach(t => t.stop());
      videoRef.current.srcObject = null;
      setStream(null);
      setIsCameraOn(false);
      setIsTranslating(false);
      setPrediction("—");
      setConfidence(null);
    } else {
      try {
        const newStream = await navigator.mediaDevices.getUserMedia({ video: true });
        videoRef.current.srcObject = newStream;
        setStream(newStream);
        setIsCameraOn(true);
        setPrediction("Ready");
        setConfidence(null);
      } catch {
        alert("Could not access camera. Please check permissions.");
      }
    }
  };

  /* 3 — Frame sender ────────────────────────────────────────────────────── */
  const sendFrame = () => {
    if (!isCameraOn || !isTranslating || socketRef.current?.readyState !== 1) return;
    const ctx = canvasRef.current.getContext("2d");
    ctx.drawImage(videoRef.current, 0, 0, 320, 240);
    const base64 = canvasRef.current.toDataURL("image/jpeg").split(",")[1];
    socketRef.current.send(base64);
  };

  useEffect(() => {
    let interval;
    if (isTranslating && isCameraOn) {
      interval = setInterval(sendFrame, 33);
    }
    return () => clearInterval(interval);
  }, [isTranslating, isCameraOn]);

  /* 4 — Handle Logout ───────────────────────────────────────────────────── */
  const handleLogout = () => {
    // Stop the camera before leaving the page
    if (stream) {
      stream.getTracks().forEach(t => t.stop());
    }
    localStorage.removeItem("token");
    // Navigate back to login
    navigate("/login");
  };

  /* ── Derived UI state ────────────────────────────────────────────────────*/
  const status = getStatusConfig(isCameraOn, isTranslating);
  const cardGlow = getCardGlow(isCameraOn, isTranslating);
  const confidencePct = confidence ? parseFloat(confidence) : 0;
  const showPrediction = isTranslating
    ? prediction
    : isCameraOn
      ? "Paused"
      : "—";

  const predClass = isTranslating ? "translating" : isCameraOn ? "paused" : "";

  /* ── Render ──────────────────────────────────────────────────────────────*/
  return (
    <div className="app-root">
      
      {/* Logout Button (Positioned at top right) */}
      <button 
        onClick={handleLogout} 
        style={{ position: 'absolute', top: '20px', right: '20px', background: 'transparent', color: 'var(--text-secondary)', border: '1px solid var(--border)', padding: '8px 16px', borderRadius: '8px', cursor: 'pointer' }}
      >
        Logout
      </button>

      {/* Header */}
      <header className="header">
        <p className="header-eyebrow">Real-time Recognition</p>
        <h1 className="header-title">ISL <span>Translator</span></h1>
        <p className="header-sub">Indian Sign Language → English</p>
      </header>

      {/* Main card */}
      <div className={`main-card ${cardGlow}`}>

        {/* Video */}
        <div className="video-section">
          <video
            ref={videoRef}
            autoPlay
            playsInline
            muted
            className={`video-el${!isCameraOn ? " hidden" : ""}`}
            style={{ transform: "scaleX(-1)" }}  // 👈 Flip horizontally
          />

          {/* Scanline effect when translating */}
          <div className={`scanline${isTranslating ? " active" : ""}`} />

          {/* Camera-off overlay */}
          <div className={`camera-off-overlay${!isCameraOn ? " visible" : ""}`}>
            <div className="cam-off-icon">
              <IconCameraOff />
            </div>
            <p className="cam-off-label">Camera is off</p>
            <p className="cam-off-hint">Click "Start Camera" to begin</p>
          </div>

          {/* Status pill */}
          <div className={`status-pill ${status.cls}`}>
            <span className={`status-dot${status.pulse ? " pulse" : ""}`} />
            {status.label}
          </div>
        </div>

        {/* Info panel */}
        <div className="info-section">

          {/* Prediction + Confidence */}
          <div className="prediction-row">
            <div>
              <p className="prediction-label">Detected Sign</p>
              <p className={`prediction-text ${predClass}`}>{showPrediction}</p>
            </div>
            <div className="confidence-badge">
              <p className="confidence-label">Confidence</p>
              <p className={`confidence-value${!isTranslating || !confidence ? " hidden" : ""}`}>
                {confidence ?? "—"}
                {confidence ? "%" : ""}
              </p>
            </div>
          </div>

          {/* Confidence bar */}
          <div className="confidence-bar-wrap">
            <div
              className="confidence-bar-fill"
              style={{
                width: isTranslating && confidence ? `${confidencePct}%` : "0%",
                opacity: isTranslating && confidence ? 1 : 0,
              }}
            />
          </div>

          <div className="divider" />

          {/* Controls */}
          <div className="controls">
            <button
              className={`btn ${isCameraOn ? "btn-camera-on" : "btn-camera-off"}`}
              onClick={toggleCamera}
            >
              {isCameraOn ? <IconCameraOff /> : <IconCamera />}
              {isCameraOn ? "Stop Camera" : "Start Camera"}
            </button>

            <button
              className={`btn ${isTranslating ? "btn-translate-stop" : "btn-translate-start"}`}
              onClick={() => setIsTranslating(v => !v)}
              disabled={!isCameraOn}
            >
              {isTranslating ? <IconPause /> : <IconPlay />}
              {isTranslating ? "Stop Translation" : "Start Translation"}
            </button>
          </div>

        </div>
      </div>

      {/* Footer */}
      <p className="footer-note">
        WebSocket&nbsp;→&nbsp;<span>localhost:8000/ws</span>&nbsp;·&nbsp;
        Frames at <span>10 fps</span>
      </p>

      {/* Hidden canvas for frame capture */}
      <canvas ref={canvasRef} width="320" height="240" style={{ display: "none" }} />
    </div>
  );
}