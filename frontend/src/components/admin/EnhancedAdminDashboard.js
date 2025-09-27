import React, { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";

export default function EnhancedAdminDashboard() {
  const navigate = useNavigate();
  const [jobs, setJobs] = useState([]);
  const [companies, setCompanies] = useState([]);
  const [students, setStudents] = useState([]);
  const [activeTab, setActiveTab] = useState("overview");
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [selectedJob, setSelectedJob] = useState(null);
  const [jobAnalyses, setJobAnalyses] = useState([]);
  const [persistedAnalytics, setPersistedAnalytics] = useState(null);

  useEffect(() => {
    // Check if admin is logged in with JWT token
    const token = localStorage.getItem('access_token');
    const user = localStorage.getItem('user');
    
    if (token && user) {
      try {
        const userData = JSON.parse(user);
        if (userData.role === 'admin') {
          setIsLoggedIn(true);
          loadData();
          // Load persisted analytics
          loadPersistedAnalytics();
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

  const loadPersistedAnalytics = () => {
    try {
      const stored = localStorage.getItem('admin_analytics');
      if (stored) {
        setPersistedAnalytics(JSON.parse(stored));
      }
    } catch (e) {
      console.error('Failed to load persisted analytics:', e);
    }
  };

  const savePersistedAnalytics = (data) => {
    try {
      localStorage.setItem('admin_analytics', JSON.stringify(data));
      setPersistedAnalytics(data);
    } catch (e) {
      console.error('Failed to save analytics:', e);
    }
  };

  const clearPersistedAnalytics = () => {
    localStorage.removeItem('admin_analytics');
    setPersistedAnalytics(null);
    setJobAnalyses([]);
    setSelectedJob(null);
  };

  const loadData = async () => {
    try {
      const token = localStorage.getItem('access_token');
      const authHeaders = token ? { 'Authorization': `Bearer ${token}` } : {};
      const [jobsRes, companiesRes] = await Promise.all([
        fetch('http://127.0.0.1:8000/api/jobs/jobs', { headers: authHeaders }),
        fetch('http://127.0.0.1:8000/api/jobs/companies', { headers: authHeaders })
      ]);
      // Load students list
      try {
        const studentsRes = await fetch('http://127.0.0.1:8000/api/jobs/students', { headers: authHeaders });
        if (studentsRes.ok) {
          const studentsData = await studentsRes.json();
          setStudents(studentsData);
        }
      } catch (_) {}

      if (jobsRes.ok) {
        const jobsData = await jobsRes.json();
        setJobs(jobsData);
      }

      if (companiesRes.ok) {
        const companiesData = await companiesRes.json();
        setCompanies(companiesData);
      }

    } catch (error) {
      console.error("Failed to load data:", error);
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('user');
    setIsLoggedIn(false);
    navigate("/admin/login");
  };

  const analyzeJob = async (jobId) => {
    try {
      const token = localStorage.getItem('access_token');
      
      // First, create analyses for all students against this job
      const createResponse = await fetch(`http://127.0.0.1:8000/api/jobs/jobs/${jobId}/analyze_all`, {
        method: 'POST',
        headers: token ? { 'Authorization': `Bearer ${token}` } : {}
      });
      
      if (createResponse.ok) {
        const createResult = await createResponse.json();
        console.log('Analysis creation result:', createResult);
        
        // Save to persisted analytics
        const analyticsData = {
          jobId: jobId,
          jobTitle: jobs.find(job => job.id === jobId)?.title,
          analyses: createResult.analyses || [],
          timestamp: new Date().toISOString()
        };
        savePersistedAnalytics(analyticsData);
      }
      
      // Then fetch the analyses to display
      const response = await fetch(`http://127.0.0.1:8000/api/jobs/jobs/${jobId}/analyses`, {
        headers: token ? { 'Authorization': `Bearer ${token}` } : {}
      });
      if (response.ok) {
        const analyses = await response.json();
        setJobAnalyses(analyses);
        setSelectedJob(jobs.find(job => job.id === jobId));
      }
    } catch (error) {
      console.error("Failed to load job analyses:", error);
    }
  };

  const sendMissingToStudent = async (jobId, studentId) => {
    try {
      const token = localStorage.getItem('access_token');
      const res = await fetch(`http://127.0.0.1:8000/api/jobs/jobs/${jobId}/analyses/${studentId}/send_missing`, {
        method: 'POST',
        headers: token ? { 'Authorization': `Bearer ${token}` } : {}
      });
      if (res.ok) {
        // Refresh analyses to reflect recommendationSent flag
        await analyzeJob(jobId);
      }
    } catch (e) {
      console.error('Failed to send missing skills:', e);
    }
  };

  const sendMissingBatch = async (jobId, branch, section) => {
    try {
      const token = localStorage.getItem('access_token');
      const res = await fetch(`http://127.0.0.1:8000/api/jobs/jobs/${jobId}/analyses/send_missing_batch`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...(token ? { 'Authorization': `Bearer ${token}` } : {})
        },
        body: JSON.stringify({ branch, section })
      });
      if (res.ok) {
        const result = await res.json();
        alert(result.message);
        // Refresh analyses to reflect recommendationSent flags
        await analyzeJob(jobId);
      } else {
        alert('Failed to send missing skills to batch');
      }
    } catch (e) {
      console.error('Failed to send missing skills to batch:', e);
      alert('Failed to send missing skills to batch');
    }
  };

  const deleteStudent = async (studentId, studentName) => {
    if (!confirm(`Are you sure you want to permanently delete all data for ${studentName}? This action cannot be undone.`)) {
      return;
    }
    
    try {
      const token = localStorage.getItem('access_token');
      const res = await fetch(`http://127.0.0.1:8000/api/jobs/students/${studentId}`, {
        method: 'DELETE',
        headers: token ? { 'Authorization': `Bearer ${token}` } : {}
      });
      if (res.ok) {
        const result = await res.json();
        // Refresh all data including analytics to update student count
        await loadData();
        // Clear any cached job analyses that might include this student
        setJobAnalyses([]);
        setSelectedJob(null);
        alert(`Successfully deleted all data for ${studentName}`);
      } else {
        const errorData = await res.json().catch(() => ({ detail: 'Unknown error' }));
        alert(`Failed to delete student data: ${errorData.detail || 'Unknown error'}`);
      }
    } catch (e) {
      console.error('Failed to delete student:', e);
      alert('Failed to delete student data');
    }
  };

  if (!isLoggedIn) {
    return null;
  }

  const renderOverview = () => (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6" >
        <div className="bg-white p-6 rounded-lg shadow-md">
          <h3 className="text-lg font-semibold text-gray-800 mb-2">Total Jobs</h3>
          <p className="text-3xl font-bold text-blue-600">{jobs.length}</p>
        </div>
        <div className="bg-white p-6 rounded-lg shadow-md">
          <h3 className="text-lg font-semibold text-gray-800 mb-2">Companies</h3>
          <p className="text-3xl font-bold text-green-600">{companies.length}</p>
        </div>
        <div className="bg-white p-6 rounded-lg shadow-md">
          <h3 className="text-lg font-semibold text-gray-800 mb-2">Total Students</h3>
          <p className="text-3xl font-bold text-purple-600">{students.length}</p>
        </div>
      </div>

      <div className="bg-white p-6 rounded-lg shadow-md">
        <h3 className="text-xl font-semibold text-gray-800 mb-4">Recent Job Profiles</h3>
        <div className="space-y-3">
          {jobs.slice(0, 5).map((job) => (
            <div key={job.id} className="border-l-4 border-blue-500 pl-4 py-2">
              <h4 className="font-medium text-gray-800">{job.title}</h4>
              <p className="text-sm text-gray-600">{job.company} • {job.location}</p>
              <p className="text-sm text-gray-500">{job.experience_level} • {job.salary_range}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );

  const renderJobs = () => (
    <div className="space-y-6">
      <div className="bg-white rounded-lg shadow-md overflow-hidden">
        <div className="px-6 py-4 bg-gray-50 border-b">
          <h3 className="text-lg font-semibold text-gray-800">Available Job Profiles</h3>
        </div>
        <div className="divide-y divide-gray-200">
          {jobs.map((job) => (
            <div key={job.id} className="p-6 hover:bg-gray-50">
              <div className="flex justify-between items-start">
                <div className="flex-1">
                  <h4 className="text-lg font-semibold text-gray-800">{job.title}</h4>
                  <p className="text-gray-600">{job.company}</p>
                  <p className="text-sm text-gray-500">{job.location} • {job.experience_level}</p>
                  <p className="text-sm text-green-600 font-medium">{job.salary_range}</p>
                  <p className="text-sm text-gray-700 mt-2">{job.description}</p>
                  
                  <div className="mt-3">
                    <h5 className="text-sm font-medium text-gray-700">Required Skills:</h5>
                    <div className="flex flex-wrap gap-2 mt-1">
                      {job.required_skills.map((skill, idx) => (
                        <span key={idx} className="px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded">
                          {skill}
                        </span>
                      ))}
                    </div>
                  </div>

                  {job.preferred_skills.length > 0 && (
                    <div className="mt-2">
                      <h5 className="text-sm font-medium text-gray-700">Preferred Skills:</h5>
                      <div className="flex flex-wrap gap-2 mt-1">
                        {job.preferred_skills.map((skill, idx) => (
                          <span key={idx} className="px-2 py-1 bg-green-100 text-green-800 text-xs rounded">
                            {skill}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );



  const renderAnalyticsVisuals = () => {
    // Use persisted analytics data if available, otherwise use current jobAnalyses
    const analysesData = persistedAnalytics?.analyses || jobAnalyses;
    
    // Calculate missing skills frequency from analyses
    const missingSkillsCount = {};
    analysesData.forEach(analysis => {
      if (analysis.missing_skills) {
        analysis.missing_skills.forEach(skill => {
          missingSkillsCount[skill] = (missingSkillsCount[skill] || 0) + 1;
        });
      }
    });
    
    const topMissingSkills = Object.entries(missingSkillsCount)
      .sort(([,a], [,b]) => b - a)
      .slice(0, 5);

    // Calculate branch distribution
    const branchCount = {};
    students.forEach(student => {
      branchCount[student.branch] = (branchCount[student.branch] || 0) + 1;
    });

    return (
      <div className="space-y-6">
        <div className="flex justify-between items-center">
          <h2 className="text-2xl font-bold text-gray-800">Analytics & Visuals</h2>
          <button
            onClick={clearPersistedAnalytics}
            className="px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700 transition-colors"
          >
            Clear Stored Analytics Data
          </button>
        </div>
        
        <div className="bg-white p-6 rounded-lg shadow-md">
          <h3 className="text-xl font-semibold text-gray-800 mb-6">Top 5 Most Frequently Missing Skills</h3>
          
          {topMissingSkills.length > 0 ? (
            <div className="space-y-4">
              {topMissingSkills.map(([skill, count], idx) => (
                <div key={idx} className="flex items-center">
                  <div className="w-32 text-sm font-medium text-gray-700">{skill}</div>
                  <div className="flex-1 mx-4">
                    <div className="bg-gray-200 rounded-full h-6">
                      <div 
                        className="bg-red-500 h-6 rounded-full flex items-center justify-end pr-2"
                        style={{ width: `${Math.min((count / Math.max(...topMissingSkills.map(([,c]) => c))) * 100, 100)}%` }}
                      >
                        <span className="text-white text-xs font-medium">{count}</span>
                      </div>
                    </div>
                  </div>
                  <div className="w-16 text-sm text-gray-600 text-right">{count} students</div>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-gray-500">No missing skills data available. Run job analyses to see skill gaps.</p>
          )}
        </div>
        
        <div className="bg-white p-6 rounded-lg shadow-md">
          <h3 className="text-lg font-semibold text-gray-800 mb-4">Student Distribution by Branch</h3>
          <div className="space-y-3">
            {Object.entries(branchCount).map(([branch, count]) => (
              <div key={branch} className="flex items-center">
                <div className="w-48 text-sm font-medium text-gray-700">{branch}</div>
                <div className="flex-1 mx-4">
                  <div className="bg-gray-200 rounded-full h-6">
                    <div 
                      className="bg-blue-500 h-6 rounded-full flex items-center justify-end pr-2"
                      style={{ width: `${Math.min((count / Math.max(...Object.values(branchCount))) * 100, 100)}%` }}
                    >
                      <span className="text-white text-xs font-medium">{count}</span>
                    </div>
                  </div>
                </div>
                <div className="w-16 text-sm text-gray-600 text-right">{count} students</div>
              </div>
            ))}
          </div>
        </div>
        
        <div className="bg-white p-6 rounded-lg shadow-md">
          <h3 className="text-lg font-semibold text-gray-800 mb-4">Analysis Summary</h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="text-center p-4 bg-blue-50 rounded-lg">
              <div className="text-2xl font-bold text-blue-600">{analysesData.length}</div>
              <div className="text-sm text-gray-600">Total Analyses</div>
            </div>
            <div className="text-center p-4 bg-green-50 rounded-lg">
              <div className="text-2xl font-bold text-green-600">
                {analysesData.filter(a => a.match_score >= 80).length}
              </div>
              <div className="text-sm text-gray-600">High Matches (≥80%)</div>
            </div>
            <div className="text-center p-4 bg-red-50 rounded-lg">
              <div className="text-2xl font-bold text-red-600">
                {analysesData.filter(a => a.match_score < 50).length}
              </div>
              <div className="text-sm text-gray-600">Low Matches (&lt;50%)</div>
            </div>
          </div>
        </div>
      </div>
    );
  };

  const renderJobAnalysis = () => {
    // Group analyses by branch and section
    const groupedAnalyses = {};
    jobAnalyses.forEach(analysis => {
      const branch = analysis.student_branch || 'Not specified';
      const section = analysis.student_section || 'Not specified';
      const key = `${branch} - Section ${section}`;
      
      if (!groupedAnalyses[key]) {
        groupedAnalyses[key] = {
          branch,
          section,
          students: []
        };
      }
      groupedAnalyses[key].students.push(analysis);
    });

    return (
      <div className="space-y-6">
        <div className="flex justify-between items-center">
          <h2 className="text-2xl font-bold text-gray-800">Job Analysis</h2>
          <button
            onClick={clearPersistedAnalytics}
            className="px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700 transition-colors"
          >
            Clear
          </button>
        </div>

        {selectedJob && (
          <div className="bg-white p-6 rounded-lg shadow-md">
            <h3 className="text-xl font-semibold text-gray-800 mb-4">
              Analysis for {selectedJob.title} at {selectedJob.company}
            </h3>
            
            {Object.keys(groupedAnalyses).length > 0 ? (
              <div className="space-y-6">
                {Object.entries(groupedAnalyses).map(([groupKey, group]) => (
                  <div key={groupKey} className="border-2 border-gray-200 rounded-lg p-4">
                    <div className="flex justify-between items-center mb-4">
                      <h4 className="text-lg font-semibold text-gray-800">{groupKey}</h4>
                      <button
                        onClick={() => sendMissingBatch(selectedJob.id, group.branch, group.section)}
                        className="px-4 py-2 bg-indigo-600 text-white rounded hover:bg-indigo-700 transition-colors text-sm"
                        disabled={group.students.every(s => s.recommendationSent)}
                      >
                        {group.students.every(s => s.recommendationSent) 
                          ? 'All Sent' 
                          : `Send Missing Skills to All ${groupKey}`}
                      </button>
                    </div>
                    
                    <div className="space-y-3">
                      {group.students.map((analysis, idx) => (
                        <div key={idx} className="border rounded-lg p-3 bg-gray-50">
                          <div className="flex justify-between items-center mb-2">
                            <h5 className="font-medium text-gray-800">{analysis.student_name}</h5>
                            <span className={`px-3 py-1 rounded text-sm font-medium ${
                              analysis.match_score >= 80 ? 'bg-green-100 text-green-800' :
                              analysis.match_score >= 60 ? 'bg-yellow-100 text-yellow-800' :
                              'bg-red-100 text-red-800'
                            }`}>
                              {analysis.match_score}% Match
                            </span>
                          </div>
                          
                          <div className="grid grid-cols-1 md:grid-cols-2 gap-3 mt-2">
                            <div>
                              <h6 className="text-xs font-medium text-gray-700 mb-1">Matched Skills:</h6>
                              <div className="flex flex-wrap gap-1">
                                {analysis.matched_skills.map((skill, skillIdx) => (
                                  <span key={skillIdx} className="px-2 py-1 bg-green-100 text-green-800 text-xs rounded">
                                    {skill}
                                  </span>
                                ))}
                              </div>
                            </div>
                            
                            <div>
                              <h6 className="text-xs font-medium text-gray-700 mb-1">Missing Skills:</h6>
                              <div className="flex flex-wrap gap-1">
                                {analysis.missing_skills.map((skill, skillIdx) => (
                                  <span key={skillIdx} className="px-2 py-1 bg-red-100 text-red-800 text-xs rounded">
                                    {skill}
                                  </span>
                                ))}
                              </div>
                            </div>
                          </div>

                          <div className="mt-2 flex items-center gap-2">
                            <button
                              onClick={() => sendMissingToStudent(selectedJob.id, analysis.student_id)}
                              className="px-3 py-1 bg-blue-600 text-white text-xs rounded hover:bg-blue-700 transition-colors"
                              disabled={analysis.recommendationSent}
                            >
                              {analysis.recommendationSent ? 'Sent' : 'Send Missing Skills to Student'}
                            </button>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-gray-500">No analyses available for this job yet.</p>
            )}
          </div>
        )}
      </div>
    );
  };

  const renderStudents = () => (
    <div className="space-y-6">
      <div className="bg-white rounded-lg shadow-md overflow-hidden">
        <div className="px-6 py-4 bg-gray-50 border-b">
          <h3 className="text-lg font-semibold text-gray-800">Registered Students</h3>
        </div>
        <div className="divide-y divide-gray-200">
          {students.map((s) => (
            <div key={s.id} className="p-6 hover:bg-gray-50">
              <div className="flex justify-between items-start gap-4">
                <div className="flex-1">
                  <h4 className="text-lg font-semibold text-gray-800">{s.name}</h4>
                  <p className="text-sm text-gray-600">{s.email}</p>
                  <div className="mt-1 flex gap-4">
                    <span className="text-xs bg-blue-100 text-blue-800 px-2 py-1 rounded">
                      {s.branch}
                    </span>
                    <span className="text-xs bg-green-100 text-green-800 px-2 py-1 rounded">
                      Section {s.section}
                    </span>
                  </div>
                  {Array.isArray(s.skills) && s.skills.length > 0 && (
                    <div className="mt-2">
                      <h5 className="text-sm font-medium text-gray-700">Skills (latest resume):</h5>
                      <div className="flex flex-wrap gap-2 mt-1">
                        {s.skills.slice(0, 15).map((skill, idx) => (
                          <span key={idx} className="px-2 py-1 bg-purple-100 text-purple-800 text-xs rounded">
                            {skill}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
                <div className="text-right min-w-[180px]">
                  <div className="text-sm text-gray-500 mb-2">ATS Score</div>
                  <div className="text-2xl font-bold text-indigo-600">{s.ats_score ?? '—'}</div>
                  <button
                    onClick={() => deleteStudent(s.id, s.name)}
                    className="mt-2 px-3 py-1 bg-red-600 text-white text-xs rounded hover:bg-red-700 transition-colors"
                  >
                    Delete Student Data
                  </button>
                </div>
              </div>
              {jobs.length > 0 && (
                <div className="mt-4 flex flex-wrap gap-2">
                  <span className="text-sm text-gray-600 mr-2">Compare with job:</span>
                  {jobs.slice(0, 5).map((job) => (
                    <button
                      key={job.id}
                      onClick={() => analyzeJob(job.id)}
                      className="px-3 py-1 bg-blue-600 text-white text-xs rounded hover:bg-blue-700 transition-colors"
                    >
                      {job.title}
                    </button>
                  ))}
                </div>
              )}
            </div>
          ))}
          {students.length === 0 && (
            <div className="p-6 text-gray-500">No students found yet.</div>
          )}
        </div>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-4">
            <h1 className="text-2xl font-bold text-gray-900">Admin Dashboard</h1>
            <div className="flex space-x-4">
              <button
                onClick={() => navigate("/")}
                style={{margin:'5px',padding: '0.5rem 1rem',backgroundColor: '#eb2553ff', color: '#ffffff', borderRadius: '0.25rem',transition: 'background-color 0.2s ease'}}
                className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 transition-colors"
              >
                Home
              </button>
              <button
                onClick={handleLogout}
                style={{margin:'5px',padding: '0.5rem 1rem',backgroundColor: '#eb2550ff', color: '#ffffff', borderRadius: '0.25rem',transition: 'background-color 0.2s ease'}}
                className="px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700 transition-colors"
              >
                Logout
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Navigation */}
      <div className="bg-white border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <nav className="flex space-x-8">
            {[
              { id: "overview", label: "Overview" },
              { id: "jobs", label: "Job Profiles" },
              { id: "students", label: "Students" },
              { id: "visuals", label: "Analytics " },
              { id: "analysis", label: "Job Analysis" }
            ].map((tab) => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                style={{ margin: '10px',padding :'15px',marginRight : '2px'  }}
                className={`py-4 px-1 border-b-2 font-medium text-sm ${
                  activeTab === tab.id
                    ? "border-blue-500  bg-gray-100"
                    : "border-transparent text-white-500 hover:text-gray-700 hover:border-gray-300"
                }`}
              >
                {tab.label}
              </button>
            ))}
          </nav>
        </div>
      </div>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {activeTab === "overview" && renderOverview()}
        {activeTab === "jobs" && renderJobs()}
        {activeTab === "students" && renderStudents()}
        {activeTab === "visuals" && renderAnalyticsVisuals()}
        {activeTab === "analysis" && renderJobAnalysis()}
      </main>
    </div>
  );
}
