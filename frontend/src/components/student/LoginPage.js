import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import "../../styles/components/StudentLoginPage.css";

export default function LoginPage() {
  const navigate = useNavigate();
  const [formData, setFormData] = useState({
    email: "",
    password: "",
    name: "",
    branch: "",
    section: ""
  });
  const [isRegister, setIsRegister] = useState(false);
  const [error, setError] = useState("");

  const handleInputChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");

    if (isRegister) {
      try {
        const response = await fetch('http://127.0.0.1:8000/api/auth/register', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            email: formData.email,
            password: formData.password,
            name: formData.name || formData.email.split('@')[0],
            branch: formData.branch,
            section: formData.section
          })
        });
        if (response.ok) {
          const data = await response.json();
          localStorage.setItem('access_token', data.access_token);
          localStorage.setItem('user', JSON.stringify(data.user));
          navigate("/student");
        } else {
          const error = await response.json();
          setError(error.detail || "Registration failed");
        }
      } catch (error) {
        setError("Registration failed. Please try again.");
      }
      return;
    }

    try {
      const response = await fetch('http://127.0.0.1:8000/api/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email: formData.email, password: formData.password })
      });
      if (response.ok) {
        const data = await response.json();
        localStorage.setItem('access_token', data.access_token);
        localStorage.setItem('user', JSON.stringify(data.user));
        navigate("/student");
      } else {
        const error = await response.json();
        setError(error.detail || "Invalid credentials");
      }
    } catch (error) {
      setError("Login failed. Please try again.");
    }
  };

  return (
    <div className="login-container">
      <div className="login-header">
        <h1 className="login-title">
          {isRegister ? 'Create Account' : 'Student Login'}
        </h1>
        <p className="login-subtitle">
          {isRegister
            ? 'Join our platform and start your skill development journey'
            : 'Welcome back! Sign in to continue your journey'}
        </p>
      </div>

      <form className="form-container" onSubmit={handleSubmit}>
        <div className="form-group">
          <label className="form-label">Email Address</label>
          <input className="form-input" type="email" name="email" value={formData.email} onChange={handleInputChange} placeholder="Enter your email" required />
        </div>

        <div className="form-group">
          <label className="form-label">Password</label>
          <input className="form-input" type="password" name="password" value={formData.password} onChange={handleInputChange} placeholder="Enter your password" required />
        </div>

        {isRegister && (
          <div className="form-group">
            <label className="form-label">Full Name</label>
            <input className="form-input" type="text" name="name" value={formData.name} onChange={handleInputChange} placeholder="Enter your full name" required />
          </div>
        )}

        {isRegister && (
          <div className="form-group">
            <label className="form-label">Branch</label>
            <select className="form-input" name="branch" value={formData.branch} onChange={handleInputChange} required>
              <option value="">Select your branch</option>
              <option value="Computer Science">Computer Science</option>
              <option value="Electrical Engineering">Electrical Engineering</option>
              <option value="Mechanical Engineering">Mechanical Engineering</option>
              <option value="Civil Engineering">Civil Engineering</option>
              <option value="Information Technology">Information Technology</option>
              <option value="Electronics and Communication">Electronics and Communication</option>
            </select>
          </div>
        )}

        {isRegister && (
          <div className="form-group">
            <label className="form-label">Section</label>
            <select className="form-input" name="section" value={formData.section} onChange={handleInputChange} required>
              <option value="">Select your section</option>
              <option value="A">A</option>
              <option value="B">B</option>
              <option value="C">C</option>
              <option value="D">D</option>
              <option value="S1">S1</option>
              <option value="S2">S2</option>
            </select>
          </div>
        )}

        {error && (
          <div className="error-message">
            {error}
          </div>
        )}

        <button type="submit" className="submit-button">
          {isRegister ? 'Create Account' : 'Sign In'}
        </button>
      </form>

      <div style={{ textAlign: 'center' }}>
        <p style={{ color: '#6b7280', fontSize: 14 }}>
          {isRegister ? 'Already have an account?' : "Don't have an account?"}
          <button onClick={() => setIsRegister(!isRegister)} className="toggle-button">
            {isRegister ? 'Sign In' : 'Register'}
          </button>
        </p>
      </div>

      <div style={{ marginTop: 20, padding: 12, background:'#f8fafc', borderRadius: 8, fontSize:12, color:'#6b7280' }}>
        <strong>Demo Mode:</strong> Use any email and password to login.
      </div>

      <div style={{ textAlign: 'center', marginTop: 16 }}>
        <button onClick={() => navigate("/")} className="toggle-button">
          ← Back to Welcome Page
        </button>
      </div>
    </div>
  );
}
