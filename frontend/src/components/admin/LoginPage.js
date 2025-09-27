import React, { useState } from "react";
import { useNavigate } from "react-router-dom";

export default function AdminLoginPage() {
  const navigate = useNavigate();
  const [credentials, setCredentials] = useState({ email: "", password: "" });
  const [error, setError] = useState("");

  const handleInputChange = (e) => {
    setCredentials({ ...credentials, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");

    try {
      const response = await fetch('http://127.0.0.1:8000/api/auth/admin/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email: credentials.email, password: credentials.password })
      });
      if (response.ok) {
        const data = await response.json();
        localStorage.setItem('access_token', data.access_token);
        localStorage.setItem('user', JSON.stringify(data.user));
        navigate("/admin");
      } else {
        const error = await response.json();
        setError(error.detail || "Invalid credentials");
      }
    } catch (error) {
      setError("Login failed. Please try again.");
    }
  };

  const handleDemoLogin = () => {
    setCredentials({ email: "admin@college.edu", password: "admin123" });
  };

  return (
    <div className="page page-gradient">
      <div className="card" style={{ width: '100%', maxWidth: 420 }}>
        <div className="card-body">
          <div style={{ textAlign: 'center', marginBottom: 24 }}>
            <h1 style={{ color: '#16a34a', marginBottom: 6 }}>Admin Login</h1>
            <p style={{ color: '#6b7280', fontSize: 14 }}>Access the College Admin Dashboard</p>
          </div>

          <form onSubmit={handleSubmit}>
            <div style={{ marginBottom: 16 }}>
              <label className="form-label">Email Address</label>
              <input className="form-input" type="email" name="email" value={credentials.email} onChange={handleInputChange} placeholder="admin@college.edu" required />
            </div>
            <div style={{ marginBottom: 16 }}>
              <label className="form-label">Password</label>
              <input className="form-input" type="password" name="password" value={credentials.password} onChange={handleInputChange} placeholder="Enter admin password" required />
            </div>

            {error && (
              <div style={{ background:'#fee2e2', color:'#991b1b', padding:10, borderRadius:6, fontSize:14, marginBottom:16 }}>
                {error}
              </div>
            )}

            <button type="submit" className="btn btn-primary" style={{ width: '100%', marginBottom: 16 }}>
              Sign In as Admin
            </button>
          </form>

          <div style={{ textAlign: 'center', marginBottom: 16 }}>
            <button onClick={handleDemoLogin} className="btn" style={{ background:'#f59e0b', color:'#fff' }}>
              Fill Demo Credentials
            </button>
          </div>

          <div style={{ textAlign: 'center' }}>
            <button onClick={() => navigate("/admin")} className="link" style={{ background:'none', border:'none', fontSize:14 }}>
              ← Back to Admin Welcome
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
