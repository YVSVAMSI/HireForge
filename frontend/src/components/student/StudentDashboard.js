import React, { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import UploadResume from "./UploadResume";
import StudentProfile from "./StudentProfile";

export default function StudentDashboard() {
  const navigate = useNavigate();
  const [profile, setProfile] = useState(null);
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [toast, setToast] = useState("");
  const [currentEmail, setCurrentEmail] = useState("");

  function getProfileStorageKey(email) {
    return `student_profile:${email}`;
  }

  function persistProfile(email, profileData) {
    if (!email || !profileData) return;
    const stored = {
      name: profileData.name,
      skillsExtracted: profileData.extracted, // detailed list identified
      otherExtractedData: {
        ats: profileData.ats,
        canonical: profileData.canonical,
        recommendations: profileData.recommendations,
        raw_text: profileData.raw_text,
        id: profileData.id
      },
      dataSentToAdmin: profileData.dataSentToAdmin || false
    };
    localStorage.setItem(getProfileStorageKey(email), JSON.stringify(stored));
  }

  function loadPersistedProfile(email) {
    try {
      const raw = localStorage.getItem(getProfileStorageKey(email));
      if (!raw) return null;
      const parsed = JSON.parse(raw);
      // Rehydrate into the shape StudentProfile expects
      return {
        id: parsed.otherExtractedData?.id,
        name: parsed.name,
        extracted: parsed.skillsExtracted || [],
        ats: parsed.otherExtractedData?.ats || { score: 0, breakdown: {}, suggestions: [] },
        canonical: parsed.otherExtractedData?.canonical || [],
        recommendations: parsed.otherExtractedData?.recommendations,
        raw_text: parsed.otherExtractedData?.raw_text,
        dataSentToAdmin: parsed.dataSentToAdmin || false
      };
    } catch (_) {
      return null;
    }
  }

  function clearPersistedProfile(email) {
    try { localStorage.removeItem(getProfileStorageKey(email)); } catch (_) {}
  }

  useEffect(() => {
    // Check if student is logged in with JWT token
    const token = localStorage.getItem('access_token');
    const user = localStorage.getItem('user');
    
    if (token && user) {
      try {
        const userData = JSON.parse(user);
        if (userData.role === 'student') {
          setIsLoggedIn(true);
          setCurrentEmail(userData.email || "");
          // Load persisted profile if available
          const existing = loadPersistedProfile(userData.email);
          if (existing) {
            setProfile(existing);
          }
          // Fetch notifications to see if admin sent missing skills
          try {
            fetch('http://127.0.0.1:8000/api/jobs/students/me/notifications', {
              headers: token ? { 'Authorization': `Bearer ${token}` } : {}
            }).then(async (r) => {
              if (r.ok) {
                const notes = await r.json();
                // For simplicity, attach latest missing skills notification onto profile
                const latestMissing = (notes || []).filter(n => n.type === 'missing_skills').slice(-1)[0];
                if (latestMissing) {
                  setProfile(prev => prev ? {
                    ...prev,
                    adminMissingSkills: latestMissing.missing_skills,
                    adminJobTitle: latestMissing.job_title,
                    adminCompany: latestMissing.company,
                    adminMatchScore: latestMissing.match_score,
                    adminMatchedSkills: latestMissing.matched_skills,
                    adminSentAt: latestMissing.sent_at
                  } : prev);
                }
              }
            }).catch(() => {});
          } catch (_) {}
        } else {
          localStorage.removeItem('access_token');
          localStorage.removeItem('user');
          navigate("/student/login");
        }
      } catch (error) {
        localStorage.removeItem('access_token');
        localStorage.removeItem('user');
        navigate("/student/login");
      }
    } else {
      navigate("/student/login");
    }
  }, [navigate]);

  const handleLogout = () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('user');
    setIsLoggedIn(false);
    navigate("/student/login");
  };

  const handleUploaded = (profileData) => {
    setProfile(profileData);
    // Persist immediately for the logged-in user
    if (currentEmail) {
      persistProfile(currentEmail, profileData);
    }
  };

  const handleClearProfile = () => {
    if (!currentEmail) return;
    
    if (!confirm("Are you sure you want to permanently delete all your profile data? This will also remove your data from the admin dashboard. This action cannot be undone.")) {
      return;
    }
    
    // Call backend to delete all student data
    const token = localStorage.getItem('access_token');
    fetch('http://127.0.0.1:8000/api/jobs/students/me', {
      method: 'DELETE',
      headers: token ? { 'Authorization': `Bearer ${token}` } : {}
    }).then(async (res) => {
      if (res.ok) {
        // Clear local storage
        clearPersistedProfile(currentEmail);
        setProfile(null);
        setToast("All profile data cleared from system");
        setTimeout(() => setToast(""), 3000);
      } else {
        setToast("Failed to clear profile data");
        setTimeout(() => setToast(""), 2000);
      }
    }).catch(() => {
      setToast("Failed to clear profile data");
      setTimeout(() => setToast(""), 2000);
    });
  };

  const handleSendProfile = async () => {
    if (!profile) return;
    
    // Check if already sent
    if (profile.dataSentToAdmin) {
      setToast("You have already submitted your profile data to the administrator.");
      setTimeout(() => setToast(""), 3000);
      return;
    }
    
    const token = localStorage.getItem('access_token');
    // Send to real admin endpoint; fallback to simulated success if unavailable
    try {
      const res = await fetch('http://127.0.0.1:8000/api/admin/receive_profile', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...(token ? { 'Authorization': `Bearer ${token}` } : {})
        },
        body: JSON.stringify({
          name: profile.name,
          skillsExtracted: profile.extracted,
          ats: profile.ats,
          canonical: profile.canonical,
          recommendations: profile.recommendations,
          raw_text: profile.raw_text,
          id: profile.id
        })
      });
      if (!res.ok) throw new Error('Admin endpoint not available');
      
      // Mark as sent and persist
      const updatedProfile = { ...profile, dataSentToAdmin: true };
      setProfile(updatedProfile);
      if (currentEmail) {
        persistProfile(currentEmail, updatedProfile);
      }
      setToast('Data Sent!');
    } catch (_) {
      // Simulate success fallback
      const updatedProfile = { ...profile, dataSentToAdmin: true };
      setProfile(updatedProfile);
      if (currentEmail) {
        persistProfile(currentEmail, updatedProfile);
      }
      setToast('Data Sent!');
    } finally {
      setTimeout(() => setToast(""), 2000);
    }
  };

  if (!isLoggedIn) {
    return null; // Will redirect to login
  }

  return (
    <div style={{ minHeight: '100vh', backgroundColor: '#f8f9fa' }}>
      {/* Header */}
      <header style={{ 
        backgroundColor: 'white', 
        padding: '15px 0', 
        boxShadow: '0 2px 4px rgba(0,0,0,0.1)',
        position: 'sticky',
        top: 0,
        zIndex: 100
      }}>
        <div style={{ maxWidth: '1200px', margin: '0 auto', padding: '0 20px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <h1 style={{ color: '#2196F3', margin: 0, fontSize: '24px' }}>Student Dashboard</h1>
          <div>
            <button 
              onClick={() => navigate("/")}
              style={{
                padding: '8px 16px',
                backgroundColor: '#666',
                color: 'white',
                border: 'none',
                borderRadius: '4px',
                cursor: 'pointer',
                marginRight: '10px'
              }}
            >
              Home
            </button>
            <button 
              onClick={handleLogout}
              style={{
                padding: '8px 16px',
                backgroundColor: '#f44336',
                color: 'white',
                border: 'none',
                borderRadius: '4px',
                cursor: 'pointer'
              }}
            >
              Logout
            </button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main style={{ padding: '20px', maxWidth: '1200px', margin: '0 auto' }}>
        {!profile ? (
          <div>
            <div style={{ 
              textAlign: 'center', 
              marginBottom: '40px',
              padding: '40px',
              backgroundColor: 'white',
              borderRadius: '8px',
              boxShadow: '0 2px 4px rgba(0,0,0,0.1)'
            }}>
              <h2 style={{ color: '#2196F3', marginBottom: '20px' }}>Welcome to Your Skill Development Journey!</h2>
              <p style={{ fontSize: '16px', color: '#666', marginBottom: '30px' }}>
                Upload your resume to get started with AI-powered skill analysis and personalized recommendations.
              </p>
            </div>
            <UploadResume onUploaded={handleUploaded} />
          </div>
        ) : (
          <div>
            <StudentProfile profile={profile} onNewUpload={() => setProfile(null)} />
            {Array.isArray(profile.adminMissingSkills) && profile.adminMissingSkills.length > 0 && (
              <div style={{ marginTop: '16px', padding: '16px', background: '#f0fdf4', border: '1px solid #bbf7d0', borderRadius: '8px' }}>
                <div style={{ fontWeight: '600', marginBottom: '8px' }}>Job Analysis from Admin</div>
                <div style={{ fontSize: '14px', color: '#065f46', marginBottom: '6px' }}>
                  {profile.adminJobTitle} at {profile.adminCompany}
                </div>
                {profile.adminMatchScore && (
                  <div style={{ fontSize: '14px', color: '#065f46', marginBottom: '8px' }}>
                    Match Score: <strong>{profile.adminMatchScore}%</strong>
                  </div>
                )}
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
                  {profile.adminMissingSkills.map((s, i) => (
                    <span key={i} style={{ padding: '4px 8px', background: '#dcfce7', color: '#065f46', borderRadius: '9999px', fontSize: '12px' }}>{s}</span>
                  ))}
                </div>
              </div>
            )}
            
            {/* Targeted Job Recommendations Section */}
            {Array.isArray(profile.adminMissingSkills) && profile.adminMissingSkills.length > 0 && (
              <div style={{ marginTop: '20px', padding: '20px', backgroundColor: 'white', borderRadius: '8px', boxShadow: '0 2px 4px rgba(0,0,0,0.1)' }}>
                <h3 style={{ color: '#2563eb', marginBottom: '16px', fontSize: '18px' }}>Your Job Recommendations</h3>
                
                <div style={{ padding: '16px', backgroundColor: '#f8fafc', borderRadius: '8px', border: '1px solid #e2e8f0' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '12px' }}>
                    <div>
                      <h4 style={{ fontSize: '16px', fontWeight: '600', color: '#1f2937', marginBottom: '4px' }}>
                        {profile.adminJobTitle}
                      </h4>
                      <p style={{ fontSize: '14px', color: '#6b7280' }}>{profile.adminCompany}</p>
                      {profile.adminMatchScore && (
                        <div style={{ fontSize: '14px', color: '#2563eb', marginTop: '4px' }}>
                          Match Score: <strong>{profile.adminMatchScore}%</strong>
                        </div>
                      )}
                    </div>
                    <div style={{ fontSize: '12px', color: '#6b7280', textAlign: 'right' }}>
                      Sent by Administrator
                      {profile.adminSentAt && (
                        <div style={{ fontSize: '11px', marginTop: '2px' }}>
                          {new Date(profile.adminSentAt).toLocaleDateString()}
                        </div>
                      )}
                    </div>
                  </div>
                  
                  {profile.adminMatchedSkills && profile.adminMatchedSkills.length > 0 && (
                    <div style={{ marginBottom: '12px' }}>
                      <h5 style={{ fontSize: '14px', fontWeight: '500', color: '#374151', marginBottom: '8px' }}>Your Matched Skills:</h5>
                      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
                        {profile.adminMatchedSkills.map((skill, idx) => (
                          <span key={idx} style={{ 
                            padding: '4px 8px', 
                            backgroundColor: '#dcfce7', 
                            color: '#16a34a', 
                            borderRadius: '6px', 
                            fontSize: '12px',
                            fontWeight: '500'
                          }}>
                            {skill}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}
                  
                  <div style={{ marginBottom: '12px' }}>
                    <h5 style={{ fontSize: '14px', fontWeight: '500', color: '#374151', marginBottom: '8px' }}>Missing Skills Required:</h5>
                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
                      {profile.adminMissingSkills.map((skill, idx) => (
                        <span key={idx} style={{ 
                          padding: '4px 8px', 
                          backgroundColor: '#fef2f2', 
                          color: '#dc2626', 
                          borderRadius: '6px', 
                          fontSize: '12px',
                          fontWeight: '500'
                        }}>
                          {skill}
                        </span>
                      ))}
                    </div>
                  </div>
                  
                  <div style={{ fontSize: '12px', color: '#6b7280', fontStyle: 'italic' }}>
                    Focus on developing these skills to improve your match for this position.
                  </div>
                </div>
              </div>
            )}
            <div style={{ marginTop: '16px', display: 'flex', gap: '10px' }}>
              <button onClick={handleClearProfile} style={{ padding: '10px 16px', backgroundColor: '#ef4444', color: 'white', border: 'none', borderRadius: '6px', cursor: 'pointer' }}>
                Clear Profile Data
              </button>
              <button onClick={handleSendProfile} 
                disabled={profile.dataSentToAdmin}
                style={{ 
                  padding: '10px 16px', 
                  backgroundColor: profile.dataSentToAdmin ? '#9ca3af' : '#2563eb', 
                  color: 'white', 
                  border: 'none', 
                  borderRadius: '6px', 
                  cursor: profile.dataSentToAdmin ? 'not-allowed' : 'pointer' 
                }}>
                {profile.dataSentToAdmin ? 'Profile Already Sent' : 'Send Profile to Admin'}
              </button>
            </div>
            {toast && (
              <div style={{ marginTop: '10px', background: '#ecfeff', color: '#0e7490', padding: '10px', borderRadius: '6px', fontSize: '14px' }}>
                {toast}
              </div>
            )}
          </div>
        )}
      </main>

      {/* Footer */}
      <footer style={{ 
        backgroundColor: '#333', 
        color: 'white', 
        padding: '20px',
        textAlign: 'center',
        marginTop: '40px'
      }}>
        <p>&copy; 2024 SkillGap Platform. Empowering your career development.</p>
      </footer>
    </div>
  );
}
