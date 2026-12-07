import React from "react";
import { BrowserRouter as Router, Routes, Route, Navigate, useLocation } from "react-router-dom";
import { AuthProvider, useAuth } from "./context/AuthContext";
import Navigation from "./components/Navigation";
import Footer from "./components/Footer";
import Home from "./pages/Home";
import GuidesAndFeatures from "./pages/GuidesAndFeatures";
import Preparation from "./pages/Preparation";
import Workspace from "./pages/Workspace";
import Login from "./pages/Login";
import Register from "./pages/Register";
import Onboarding from "./pages/Onboarding";
import Profile from "./pages/Profile";
import AdminDashboard from "./pages/AdminDashboard";

const ProtectedRoute = ({ children, requireSetup = true }) => {
    const { user, loading } = useAuth();
    
    if (loading) return null;
    if (!user) return <Navigate to="/login" replace />;
    if (user.role === "admin") return <Navigate to="/admin" replace />;
    
    // If they need setup (students only) but haven't completed it, redirect to setup
    if (requireSetup && user.profile_setup_completed === false) {
        return <Navigate to="/profile/setup" replace />;
    }
    
    return children;
};

const AdminRoute = ({ children }) => {
    const { user, loading } = useAuth();
    if (loading) return null;
    if (!user) return <Navigate to="/login" replace />;
    if (user.role !== "admin") return <Navigate to="/workspace" replace />;
    return children;
};

const SetupRoute = ({ children }) => {
    const { user, loading } = useAuth();
    if (loading) return null;
    if (!user) return <Navigate to="/login" replace />;
    if (user.role === "admin") return <Navigate to="/admin" replace />;
    
    // If they already completed setup, redirect to home
    if (user.profile_setup_completed === true) {
        return <Navigate to="/" replace />;
    }
    
    return children;
};

const AuthRoute = ({ children }) => {
    const { user, loading } = useAuth();
    if (loading) return null;
    
    if (user) {
        if (user.role === "admin") {
            return <Navigate to="/admin" replace />;
        }
        if (user.profile_setup_completed === false) {
            return <Navigate to="/profile/setup" replace />;
        }
        return <Navigate to="/" replace />;
    }
    
    return children;
};

const HomeRoute = ({ children }) => {
    const { user, loading } = useAuth();
    if (loading) return null;
    
    // If logged in as student and hasn't completed setup, they must setup
    if (user && user.role !== "admin" && user.profile_setup_completed === false) {
        return <Navigate to="/profile/setup" replace />;
    }
    
    return children;
};

function AppContent() {
  return (
    <div style={{ minHeight: "100vh", background: "#FFFFFF", display: "flex", flexDirection: "column", justifyContent: "space-between", fontFamily: "-apple-system, BlinkMacSystemFont, 'Inter', 'Segoe UI', sans-serif", color: "#111111", WebkitFontSmoothing: "antialiased" }}>
      <Navigation />
      
      <main style={{ flex: 1 }}>
        <Routes>
          <Route path="/" element={<HomeRoute><Home /></HomeRoute>} />
          
          <Route path="/guides" element={<GuidesAndFeatures />} />
          <Route path="/features" element={<Navigate to="/guides" replace />} />
          <Route path="/docs" element={<Navigate to="/guides" replace />} />
          
          <Route path="/login" element={<AuthRoute><Login /></AuthRoute>} />
          <Route path="/register" element={<AuthRoute><Register /></AuthRoute>} />
          
          <Route path="/profile/setup" element={<SetupRoute><Onboarding /></SetupRoute>} />
          <Route path="/onboarding" element={<Navigate to="/profile/setup" replace />} />
          
          <Route path="/preparation" element={<ProtectedRoute requireSetup={true}><Preparation /></ProtectedRoute>} />
          <Route path="/workspace" element={<ProtectedRoute requireSetup={true}><Workspace /></ProtectedRoute>} />
          <Route path="/profile" element={<ProtectedRoute requireSetup={true}><Profile /></ProtectedRoute>} />
          <Route path="/admin" element={<AdminRoute><AdminDashboard /></AdminRoute>} />
        </Routes>
      </main>

      <Footer />
    </div>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <Router>
        <AppContent />
      </Router>
    </AuthProvider>
  );
}