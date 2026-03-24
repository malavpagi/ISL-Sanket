// src/App.jsx
import { BrowserRouter as Router, Routes, Route, Navigate } from "react-router-dom";

// Import styles
import "./styles/global.css";

// Import Pages
import Login from "./pages/login";
import Register from "./pages/register";
import Translation from "./pages/translation";

function App() {
  return (
    <Router>
      <Routes>
        {/* Redirect root to login page automatically */}
        <Route path="/" element={<Navigate to="/login" replace />} />
        
        {/* Your 3 Pages */}
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="/translate" element={<Translation />} />
      </Routes>
    </Router>
  );
}

export default App;