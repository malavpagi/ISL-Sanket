import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";

export default function Login() {
  const navigate = useNavigate();
  const[email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  
  // New states for error handling and loading
  const [error, setError] = useState(null);
  const[isLoading, setIsLoading] = useState(false);

  const handleLogin = async (e) => {
    e.preventDefault();
    setError(null);
    setIsLoading(true);

    try {
      // Replace this URL with your actual Backend API URL
      const response = await fetch("http://localhost:8000/api/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || data.message || "Something went wrong");
      }

      // Success! Save the token to localStorage
      localStorage.setItem("token", data.token);

      // Redirect to translation page
      navigate("/translate");

    } catch (err) {
      setError(err.message);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="app-root">
      <header className="header">
        <p className="header-eyebrow">Welcome Back</p>
        <h1 className="header-title">ISL <span>Translator</span></h1>
      </header>

      <div className="main-card glow-blue">
        <form className="form-section" onSubmit={handleLogin}>
          
          {/* Error Message Display */}
          {error && (
            <div style={{ color: "var(--red)", fontSize: "13px", textAlign: "center", background: "rgba(247,95,95,0.1)", padding: "8px", borderRadius: "8px" }}>
              {error}
            </div>
          )}

          <div className="form-group">
            <label className="form-label">Email Address</label>
            <input 
              type="email" 
              className="form-input" 
              placeholder="Enter your email" 
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
          </div>

          <div className="form-group">
            <label className="form-label">Password</label>
            <input 
              type="password" 
              className="form-input" 
              placeholder="Enter your password" 
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </div>

          <button type="submit" className="btn btn-primary" disabled={isLoading}>
            {isLoading ? "Signing In..." : "Sign In"}
          </button>

          <p className="form-footer">
            Don't have an account? <Link to="/register">Create one</Link>
          </p>
        </form>
      </div>
    </div>
  );
}