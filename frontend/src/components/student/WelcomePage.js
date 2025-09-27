import React, { useState } from "react";
import { useNavigate } from "react-router-dom";

export default function WelcomePage() {
  const navigate = useNavigate();
  const [activeTab, setActiveTab] = useState("about");
  const token = typeof window !== 'undefined' ? localStorage.getItem('access_token') : null;
  const userRaw = typeof window !== 'undefined' ? localStorage.getItem('user') : null;
  let isStudentLoggedIn = false;
  try {
    isStudentLoggedIn = token && userRaw && JSON.parse(userRaw)?.role === 'student';
  } catch (_) {}

  const handleGetStarted = () => {
    navigate("/student/login");
  };

  const renderAbout = () => (
    <div style={{ padding: '20px', maxWidth: '800px', margin: '0 auto' }}>
      <h2 style={{ color: '#2196F3', marginBottom: '20px' }}>About Our Platform</h2>
      <div style={{ lineHeight: '1.6', fontSize: '16px' }}>
        <p style={{ marginBottom: '20px' }}>
          Welcome to the AI-Driven Skill-Match and Professional Development Platform! 
          Our cutting-edge system uses advanced artificial intelligence to analyze your skills, 
          identify gaps, and provide personalized recommendations for your career growth.
        </p>
        
        <h3 style={{ color: '#4CAF50', marginTop: '30px', marginBottom: '15px' }}> What We Offer</h3>
        <ul style={{ paddingLeft: '20px' }}>
          <li><strong>AI-Powered Resume Analysis:</strong> Upload your resume and get instant feedback on your skills</li>
          <li><strong>Advanced ATS Scoring:</strong> See how your resume performs against Applicant Tracking Systems</li>
          <li><strong>Skill Gap Analysis:</strong> Identify missing skills for your target career</li>
        </ul>

        <h3 style={{ color: '#FF9800', marginTop: '30px', marginBottom: '15px' }}> How It Works</h3>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '20px', marginTop: '20px' }}>
          <div style={{ textAlign: 'center', padding: '20px', backgroundColor: '#f8f9fa', borderRadius: '8px' }}>
            <div style={{ fontSize: '2em', marginBottom: '10px' }}></div>
            <h4>1. Upload Resume</h4>
            <p>Upload your resume in PDF or DOCX format</p>
          </div>
          <div style={{ textAlign: 'center', padding: '20px', backgroundColor: '#f8f9fa', borderRadius: '8px' }}>
            <div style={{ fontSize: '2em', marginBottom: '10px' }}></div>
            <h4>2. AI Analysis</h4>
            <p>Our AI extracts and analyzes your skills</p>
          </div>
          <div style={{ textAlign: 'center', padding: '20px', backgroundColor: '#f8f9fa', borderRadius: '8px' }}>
            <div style={{ fontSize: '2em', marginBottom: '10px' }}></div>
            <h4>3. Get Insights</h4>
            <p>View your ATS score and skill analysis</p>
          </div>
          <div style={{ textAlign: 'center', padding: '20px', backgroundColor: '#f8f9fa', borderRadius: '8px' }}>
            <div style={{ fontSize: '2em', marginBottom: '10px' }}></div>
            <h4>4. Send Details to Admin </h4>
            <p>Send info to admin to get job-required skills or skill gaps.</p>
          </div>
        </div>
      </div>
    </div>
  );

  const renderFeatures = () => (
    <div style={{ padding: '20px', maxWidth: '800px', margin: '0 auto' }}>
      <h2 style={{ color: '#2196F3', marginBottom: '20px' }}>Platform Features</h2>
      
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '20px' }}>
        <div style={{ padding: '20px', border: '1px solid #ddd', borderRadius: '8px' }}>
          <h3 style={{ color: '#4CAF50' }}>Advanced AI Analysis</h3>
          <p>Our sophisticated AI models use natural language processing to extract technical skills, soft skills, and project experience from your resume with high accuracy.</p>
        </div>
        
        <div style={{ padding: '20px', border: '1px solid #ddd', borderRadius: '8px' }}>
          <h3 style={{ color: '#FF9800' }}> ATS Optimization</h3>
          <p>Get detailed feedback on how your resume performs against Applicant Tracking Systems, with specific suggestions for improvement.</p>
        </div>
        
        <div style={{ padding: '20px', border: '1px solid #ddd', borderRadius: '8px' }}>
          <h3 style={{ color: '#9C27B0' }}> Placement-Oriented Skill Insights</h3>
          <p>Receive notifications from the college administration about the skills you are missing, specifically tailored for companies visiting the campus for placements</p>
        </div>
        
        <div style={{ padding: '20px', border: '1px solid #ddd', borderRadius: '8px' }}>
          <h3 style={{ color: '#F44336' }}> Skill Gap Analysis</h3>
          <p>Identify missing skills for your target job roles and get actionable insights on how to bridge those gaps.</p>
        </div>
      </div>
    </div>
  );

  const renderContact = () => (
    <div style={{ padding: '20px', maxWidth: '600px', margin: '0 auto', textAlign: 'center' }}>
      <h2 style={{ color: '#2196F3', marginBottom: '20px' }}>Get in Touch</h2>
      <p style={{ fontSize: '16px', lineHeight: '1.6', marginBottom: '30px' }}>
        Have questions about our platform? Need support with your skill development journey? 
        We're here to help you succeed!
      </p>
      
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '20px' }}>
        <div style={{ padding: '20px', backgroundColor: '#f8f9fa', borderRadius: '8px' }}>
          <h4>📧 Email Support</h4>
          <p>dscemani42@gmail.com</p>
        </div>
        <div style={{ padding: '20px', backgroundColor: '#f8f9fa', borderRadius: '8px' }}>
          <h4>📞 Phone Support</h4>
          <p>+91 7207555899</p>
        </div>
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
          <h1 style={{ color: '#2196F3', margin: 0 }}>SkillGap Platform</h1>
          <div>
            {isStudentLoggedIn ? (
              <button 
              onClick={() => navigate("/student/dashboard")}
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
              Go to Dashboard
            </button>
            ) : (
            <button 
              onClick={() => navigate("/student/login")}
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
              Student Login
            </button>
            )}
            <button 
              onClick={() => navigate("/admin/login")}
              style={{
                padding: '10px 20px',
                backgroundColor: '#4CAF50',
                color: 'white',
                border: 'none',
                borderRadius: '4px',
                cursor: 'pointer'
              }}
            >
              Admin Login
            </button>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section style={{ 
        background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
        color: 'white',
        padding: '80px 20px',
        textAlign: 'center'
      }}>
        <div style={{ maxWidth: '800px', margin: '0 auto' }}>
          <h1 style={{ fontSize: '3em', marginBottom: '20px', fontWeight: 'bold' }}>
            AI-Driven Skill Development
          </h1>
          <p style={{ fontSize: '1.2em', marginBottom: '30px', opacity: 0.9 }}>
            Unleash your potential with personalized skill assessments and placement-focused insights
          </p>
          <button 
            onClick={handleGetStarted}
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
            Get Started Now
          </button>
        </div>
      </section>

      {/* Navigation Tabs */}
      <div style={{ backgroundColor: 'white', borderBottom: '1px solid #ddd',margin : '10px' }}>
        <div style={{ maxWidth: '1200px', margin: '0 auto', padding: '0 20px' }}>
          <div style={{ display: 'flex' }}>
            {['about', 'features', 'contact'].map((tab) => (
              <button
                key={tab}
                onClick={() => setActiveTab(tab)}
                style={{
                  padding: '15px 25px',
                  backgroundColor: activeTab === tab ? '#2196F3' : 'transparent',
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
        {activeTab === 'about' && renderAbout()}
        {activeTab === 'features' && renderFeatures()}
        {activeTab === 'contact' && renderContact()}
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
            Empowering students with AI-driven career development tools
          </p>
        </div>
      </footer>
    </div>
  );
}
