import React, { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import API from "../../services/api";

export default function AdminDashboard() {
  const navigate = useNavigate();
  const [title, setTitle] = useState("");
  const [skills, setSkills] = useState("");
  const [job, setJob] = useState(null);
  const [jobResults, setJobResults] = useState(null);
  const [analytics, setAnalytics] = useState(null);
  const [activeTab, setActiveTab] = useState("job_management");
  const [isLoggedIn, setIsLoggedIn] = useState(false);

  useEffect(() => {
    // Check if admin is logged in with JWT token
    const token = localStorage.getItem('access_token');
    const user = localStorage.getItem('user');
    
    if (token && user) {
      try {
        const userData = JSON.parse(user);
        if (userData.role === 'admin') {
          setIsLoggedIn(true);
          loadAnalytics();
        } else {
          localStorage.removeItem('access_token');
          localStorage.removeItem('user');
          navigate("/admin/login");
        }
      } catch (error) {
        localStorage.removeItem('access_token');
        localStorage.removeItem('user');
        navigate("/admin/login");
      }
    } else {
      navigate("/admin/login");
    }
  }, [navigate]);

  const handleLogout = () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('user');
    setIsLoggedIn(false);
    navigate("/admin/login");
  };

  async function createJob() {
    const required_skills = skills.split(",").map(s=>s.trim()).filter(Boolean);
    const res = await API.post("/admin/job_profile", { title, required_skills });
    setJob(res.data);
    setJobResults(null);
  }

  async function runGap() {
    if(!job) return alert("Create a job first");
    const res = await API.get(`/admin/job/${job.id}/gap_analysis`);
    setJobResults(res.data);
  }

  async function recommend() {
    if(!job) return alert("Create job first");
    const res = await API.post(`/admin/job/${job.id}/recommend_workshops?top_k=3`);
    alert("Recommended workshops: " + res.data.recommended.map(r=>r.name).join(", "));
  }

  async function sendNotifications() {
    if(!job) return alert("Create a job first");
    const res = await API.post(`/admin/job/${job.id}/send_notifications`);
    alert(`Sent ${res.data.message}`);
  }

  async function loadAnalytics() {
    try {
      const [skillDist, atsAnalytics] = await Promise.all([
        API.get("/admin/analytics/skill_distribution"),
        API.get("/admin/analytics/ats_scores")
      ]);
      setAnalytics({
        skillDistribution: skillDist.data,
        atsAnalytics: atsAnalytics.data
      });
    } catch (error) {
      console.error("Failed to load analytics:", error);
    }
  }

  if (!isLoggedIn) {
    return null; // Will redirect to login
  }

  const renderJobManagement = () => (
    <div>
      <h3>Job Profile Management</h3>
      <div style={{display: 'flex', gap: '10px', marginBottom: '20px'}}>
        <input 
          type="text" 
          placeholder="Job title" 
          value={title} 
          onChange={e=>setTitle(e.target.value)}
          style={{padding: '8px', border: '1px solid #ddd', borderRadius: '4px'}}
        />
        <input 
          type="text" 
          placeholder="Required skills (comma-separated)" 
          value={skills} 
          onChange={e=>setSkills(e.target.value)}
          style={{padding: '8px', border: '1px solid #ddd', borderRadius: '4px', flex: 1}}
        />
        <button onClick={createJob} style={{padding: '8px 16px', backgroundColor: '#2196F3', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer'}}>
          Create Job Profile
        </button>
      </div>

      {job && (
        <div style={{padding: '15px', border: '1px solid #ddd', borderRadius: '8px', marginBottom: '20px'}}>
          <h4>Job: {job.title}</h4>
          <p><strong>Required Skills:</strong> {job.required_skills.join(", ")}</p>
          <div style={{display: 'flex', gap: '10px', marginTop: '10px'}}>
            <button onClick={runGap} style={{padding: '8px 16px', backgroundColor: '#4CAF50', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer'}}>
              Run Gap Analysis
            </button>
            <button onClick={recommend} style={{padding: '8px 16px', backgroundColor: '#FF9800', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer'}}>
              Recommend Workshops
            </button>
            <button onClick={sendNotifications} style={{padding: '8px 16px', backgroundColor: '#9C27B0', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer'}}>
              Send Notifications
            </button>
          </div>
        </div>
      )}

      {jobResults && (
        <div style={{padding: '15px', border: '1px solid #ddd', borderRadius: '8px'}}>
          <h4>Gap Analysis Results</h4>
          <div style={{display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '20px'}}>
            <div>
              <h5>Student Results</h5>
              {jobResults.details.map((result, idx) => (
                <div key={idx} style={{border: "1px solid #ccc", padding: 10, margin: 5, borderRadius: '4px'}}>
                  <strong>{result.name}</strong> - Match: {result.match_score}%
                  <div style={{fontSize: '0.9em', marginTop: '5px'}}>
                    <div><strong>Matched:</strong> {result.matched.join(", ")}</div>
                    <div><strong>Missing:</strong> {result.missing.join(", ")}</div>
                  </div>
                </div>
              ))}
            </div>
            <div>
              <h5>Missing Skills Frequency</h5>
              {Object.entries(jobResults.missing_frequency).map(([skill, count]) => (
                <div key={skill} style={{padding: '5px', backgroundColor: '#f5f5f5', margin: '2px 0', borderRadius: '4px'}}>
                  {skill}: {count} students
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );

  const renderAnalytics = () => (
    <div>
      <h3>Analytics Dashboard</h3>
      {analytics ? (
        <div>
          <div style={{display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '20px', marginBottom: '20px'}}>
            <div style={{padding: '15px', border: '1px solid #ddd', borderRadius: '8px'}}>
              <h4>Skill Distribution</h4>
              <div style={{fontSize: '2em', fontWeight: 'bold', color: '#2196F3'}}>
                {analytics.skillDistribution.total_students}
              </div>
              <div style={{fontSize: '0.9em', color: '#666'}}>Total Students</div>
              <div style={{marginTop: '10px'}}>
                <div>Technical Skills: {analytics.skillDistribution.skill_categories.TECHNICAL}</div>
                <div>Soft Skills: {analytics.skillDistribution.skill_categories.SOFT}</div>
                <div>Projects: {analytics.skillDistribution.skill_categories.PROJECT}</div>
              </div>
            </div>

            <div style={{padding: '15px', border: '1px solid #ddd', borderRadius: '8px'}}>
              <h4>ATS Scores</h4>
              {analytics.atsAnalytics.average_score ? (
                <>
                  <div style={{fontSize: '2em', fontWeight: 'bold', color: '#4CAF50'}}>
                    {analytics.atsAnalytics.average_score}
                  </div>
                  <div style={{fontSize: '0.9em', color: '#666'}}>Average ATS Score</div>
                  <div style={{marginTop: '10px'}}>
                    <div>Excellent (80+): {analytics.atsAnalytics.score_distribution.excellent}</div>
                    <div>Good (60-79): {analytics.atsAnalytics.score_distribution.good}</div>
                    <div>Fair (40-59): {analytics.atsAnalytics.score_distribution.fair}</div>
                    <div>Poor (&lt;40): {analytics.atsAnalytics.score_distribution.poor}</div>
                  </div>
                </>
              ) : (
                <div>No ATS data available</div>
              )}
            </div>
          </div>

          <div style={{padding: '15px', border: '1px solid #ddd', borderRadius: '8px'}}>
            <h4>Top Skills Across All Students</h4>
            <div style={{display: 'flex', flexWrap: 'wrap', gap: '8px'}}>
              {analytics.skillDistribution.top_skills.map(([skill, count], idx) => (
                <span key={idx} style={{
                  padding: '4px 8px',
                  backgroundColor: '#e3f2fd',
                  borderRadius: '4px',
                  fontSize: '0.9em'
                }}>
                  {skill} ({count})
                </span>
              ))}
            </div>
          </div>
        </div>
      ) : (
        <div>Loading analytics...</div>
      )}
    </div>
  );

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
          <h1 style={{ color: '#4CAF50', margin: 0, fontSize: '24px' }}>Admin Dashboard</h1>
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
        <div style={{marginBottom: '20px'}}>
          <button 
            onClick={() => setActiveTab("job_management")} 
            style={{
              padding: '8px 16px', 
              marginRight: '10px', 
              backgroundColor: activeTab === "job_management" ? '#4CAF50' : '#f5f5f5',
              color: activeTab === "job_management" ? 'white' : 'black',
              border: 'none',
              borderRadius: '4px',
              cursor: 'pointer'
            }}
          >
            Job Management
          </button>
          <button 
            onClick={() => setActiveTab("analytics")} 
            style={{
              padding: '8px 16px', 
              backgroundColor: activeTab === "analytics" ? '#4CAF50' : '#f5f5f5',
              color: activeTab === "analytics" ? 'white' : 'black',
              border: 'none',
              borderRadius: '4px',
              cursor: 'pointer'
            }}
          >
            Analytics
          </button>
        </div>

        <div style={{
          backgroundColor: 'white',
          padding: '20px',
          borderRadius: '8px',
          boxShadow: '0 2px 4px rgba(0,0,0,0.1)'
        }}>
          {activeTab === "job_management" && renderJobManagement()}
          {activeTab === "analytics" && renderAnalytics()}
        </div>
      </main>

      {/* Footer */}
      <footer style={{ 
        backgroundColor: '#333', 
        color: 'white', 
        padding: '20px',
        textAlign: 'center',
        marginTop: '40px'
      }}>
        <p>&copy; 2024 SkillGap Platform. College Admin Dashboard.</p>
      </footer>
    </div>
  );
}
