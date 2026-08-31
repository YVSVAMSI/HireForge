import re

with open('frontend/src/components/student/StudentDashboard.js.bak', 'r') as f:
    content = f.read()

# I will find the start of the return statement
match = re.search(r'  return \(\s*<div', content)
start_idx = match.start()

# Now I will write the new imports at the top
new_imports = """
import DashboardOverview from "./workspace/DashboardOverview";
import OpportunitiesView from "./workspace/OpportunitiesView";
import ApplicationsView from "./workspace/ApplicationsView";
import ResumeLibraryView from "./workspace/ResumeLibraryView";
"""

header_content = content[:start_idx]
header_content = header_content.replace('import UploadResume from "./UploadResume";', 'import UploadResume from "./UploadResume";' + new_imports)

# Add local applications state
header_content = header_content.replace('const [jobs, setJobs] = useState([]);', 'const [jobs, setJobs] = useState([]);\n  const [applications, setApplications] = useState([]);\n')

# Define the new return UI
new_return = """  return (
    <div className="min-h-screen bg-slate-50 flex flex-col relative overflow-hidden font-sans">
      {toast.show && (
        <div className={`fixed top-4 right-4 z-50 px-6 py-4 rounded-xl shadow-lg border anim-fade-in ${toast.type === "error" ? "bg-red-50 text-red-900 border-red-200" : "bg-emerald-50 text-emerald-900 border-emerald-200"}`}>
          <div className="flex items-center gap-3">
            <div className="text-sm font-bold tracking-tight">{toast.message}</div>
          </div>
        </div>
      )}

      {/* Modern Header */}
      <header className="bg-white border-b border-slate-200/60 sticky top-0 z-30">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 bg-blue-600 rounded-xl flex items-center justify-center text-white font-black text-sm">
              CP
            </div>
            <span className="font-black text-slate-900 tracking-tight text-lg">Career Co-Pilot</span>
          </div>

          <div className="flex items-center gap-4">
            <div className="relative">
              <button 
                onClick={() => setShowProfileDropdown(!showProfileDropdown)}
                className="flex items-center gap-2 p-1.5 pr-3 hover:bg-slate-50 rounded-full border border-slate-200/60 transition-colors"
              >
                <div className="w-8 h-8 bg-blue-100 text-blue-700 rounded-full flex items-center justify-center font-bold text-xs">
                  {profile?.name?.slice(0, 2).toUpperCase() || "ST"}
                </div>
                <span className="text-xs font-bold text-slate-700 hidden sm:block">{profile?.name || "Student"}</span>
              </button>
              
              {showProfileDropdown && (
                <div className="absolute right-0 mt-2 w-56 bg-white rounded-2xl shadow-xl border border-slate-200/60 py-2 z-50 anim-fade-in">
                  <div className="px-4 py-2 border-b border-slate-100 mb-2">
                    <p className="text-sm font-bold text-slate-900">{profile?.name}</p>
                    <p className="text-[10px] text-slate-500 font-semibold truncate">{profile?.email}</p>
                  </div>
                  <div className="px-2">
                    <button 
                      onClick={() => {
                        setShowProfileDropdown(false);
                        logout();
                      }}
                      className="w-full text-left text-xs font-bold text-slate-600 hover:text-slate-900 hover:bg-slate-50 px-2.5 py-2 rounded-lg transition-colors flex items-center gap-2"
                    >
                      <svg className="w-3.5 h-3.5" fill="none" stroke="currentColor" strokeWidth="2.5" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1" /></svg>
                      Sign out
                    </button>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      </header>

      {/* Main Grid Layout */}
      <div className="max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8 flex-1 flex flex-col md:flex-row gap-8 font-sans">
        
        {/* Left Navigation Bar (Collapsible) */}
        <aside className={`flex flex-col gap-4 transition-all duration-300 ${sidebarCollapsed ? "w-full md:w-16" : "w-full md:w-64"}`}>
          <nav className="flex flex-row md:flex-col overflow-x-auto md:overflow-visible gap-1 bg-white p-1.5 rounded-2xl border border-slate-200/60 shadow-sm relative">
            {[
              { id: "overview", label: "Command Center" },
              { id: "opportunities", label: "Opportunities" },
              { id: "applications", label: "My Applications" },
              { id: "interviews", label: "Interview Practice" },
              { id: "resumes", label: "My Resumes" }
            ].map(tab => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`relative flex items-center gap-3 px-3.5 py-3 rounded-xl text-left transition-all group overflow-hidden whitespace-nowrap ${
                  activeTab === tab.id 
                    ? "bg-slate-900 text-white font-bold shadow-sm" 
                    : "text-slate-500 font-semibold hover:bg-slate-50 hover:text-slate-900"
                }`}
              >
                {!sidebarCollapsed && <span className="text-xs">{tab.label}</span>}
              </button>
            ))}
          </nav>
        </aside>

        {/* Main Content Area */}
        <main className="flex-1 min-w-0 pb-20">
          {activeTab === "overview" && (
            <DashboardOverview profile={profile} jobs={jobs} applications={applications} setActiveTab={setActiveTab} />
          )}

          {activeTab === "opportunities" && (
            <OpportunitiesView jobs={jobs} profile={profile} onApply={(app) => {
               setApplications(prev => [...prev, { ...app, id: Date.now().toString() }]);
            }} setActiveTab={setActiveTab} />
          )}

          {activeTab === "applications" && (
            <ApplicationsView applications={applications} setActiveTab={setActiveTab} />
          )}

          {activeTab === "resumes" && (
            <ResumeLibraryView profile={profile} applications={applications} />
          )}

          {activeTab === "interviews" && (
            <div className="flex flex-col gap-6 anim-fade-in font-sans">
              <div className="border-b border-slate-200/60 pb-6">
                <h1 className="text-2xl font-black text-slate-900 tracking-tight">Technical Interview Practice</h1>
                <p className="text-sm font-semibold text-slate-500 mt-2">
                  Prepare for your upcoming rounds based on actual JD gaps.
                </p>
              </div>
              <div className="bg-white border border-slate-200/60 rounded-2xl p-6 shadow-sm flex flex-col gap-5">
                 {!interviewActive ? (
                   <div className="text-center py-12">
                     <div className="w-16 h-16 bg-blue-50 border border-blue-100 rounded-2xl flex items-center justify-center mx-auto mb-4 text-2xl">
                       🎤
                     </div>
                     <h3 className="text-lg font-bold text-slate-900 mb-2">Ready to practice?</h3>
                     <p className="text-sm text-slate-500 max-w-sm mx-auto mb-6">We will ask you questions focused on your identified skill gaps (e.g. System Design, Redis).</p>
                     <button onClick={handleStartInterview} disabled={loading} className="px-6 py-3 bg-slate-900 text-white rounded-xl font-bold shadow-sm">
                       {loading ? "Preparing Session..." : "Start Practice Session"}
                     </button>
                   </div>
                 ) : (
                    <div className="flex flex-col gap-6">
                      <div className="bg-blue-50/50 border border-blue-100 rounded-2xl p-6 relative">
                        <div className="flex justify-between items-start mb-4">
                          <span className="text-[10px] font-extrabold text-blue-600 uppercase tracking-wider bg-blue-100/50 px-2.5 py-1 rounded-md">
                            Question {currentQuestionIdx + 1} of {interviewQuestions.length}
                          </span>
                        </div>
                        <h4 className="text-base font-extrabold text-slate-900 leading-relaxed">
                          {interviewQuestions[currentQuestionIdx].question}
                        </h4>
                        <p className="text-[10px] text-slate-400 mt-1.5 font-bold uppercase tracking-wider font-sans">Topic Focus: {interviewQuestions[currentQuestionIdx].skill}</p>
                      </div>

                      <div className="flex flex-col gap-2">
                        <label className="text-[10px] font-extrabold text-slate-450 uppercase tracking-wider font-sans">Your Answer</label>
                        <textarea
                          rows="4"
                          placeholder="Type your response here..."
                          value={answers[interviewQuestions[currentQuestionIdx].id] || ""}
                          onChange={(e) => setAnswers(prev => ({ ...prev, [interviewQuestions[currentQuestionIdx].id]: e.target.value }))}
                          className="w-full p-3 border border-slate-200 rounded-xl text-sm leading-relaxed"
                        ></textarea>
                      </div>

                      {evaluations[interviewQuestions[currentQuestionIdx].id] && (
                        <div className="bg-slate-50/50 border border-slate-200/80 rounded-xl p-4.5 text-xs leading-relaxed space-y-3 font-sans">
                          <div className="flex items-center gap-2">
                            <span className="font-bold text-slate-500 uppercase text-[9px] tracking-wide">Evaluation Score:</span>
                            <span className="bg-blue-50 text-blue-800 font-extrabold px-2.5 py-0.5 rounded border border-blue-200/30">
                              {evaluations[interviewQuestions[currentQuestionIdx].id].score}/100
                            </span>
                          </div>
                          <div className="text-slate-650 font-semibold"><strong className="text-slate-800">Feedback:</strong> {evaluations[interviewQuestions[currentQuestionIdx].id].feedback}</div>
                          
                          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 mt-1 text-[11px]">
                            <div className="bg-white p-2.5 rounded-lg border border-slate-200/50">
                              <strong className="text-emerald-700 block mb-1">Strengths:</strong>
                              <ul className="space-y-1 text-slate-600 font-medium">
                                {evaluations[interviewQuestions[currentQuestionIdx].id].strengths?.map((s, i) => <li key={i}>✓ {s}</li>)}
                              </ul>
                            </div>
                            <div className="bg-white p-2.5 rounded-lg border border-slate-200/50">
                              <strong className="text-amber-700 block mb-1">Needs Improvement:</strong>
                              <ul className="space-y-1 text-slate-600 font-medium">
                                {evaluations[interviewQuestions[currentQuestionIdx].id].improvements?.map((s, i) => <li key={i}>• {s}</li>)}
                              </ul>
                            </div>
                          </div>
                        </div>
                      )}

                      <div className="flex justify-between items-center mt-2 font-sans">
                        <button
                          onClick={() => handleSubmitAnswer(
                            interviewQuestions[currentQuestionIdx].id,
                            interviewQuestions[currentQuestionIdx].question,
                            answers[interviewQuestions[currentQuestionIdx].id] || "",
                            interviewQuestions[currentQuestionIdx].skill,
                            interviewQuestions[currentQuestionIdx].type
                          )}
                          className="px-4 py-2.5 text-xs font-bold bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl shadow-sm transition-all"
                        >
                          ✓ Submit for Assessment
                        </button>

                        <div className="flex gap-2">
                          <button
                            onClick={() => setCurrentQuestionIdx(prev => Math.max(0, prev - 1))}
                            disabled={currentQuestionIdx === 0}
                            className="px-3.5 py-2 text-xs border border-slate-200 rounded-xl hover:bg-slate-50 font-bold disabled:opacity-40"
                          >
                            Prev
                          </button>
                          {currentQuestionIdx < interviewQuestions.length - 1 ? (
                            <button
                              onClick={() => setCurrentQuestionIdx(prev => prev + 1)}
                              className="px-3.5 py-2 text-xs bg-slate-900 text-white hover:bg-slate-800 rounded-xl font-bold"
                            >
                              Next
                            </button>
                          ) : (
                            <button
                              onClick={handleFinishInterview}
                              className="px-4 py-2.5 text-xs bg-blue-600 text-white hover:bg-blue-700 rounded-xl font-bold shadow-sm"
                            >
                              🏁 Finish Session
                            </button>
                          )}
                        </div>
                      </div>
                    </div>
                 )}
              </div>
            </div>
          )}
        </main>
      </div>
    </div>
  );
}
"""

with open('frontend/src/components/student/StudentDashboard.js', 'w') as f:
    f.write(header_content + new_return)

print("Dashboard regenerated successfully.")
