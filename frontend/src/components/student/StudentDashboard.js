import React, { useState, useEffect, useRef } from "react";
import UploadResume from "./UploadResume";
import OverviewView from "./workspace/OverviewView";
import OpportunitiesView from "./workspace/OpportunitiesView";
import ApplicationsView from "./workspace/ApplicationsView";
import PreparationView from "./workspace/PreparationView";
import ProgressView from "./workspace/ProgressView";

import { useAuth } from "../../context/AuthContext";
import client from "../../api/client";


export default function StudentDashboard() {
  const { user, logout } = useAuth();
  const [profile, setProfile] = useState(null);
  const [activeTab, setActiveTab] = useState("overview");
  const [toast, setToast] = useState({ show: false, message: "", type: "info" });
  const [loading, setLoading] = useState(false);
  
  // Dashboard Specific States
  const [jobs, setJobs] = useState([]);
  const [applications, setApplications] = useState([]);
  const [notifications, setNotifications] = useState([]);
  const [unreadCount, setUnreadCount] = useState(0);

  const [selectedJob, setSelectedJob] = useState(null);
  const [matchResult, setMatchResult] = useState(null);
  const [optimizing, setOptimizing] = useState(false);
  const [optimizedResume, setOptimizedResume] = useState(null);
  const [targetRole, setTargetRole] = useState("");
  
  // Learning Roadmap State
  const [roadmap, setRoadmap] = useState(null);
  const [learningPath, setLearningPath] = useState(null);
  
  // Interview States
  const [interviewRole, setInterviewRole] = useState("Software Engineer");
  const [interviewQuestions, setInterviewQuestions] = useState([]);
  const [currentQuestionIdx, setCurrentQuestionIdx] = useState(0);
  const [answers, setAnswers] = useState({});
  const [evaluations, setEvaluations] = useState({});
  const [interviewActive, setInterviewActive] = useState(false);
  const [interviewStats, setInterviewStats] = useState(null);
  
  // GitHub State
  const [githubUsername, setGithubUsername] = useState("");
  const [githubAnalysis, setGithubAnalysis] = useState(null);
  
  // Chat Bot States
  const [chatMessage, setChatMessage] = useState("");
  const [chatHistory, setChatHistory] = useState([]);
  const [chatLoading, setChatLoading] = useState(false);
  const chatEndRef = useRef(null);

  // UI Redesign Specific States
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [showNotifications, setShowNotifications] = useState(false);
  const [showProfileDropdown, setShowProfileDropdown] = useState(false);

  const API_BASE = process.env.REACT_APP_API_URL || "http://127.0.0.1:8000/api";

  const showToast = (message, type = "info") => {
    setToast({ show: true, message, type });
    setTimeout(() => setToast({ show: false, message: "", type: "info" }), 4000);
  };

  useEffect(() => {
    fetchProfileData();
    fetchJobs();
    fetchApplications();
    fetchNotifications();
  }, []);

  useEffect(() => {
    if (chatEndRef.current) {
      chatEndRef.current.scrollIntoView({ behavior: "smooth" });
    }
  }, [chatHistory]);

  const handleLogout = () => {
    if (onReset) {
      onReset();
    }
  };

  const fetchProfileData = async () => {
    setLoading(true);
    try {
      const res = await client.get(`/student/me`);
      if (res.status === 200) {
        const data = res.data;
        setProfile(data);
        if (data.has_resume) {
          setGithubUsername(data.github_analysis?.username || data.structured_profile?.github_username || "");
          setGithubAnalysis(data.github_analysis || null);
          setInterviewStats(data.interview_stats || null);
          // Fetch roadmap automatically
          fetchRoadmap();
        }
      } else {
        showToast("Failed to fetch student profile", "error");
      }
    } catch (err) {
      showToast("Error connecting to server", "error");
    } finally {
      setLoading(false);
    }
  };

  const fetchJobs = async () => {
    try {
      const res = await client.get(`/jobs/feed`);
      if (res.status === 200) {
        setJobs(res.data || []);
      }
    } catch (err) {
      console.error("Failed to fetch jobs", err);
    }
  };

  const fetchApplications = async () => {
    try {
      const res = await client.get(`/applications/me`);
      if (res.status === 200) {
        const normalized = (res.data || []).map((app) => ({
          ...app,
          jobId: app.job_id,
          dateApplied: (app.created_at || "").split("T")[0] || new Date().toISOString().split("T")[0],
          resumeUsed: app.resume_mode,
          fitScore: Math.round(app.match_score ?? app.ats_score ?? 0),
          missingSkills: app.missing_skills || [],
        }));
        setApplications(normalized);
      }
    } catch (err) {
      console.error("Failed to fetch applications", err);
    }
  };

  const fetchNotifications = async () => {
    try {
      const res = await client.get(`/notifications`);
      if (res.status === 200) {
        setNotifications(res.data.notifications || []);
        setUnreadCount(res.data.unread_count || 0);
      }
    } catch (err) {
      console.error("Failed to fetch notifications", err);
    }
  };

  const handleMarkNotificationRead = async (notif) => {
    try {
      if (!notif.read) {
        await client.patch(`/notifications/${notif.id}/read`);
        setNotifications((prev) =>
          prev.map((n) => (n.id === notif.id ? { ...n, read: true } : n))
        );
        setUnreadCount((prev) => Math.max(0, prev - 1));
      }
      setShowNotifications(false);
      if (notif.type === "new_eligible_drive") {
        setActiveTab("opportunities");
      } else if (notif.type === "round_update") {
        setActiveTab("applications");
      }
    } catch (err) {
      console.error("Failed to mark notification read", err);
    }
  };

  const fetchRoadmap = async (jobId = null) => {
    try {
      const url = jobId ? `${API_BASE}/roadmap?job_id=${jobId}` : `${API_BASE}/roadmap`;
      const res = await client.get(jobId ? `/roadmap?job_id=${jobId}` : `/roadmap`);
      if (res.status === 200) {
        const data = res.data;
        setRoadmap(data.weekly_plan);
        setLearningPath(data.learning_path);
      }
    } catch (err) {
      console.error("Failed to fetch roadmap", err);
    }
  };

  const handleUploaded = (profileData) => {
    setProfile(profileData);
    showToast("Resume parsed and profile updated!", "success");
    fetchProfileData();
  };

  const handleClearProfile = async () => {
    if (!confirm("Are you sure you want to permanently delete all profile data? This will clear everything from the dashboard. This cannot be undone.")) return;
    
    setLoading(true);
    try {
      const res = await client.delete(`/jobs/students/me`);
      if (res.status === 200) {
        setProfile(null);
        setRoadmap(null);
        setLearningPath(null);
        setGithubAnalysis(null);
        setInterviewStats(null);
        showToast("Profile data permanently cleared", "success");
        if (onReset) onReset();
      } else {
        showToast("Failed to clear profile", "error");
      }
    } catch (err) {
      showToast("Error clearing profile data", "error");
    } finally {
      setLoading(false);
    }
  };

  // Job Match Action
  const handleJobMatch = async (jobId) => {
    setLoading(true);
    try {
      const res = await client.post(`/jobs/${jobId}/match`);
      if (res.status === 200) {
        const data = res.data;
        setMatchResult(data);
        showToast("Semantic match analysis completed!", "success");
        // Update roadmap for this job context
        fetchRoadmap(jobId);
      } else {
        showToast("Failed to run match", "error");
      }
    } catch (err) {
      showToast("Server error during match analysis", "error");
    } finally {
      setLoading(false);
    }
  };

  // Resume Rewrite Action
  const handleOptimizeResume = async () => {
    if (!targetRole) {
      showToast("Please enter a target role", "warning");
      return;
    }
    setOptimizing(true);
    try {
      const res = await client.post(`/resume/optimize`, { target_role: targetRole });
      if (res.status === 200) {
        const data = res.data;
        setOptimizedResume(data);
        showToast("Resume optimization recommendations generated!", "success");
      } else {
        showToast("Failed to optimize resume", "error");
      }
    } catch (err) {
      showToast("Server error during optimization", "error");
    } finally {
      setOptimizing(false);
    }
  };

  // Roadmap Progress Toggle
  const handleToggleWeek = async (weekNum, completed) => {
    try {
      const res = await client.post(`/roadmap/progress?week=${weekNum}&completed=${completed}`);
      if (res.status === 200) {
        showToast(`Week ${weekNum} status updated!`, "success");
        // Refetch complete profile to update readiness score
        fetchProfileData();
      }
    } catch (err) {
      showToast("Failed to update progress", "error");
    }
  };

  // GitHub Analysis Action
  const handleGithubConnect = async () => {
    if (!githubUsername) {
      showToast("Please enter a GitHub username", "warning");
      return;
    }
    setLoading(true);
    try {
      const res = await client.post(`/github/analyze`, { username: githubUsername });
      if (res.status === 200) {
        const data = res.data;
        setGithubAnalysis(data.github_analysis);
        showToast("GitHub profile parsed and linked!", "success");
        fetchProfileData();
      } else {
        const errData = res.data;
        showToast(errData.detail || "Failed to analyze GitHub profile", "error");
      }
    } catch (err) {
      showToast("Failed to connect with GitHub API", "error");
    } finally {
      setLoading(false);
    }
  };

  // Mock Interview Actions
  const handleStartMockInterview = async () => {
    setLoading(true);
    try {
      const res = await client.post("/interview/generate", { role: interviewRole, count: 5 });
      if (res.status === 200) {
        const data = res.data;
        setInterviewQuestions(data.questions || []);
        setCurrentQuestionIdx(0);
        setAnswers({});
        setEvaluations({});
        setInterviewActive(true);
        setActiveTab("interviews");
        showToast("Mock interview generated! Answer the questions below.", "success");
      }
    } catch (err) {
      showToast("Failed to generate mock interview questions", "error");
    } finally {
      setLoading(false);
    }
  };

  const handleSubmitAnswer = async (qId, question, text, skill, qtype) => {
    if (!text.trim()) {
      showToast("Please enter your answer", "warning");
      return;
    }
    setLoading(true);
    try {
      const res = await client.post("/interview/evaluate", {
          question_id: qId,
          question: question,
          answer: text,
          skill: skill,
          qtype: qtype
        });
      if (res.status === 200) {
        const evalRes = res.data;
        setEvaluations(prev => ({ ...prev, [qId]: evalRes }));
        showToast("Answer evaluated successfully!", "success");
      }
    } catch (err) {
      showToast("Failed to evaluate answer", "error");
    } finally {
      setLoading(false);
    }
  };

  const handleFinishInterview = async () => {
    const scores = Object.values(evaluations).map(e => e.score);
    if (scores.length === 0) {
      showToast("Please submit at least one answer for evaluation first", "warning");
      return;
    }
    setLoading(true);
    try {
      const res = await client.post("/interview/session/complete", scores);
      if (res.status === 200) {
        const data = res.data;
        setInterviewStats(data.interview_stats);
        setInterviewActive(false);
        showToast("Mock interview session completed & saved!", "success");
        fetchProfileData();
      }
    } catch (err) {
      showToast("Failed to save interview session", "error");
    } finally {
      setLoading(false);
    }
  };

  // Chat Actions
  const handleSendChatMessage = async (e) => {
    if (e) e.preventDefault();
    if (!chatMessage.trim()) return;

    const userMsg = chatMessage;
    setChatMessage("");
    setChatHistory(prev => [...prev, { role: "user", content: userMsg, timestamp: new Date().toISOString() }]);
    setChatLoading(true);

    try {
      const res = await client.post("/assistant/chat", { message: userMsg });
      if (res.status === 200) {
        const data = res.data;
        setChatHistory(prev => [
            ...prev, 
            { 
              role: "assistant", 
              content: data.response, 
              sources: data.sources, 
              suggestions: data.suggestions,
              timestamp: new Date().toISOString() 
            }
          ]);
      } else {
        showToast("Failed to send message", "error");
      }
    } catch (err) {
      showToast("Network error in assistant chat", "error");
    } finally {
      setChatLoading(false);
    }
  };

  const loadChatHistory = async () => {
    try {
      const res = await client.get(`/assistant/history`);
      if (res.status === 200) {
        const data = res.data;
        setChatHistory(data.messages || []);
      }
    } catch (err) {
      console.error("Failed to load chat history", err);
    }
  };

  const getReadinessColor = (score) => {
    if (score >= 80) return "text-emerald-500 stroke-emerald-500 fill-emerald-500/10 border-emerald-500 bg-emerald-50 text-emerald-700";
    if (score >= 60) return "text-amber-500 stroke-amber-500 fill-amber-500/10 border-amber-500 bg-amber-50 text-amber-700";
    if (score >= 40) return "text-orange-500 stroke-orange-500 fill-orange-500/10 border-orange-500 bg-orange-50 text-orange-700";
    return "text-rose-500 stroke-rose-500 fill-rose-500/10 border-rose-500 bg-rose-50 text-rose-700";
  };

  

  return (
    <div className="w-full flex flex-col font-sans">
      
      {/* Secondary Navigation & Notifications Bell */}
      <div className="flex items-center justify-between border-b border-neutral-200 w-full gap-4">
        <nav className="flex gap-2 sm:gap-5 overflow-x-auto pb-[-1px]">
          {[
            { id: "overview", label: "Overview" },
            { id: "opportunities", label: "Opportunities" },
            { id: "applications", label: "Applications" },
            { id: "preparation", label: "Preparation" },
            { id: "progress", label: "Progress" }
          ].map(tab => (
            <button
              key={tab.id}
              onClick={() => { setActiveTab(tab.id); setInterviewActive(false); }}
              className={`relative py-4 px-2 text-sm font-bold whitespace-nowrap transition-colors ${
                activeTab === tab.id || (activeTab === "interviews" && tab.id === "preparation")
                  ? "text-neutral-900 border-b-2 border-neutral-900"
                  : "text-neutral-500 hover:text-neutral-900"
              }`}
            >
              {tab.label}
            </button>
          ))}
        </nav>

        <div className="relative shrink-0">
          <button
            type="button"
            onClick={() => {
              setShowNotifications((prev) => !prev);
              fetchNotifications();
            }}
            aria-label="Notifications"
            className="relative p-2 rounded-full border border-neutral-200 bg-white hover:bg-neutral-50 transition-colors"
          >
            <svg width="18" height="18" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9" />
            </svg>
            {unreadCount > 0 && (
              <span className="absolute -top-1 -right-1 min-w-[18px] h-[18px] px-1 rounded-full bg-rose-600 text-white text-[10px] font-bold flex items-center justify-center">
                {unreadCount}
              </span>
            )}
          </button>

          {showNotifications && (
            <div className="absolute right-0 mt-2 w-80 sm:w-96 bg-white border border-neutral-200 rounded-xl shadow-xl z-50 overflow-hidden">
              <div className="px-4 py-3 border-b border-neutral-100 flex items-center justify-between bg-neutral-50">
                <span className="text-xs font-bold uppercase tracking-wider text-neutral-700">
                  Notifications ({unreadCount} unread)
                </span>
                <button
                  type="button"
                  onClick={() => setShowNotifications(false)}
                  className="text-xs text-neutral-500 hover:text-neutral-900"
                >
                  Close
                </button>
              </div>
              <div className="max-h-80 overflow-y-auto divide-y divide-neutral-100">
                {notifications.length === 0 ? (
                  <div className="p-6 text-center text-sm text-neutral-500">
                    No notifications yet.
                  </div>
                ) : (
                  notifications.map((notif) => (
                    <button
                      key={notif.id}
                      type="button"
                      onClick={() => handleMarkNotificationRead(notif)}
                      className={`w-full text-left p-4 hover:bg-neutral-50 transition-colors flex gap-3 items-start ${
                        notif.read ? "opacity-70 bg-white" : "bg-[#E6FAFA]/40"
                      }`}
                    >
                      <span
                        className={`mt-1.5 w-2 h-2 rounded-full shrink-0 ${
                          notif.read ? "bg-neutral-300" : "bg-[#008080]"
                        }`}
                      />
                      <div className="flex-1 min-w-0">
                        <div className="text-xs font-bold text-neutral-900">
                          {notif.title}
                        </div>
                        <div className="text-xs text-neutral-600 mt-1">
                          {notif.message}
                        </div>
                      </div>
                    </button>
                  ))
                )}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Main Content Area */}
      <main className="w-full pt-4 pb-12">
        {activeTab === "overview" && (
          <OverviewView profile={profile} applications={applications} setActiveTab={setActiveTab} />
        )}

        {activeTab === "opportunities" && (
          <OpportunitiesView
            jobs={jobs}
            applications={applications}
            onApplicationSubmitted={async () => {
              await Promise.all([fetchApplications(), fetchJobs()]);
            }}
            setActiveTab={setActiveTab}
          />
        )}

        {activeTab === "applications" && (
          <ApplicationsView applications={applications} />
        )}

        {activeTab === "preparation" && (
          <PreparationView
            applications={applications}
            setActiveTab={setActiveTab}
            onStartInterview={(skill) => {
              setInterviewQuestions([{id: "q1", question: "Explain a time you used " + skill + " to solve a complex problem.", skill: skill, type: "technical"}]);
              setCurrentQuestionIdx(0);
              setInterviewActive(true);
              setActiveTab("interviews");
            }}
            chatHistory={chatHistory}
            chatMessage={chatMessage}
            setChatMessage={setChatMessage}
            chatLoading={chatLoading}
            onSendChatMessage={handleSendChatMessage}
            onLoadChatHistory={loadChatHistory}
            chatEndRef={chatEndRef}
            interviewRole={interviewRole}
            setInterviewRole={setInterviewRole}
            onGenerateMockInterview={handleStartMockInterview}
            loading={loading}
            roadmap={roadmap}
            onToggleWeek={handleToggleWeek}
            targetRole={targetRole}
            setTargetRole={setTargetRole}
            optimizing={optimizing}
            optimizedResume={optimizedResume}
            onOptimizeResume={handleOptimizeResume}
          />
        )}
        
        {activeTab === "interviews" && (
          <div className="flex flex-col gap-5 anim-fade-in font-sans mt-4">
            <button onClick={() => setActiveTab("preparation")} className="text-sm font-medium text-neutral-500 hover:text-neutral-900 w-max flex items-center gap-2 transition-colors">
              ← Back to Preparation
            </button>
            <div className="border-b border-neutral-200/60 pb-6">
              <h1 className="text-lg font-black text-neutral-900 tracking-tight">Technical Interview Practice</h1>
              <p className="text-sm font-semibold text-neutral-500 mt-2">
                Simulated questions based on your specific profile gaps.
              </p>
            </div>
            
            <div className="bg-white border border-neutral-200/60 rounded-lg p-6 shadow-sm flex flex-col gap-5">
              <div className="flex flex-col gap-5">
                <div className="bg-neutral-50/50 border border-neutral-200 rounded-lg p-5 relative">
                  <div className="flex justify-between items-start mb-4">
                    <span className="text-[10px] font-extrabold text-neutral-600 uppercase tracking-wider bg-neutral-200/50 px-2.5 py-1 rounded-md">
                      Question {currentQuestionIdx + 1} of {interviewQuestions.length}
                    </span>
                  </div>
                  <h4 className="text-lg font-bold text-neutral-900 leading-relaxed">
                    {interviewQuestions[currentQuestionIdx]?.question}
                  </h4>
                  <p className="text-xs text-neutral-500 mt-2 font-bold uppercase tracking-wider font-sans">Topic Focus: {interviewQuestions[currentQuestionIdx]?.skill}</p>
                </div>

                <div className="flex flex-col gap-3">
                  <label className="text-xs font-bold text-neutral-700 uppercase tracking-wider font-sans">Your Answer</label>
                  <textarea
                    rows="5"
                    placeholder="Type your response here..."
                    value={answers[interviewQuestions[currentQuestionIdx]?.id] || ""}
                    onChange={(e) => setAnswers(prev => ({ ...prev, [interviewQuestions[currentQuestionIdx]?.id]: e.target.value }))}
                    className="w-full p-4 border border-neutral-200 rounded-lg text-base leading-relaxed focus:ring-2 focus:ring-neutral-900 focus:outline-none"
                  ></textarea>
                </div>

                {evaluations[interviewQuestions[currentQuestionIdx]?.id] && (
                  <div className="bg-neutral-50 border border-neutral-200/80 rounded-lg p-5 text-sm leading-relaxed space-y-4 font-sans">
                    <div className="flex items-center gap-3">
                      <span className="font-bold text-neutral-500 uppercase text-xs tracking-wide">Evaluation Score:</span>
                      <span className="bg-neutral-200 text-neutral-800 font-extrabold px-3 py-1 rounded">
                        {evaluations[interviewQuestions[currentQuestionIdx]?.id].score}/100
                      </span>
                    </div>
                    <div className="text-neutral-700 font-medium"><strong className="text-neutral-900">Feedback:</strong> {evaluations[interviewQuestions[currentQuestionIdx]?.id].feedback}</div>
                    
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mt-2 text-xs">
                      <div className="bg-white p-4 rounded-lg border border-neutral-200">
                        <strong className="text-emerald-700 block mb-2">Strengths:</strong>
                        <ul className="space-y-1.5 text-neutral-600">
                          {evaluations[interviewQuestions[currentQuestionIdx]?.id].strengths?.map((s, i) => <li key={i}>✓ {s}</li>)}
                        </ul>
                      </div>
                      <div className="bg-white p-4 rounded-lg border border-neutral-200">
                        <strong className="text-amber-700 block mb-2">Needs Improvement:</strong>
                        <ul className="space-y-1.5 text-neutral-600">
                          {evaluations[interviewQuestions[currentQuestionIdx]?.id].improvements?.map((s, i) => <li key={i}>• {s}</li>)}
                        </ul>
                      </div>
                    </div>
                  </div>
                )}

                <div className="flex justify-between items-center mt-4 pt-6 border-t border-neutral-100 font-sans">
                  <button
                    onClick={() => handleSubmitAnswer(
                      interviewQuestions[currentQuestionIdx]?.id,
                      interviewQuestions[currentQuestionIdx]?.question,
                      answers[interviewQuestions[currentQuestionIdx]?.id] || "",
                      interviewQuestions[currentQuestionIdx]?.skill,
                      interviewQuestions[currentQuestionIdx]?.type
                    )}
                    className="px-6 py-3 text-sm font-bold bg-neutral-100 hover:bg-neutral-200 text-neutral-900 rounded-lg transition-colors"
                  >
                    Submit for Feedback
                  </button>

                  <div className="flex gap-3">
                    {currentQuestionIdx > 0 && (
                      <button
                        onClick={() => setCurrentQuestionIdx(prev => Math.max(0, prev - 1))}
                        className="px-4 py-3 text-sm border border-neutral-200 rounded-lg hover:bg-neutral-50 font-bold"
                      >
                        Prev
                      </button>
                    )}
                    {currentQuestionIdx < interviewQuestions.length - 1 ? (
                      <button
                        onClick={() => setCurrentQuestionIdx(prev => Math.min(interviewQuestions.length - 1, prev + 1))}
                        className="px-6 py-3 text-sm bg-neutral-900 text-white hover:bg-neutral-800 rounded-lg font-bold"
                      >
                        Next →
                      </button>
                    ) : (
                      <button
                        onClick={() => {
                          if (Object.keys(evaluations).length > 0) {
                            handleFinishInterview();
                          }
                          setActiveTab("preparation");
                          setInterviewActive(false);
                        }}
                        className="px-6 py-3 text-sm bg-neutral-900 text-white hover:bg-neutral-800 rounded-lg font-bold"
                      >
                        Finish
                      </button>
                    )}
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === "progress" && (
          <ProgressView applications={applications} />
        )}

      </main>
    </div>
  );
}
