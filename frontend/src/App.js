import React from "react";
import { BrowserRouter as Router, Routes, Route, Navigate } from "react-router-dom";

// Student Components
import StudentWelcomePage from "./components/student/WelcomePage";
import StudentLoginPage from "./components/student/LoginPage";
import StudentDashboard from "./components/student/StudentDashboard";

// Admin Components
import AdminWelcomePage from "./components/admin/WelcomePage";
import AdminLoginPage from "./components/admin/LoginPage";
import EnhancedAdminDashboard from "./components/admin/EnhancedAdminDashboard";

export default function App() {
  return (
    <Router>
      <div className="App">
        <Routes>
          {/* Root route - student welcome */}
          <Route path="/" element={<StudentWelcomePage />} />
          
          {/* Student Routes */}
          <Route path="/student" element={<StudentWelcomePage />} />
          <Route path="/student/login" element={<StudentLoginPage />} />
          <Route path="/student/dashboard" element={<StudentDashboard />} />
          
          {/* Admin Routes */}
          <Route path="/admin" element={<AdminWelcomePage />} />
          <Route path="/admin/login" element={<AdminLoginPage />} />
          <Route path="/admin/dashboard" element={<EnhancedAdminDashboard />} />
          
          {/* Fallback route */}
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </div>
    </Router>
  );
}