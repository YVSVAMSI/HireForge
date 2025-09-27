import React, { useState } from "react";
import { useNavigate } from "react-router-dom";

export default function AdminWelcomePage() {
  const navigate = useNavigate();
  const [activeTab, setActiveTab] = useState("overview");
  const token = typeof window !== 'undefined' ? localStorage.getItem('access_token') : null;
  const userRaw = typeof window !== 'undefined' ? localStorage.getItem('user') : null;
  let isAdminLoggedIn = false;
  try {
    isAdminLoggedIn = token && userRaw && JSON.parse(userRaw)?.role === 'admin';
  } catch (_) {}

  const handleLogin = () => {
    navigate("/admin/login");
  };

  const renderOverview = () => (
    <div style={{ padding: '40px', maxWidth: '800px', margin: '0 auto' }}>
      <h2 style={{ color: '#4CAF50', marginBottom: '20px' }}>Admin Dashboard Overview</h2>
      <div style={{ lineHeight: '1.6', fontSize: '16px' }}>
        <p style={{ marginBottom: '20px' }}>
          Welcome to the College Admin Dashboard — an AI-powered platform to bridge skill gaps, boost student growth, and empower institutions.
        </p>
        
        <h3 style={{ color: '#2196F3', marginTop: '30px', marginBottom: '15px' }}> Admin Capabilities</h3>
        <ul style={{ paddingLeft: '20px' }}>
          <li><strong>Skill Gap Analysis:</strong> Analyze student skills against job requirements</li>
          <li><strong>Workshop Recommendations:</strong> Generate AI-powered workshop suggestions</li>
          <li><strong>Targeted Notifications:</strong> Send personalized messages to students</li>
          <li><strong>Analytics Dashboard:</strong> Comprehensive insights and reporting</li>
        </ul>

        <h3 style={{ color: '#FF9800', marginTop: '30px', marginBottom: '15px' }}>Key Metrics</h3>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '20px', marginTop: '20px' }}>
          <div style={{ textAlign: 'center', padding: '20px', backgroundColor: '#f8f9fa', borderRadius: '8px' }}>
            <div style={{ fontSize: '2em', marginBottom: '10px' }}></div>
            <h4 style={{ fontSize: '20px', color: '#3e17ceff', marginTop: '5px' }}>  Student Management </h4>
            <p>Track and analyze student progress</p>
          </div>
          <div style={{ textAlign: 'center', padding: '20px', backgroundColor: '#f8f9fa', borderRadius: '8px' }}>
            <div style={{ fontSize: '2em', marginBottom: '10px' }}></div>
            <h4 style={{ fontSize: '20px', color: '#3e17ceff', marginTop: '5px' }}>Analytics</h4>
            <p>Comprehensive reporting and insights</p>
          </div>
          <div style={{ textAlign: 'center', padding: '20px', backgroundColor: '#f8f9fa', borderRadius: '8px' }}>
            <div style={{ fontSize: '2em', marginBottom: '10px' }}></div>
            <h4 style={{ fontSize: '20px', color: '#3e17ceff', marginTop: '5px' }}>Interventions</h4>
            <p>Targeted skill development programs</p>
          </div>
        </div>
      </div>
    </div>
  );

  const renderFeatures = () => (
    <div style={{ padding: '40px', maxWidth: '800px', margin: '0 auto' }}>
      <h2 style={{ color: '#4CAF50', marginBottom: '20px' }}>Admin Features</h2>
      
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '20px' }}>
        <div style={{ padding: '20px', border: '1px solid #ddd', borderRadius: '8px' }}>
          <h3 style={{ color: '#2196F3' }}> Job Profile Management</h3>
          <p>Create and manage target job profiles with specific skill requirements. Set up industry-standard benchmarks for different career paths.</p>
        </div>
        
        <div style={{ padding: '20px', border: '1px solid #ddd', borderRadius: '8px' }}>
          <h3 style={{ color: '#FF9800' }}> Gap Analysis</h3>
          <p>Run comprehensive skill gap analysis to identify which students need support in specific areas. Get detailed reports on skill deficiencies.</p>
        </div>
        
        <div style={{ padding: '20px', border: '1px solid #ddd', borderRadius: '8px' }}>
          <h3 style={{ color: '#F44336' }}> Analytics Dashboard</h3>
          <p>Access comprehensive analytics including skill distribution, ATS scores, and performance trends across your student body.</p>
        </div>
        
        <div style={{ padding: '20px', border: '1px solid #ddd', borderRadius: '8px' }}>
          <h3 style={{ color: '#4CAF50' }}> Targeted Notifications</h3>
          <p>Send personalized notifications to students based on their skill gaps. Automate communication for workshop recommendations.</p>
        </div>
      </div>
    </div>
  );

  const renderCredentials = () => (
    <div style={{ padding: '40px', maxWidth: '600px', margin: '0 auto' }}>
      <h2 style={{ color: '#4CAF50', marginBottom: '20px' }}>Admin Access</h2>
      <div style={{ 
        backgroundColor: '#f8f9fa', 
        padding: '30px', 
        borderRadius: '8px',
        border: '2px solid #4CAF50'
      }}>
        <h3 style={{ color: '#4CAF50', marginBottom: '20px' }}> Predefined Admin Credentials</h3>
        <div style={{ marginBottom: '20px' }}>
          <strong>Username:</strong> admin@college.edu
        </div>
        <div style={{ marginBottom: '20px' }}>
          <strong>Password:</strong> admin123
        </div>
        <div style={{ 
          backgroundColor: '#e8f5e8', 
          padding: '15px', 
          borderRadius: '4px',
          fontSize: '14px',
          color: '#2e7d32'
        }}>
          <strong>Note:</strong> These are demo credentials. 
        </div>
      </div>
      
      <div style={{ textAlign: 'center', marginTop: '30px' }}>
        <button
          onClick={handleLogin}
          style={{
            padding: '15px 30px',
            backgroundColor: '#4CAF50',
            color: 'white',
            border: 'none',
            borderRadius: '8px',
            fontSize: '16px',
            fontWeight: 'bold',
            cursor: 'pointer'
          }}
        >
          Access Admin Dashboard
        </button>
      </div>
    </div>
  );

  return (
    <div style={{ minHeight: '100vh', backgroundColor: '#f8f9fa' }}>
      {/* Header */}
      <header style={{ 
        backgroundColor: 'white', 
        padding: '20px 0', 
        boxShadow: '0 2px 4px rgba(0,0,0,0.1)',
        position: 'sticky',
        top: 0,
        zIndex: 100
      }}>
        <div style={{ maxWidth: '1200px', margin: '0 auto', padding: '0 20px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <h1 style={{ color: '#4CAF50', margin: 0 }}>Admin Dashboard</h1>
          <div>
            <button 
              onClick={() => navigate("/")}
              style={{
                padding: '10px 20px',
                backgroundColor: '#2196F3',
                color: 'white',
                border: 'none',
                borderRadius: '4px',
                cursor: 'pointer',
                marginRight: '10px'
              }}
            >
              Student Portal
            </button>
            <button 
              onClick={() => isAdminLoggedIn ? navigate('/admin/dashboard') : handleLogin()}
              style={{
                padding: '10px 20px',
                backgroundColor: '#4CAF50',
                color: 'white',
                border: 'none',
                borderRadius: '4px',
                cursor: 'pointer'
              }}
            >
              {isAdminLoggedIn ? 'Go to Dashboard' : 'Admin Login'}
            </button>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section style={{ 
        background: 'linear-gradient(135deg, #4CAF50 0%, #45a049 100%)',
        color: 'white',
        padding: '80px 20px',
        textAlign: 'center'
      }}>
        <div style={{ maxWidth: '800px', margin: '0 auto' }}>
          <h1 style={{ fontSize: '3em', marginBottom: '20px', fontWeight: 'bold' }}>
            College Admin Dashboard
          </h1>
          <p style={{ fontSize: '1.2em', marginBottom: '30px', opacity: 0.9 }}>
            Manage student skill development with AI-powered analytics and targeted interventions
          </p>
          <button 
            onClick={handleLogin}
            style={{
              padding: '15px 30px',
              fontSize: '18px',
              backgroundColor: '#FF9800',
              color: 'white',
              border: 'none',
              borderRadius: '8px',
              cursor: 'pointer',
              fontWeight: 'bold'
            }}
          >
            Access Dashboard
          </button>
        </div>
      </section>

      {/* Navigation Tabs */}
      <div style={{ backgroundColor: 'white', borderBottom: '1px solid #ddd',margin:'10px' }}>
        <div style={{ maxWidth: '1200px', margin: '0 auto', padding: '0 20px' }}>
          <div style={{ display: 'flex' }}>
            {['overview', 'features', 'credentials'].map((tab) => (
              <button
                key={tab}
                onClick={() => setActiveTab(tab)}
                style={{
                  padding: '15px 25px',
                  backgroundColor: activeTab === tab ? '#4CAF50' : 'transparent',
                  color: activeTab === tab ? 'white' : '#666',
                  border: 'none',
                  cursor: 'pointer',
                  textTransform: 'capitalize',
                  fontSize: '16px'
                }}
              >
                {tab}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Content */}
      <main style={{ backgroundColor: 'white', minHeight: '400px' }}>
        {activeTab === 'overview' && renderOverview()}
        {activeTab === 'features' && renderFeatures()}
        {activeTab === 'credentials' && renderCredentials()}
      </main>

      {/* Footer */}
      <footer style={{ 
        backgroundColor: '#333', 
        color: 'white', 
        padding: '40px 20px',
        textAlign: 'center'
      }}>
        <div style={{ maxWidth: '1200px', margin: '0 auto' }}>
          <p style={{ marginTop: '10px', opacity: 0.8 }}>
            Empowering educational institutions with AI-driven student development tools
          </p>
        </div>
      </footer>
    </div>
  );
}
