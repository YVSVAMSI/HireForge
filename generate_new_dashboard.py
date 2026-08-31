import re

# Read the original backup
with open('frontend/src/components/student/StudentDashboard.js.bak', 'r') as f:
    content = f.read()

match = re.search(r'  return \(\s*<div', content)
start_idx = match.start()

new_imports = """
import OverviewView from "./workspace/OverviewView";
import OpportunitiesView from "./workspace/OpportunitiesView";
import ApplicationsView from "./workspace/ApplicationsView";
import PreparationView from "./workspace/PreparationView";
import ProgressView from "./workspace/ProgressView";
"""

header_content = content[:start_idx]
header_content = header_content.replace('import UploadResume from "./UploadResume";', 'import UploadResume from "./UploadResume";' + new_imports)

# Replace state initialization to include applications and remove unused tabs
header_content = header_content.replace('const [jobs, setJobs] = useState([]);', 'const [jobs, setJobs] = useState([]);\n  const [applications, setApplications] = useState(() => {\n    const saved = localStorage.getItem("cp_mock_applications");\n    return saved ? JSON.parse(saved) : [];\n  });\n  useEffect(() => {\n    localStorage.setItem("cp_mock_applications", JSON.stringify(applications));\n  }, [applications]);\n')


# Now create the new return structure that is embedded INTO Workspace.js
new_return = """  return (
    <div className="w-full flex flex-col font-sans">
      
      {/* Secondary Navigation */}
      <nav className="flex gap-2 sm:gap-6 border-b border-neutral-200 w-full overflow-x-auto pb-[-1px]">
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

      {/* Main Content Area */}
      <main className="w-full pt-6 pb-20">
        {activeTab === "overview" && (
          <OverviewView profile={profile} applications={applications} setActiveTab={setActiveTab} />
        )}

        {activeTab === "opportunities" && (
          <OpportunitiesView jobs={jobs} applications={applications} setApplications={setApplications} setActiveTab={setActiveTab} />
        )}

        {activeTab === "applications" && (
          <ApplicationsView applications={applications} setApplications={setApplications} setActiveTab={setActiveTab} />
        )}

        {activeTab === "preparation" && (
          <PreparationView applications={applications} setActiveTab={setActiveTab} onStartInterview={(skill) => {
             setInterviewQuestions([{id: "q1", question: "Explain a time you used " + skill + " to solve a complex problem.", skill: skill, type: "technical"}]);
             setCurrentQuestionIdx(0);
             setInterviewActive(true);
             setActiveTab("interviews");
          }} />
        )}
        
        {activeTab === "interviews" && (
          <div className="flex flex-col gap-6 anim-fade-in font-sans mt-6">
            <button onClick={() => setActiveTab("preparation")} className="text-sm font-medium text-neutral-500 hover:text-neutral-900 w-max flex items-center gap-2 transition-colors">
              ← Back to Preparation
            </button>
            <div className="border-b border-neutral-200/60 pb-6">
              <h1 className="text-2xl font-black text-neutral-900 tracking-tight">Technical Interview Practice</h1>
              <p className="text-sm font-semibold text-neutral-500 mt-2">
                Simulated questions based on your specific profile gaps.
              </p>
            </div>
            
            <div className="bg-white border border-neutral-200/60 rounded-xl p-8 shadow-sm flex flex-col gap-5">
              <div className="flex flex-col gap-6">
                <div className="bg-neutral-50/50 border border-neutral-200 rounded-xl p-6 relative">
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
                    className="w-full p-4 border border-neutral-200 rounded-xl text-base leading-relaxed focus:ring-2 focus:ring-neutral-900 focus:outline-none"
                  ></textarea>
                </div>

                {evaluations[interviewQuestions[currentQuestionIdx]?.id] && (
                  <div className="bg-neutral-50 border border-neutral-200/80 rounded-xl p-6 text-sm leading-relaxed space-y-4 font-sans">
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
                    className="px-6 py-3 text-sm font-bold bg-neutral-100 hover:bg-neutral-200 text-neutral-900 rounded-xl transition-colors"
                  >
                    Submit for Feedback
                  </button>

                  <div className="flex gap-3">
                    {currentQuestionIdx > 0 && (
                      <button
                        onClick={() => setCurrentQuestionIdx(prev => Math.max(0, prev - 1))}
                        className="px-4 py-3 text-sm border border-neutral-200 rounded-xl hover:bg-neutral-50 font-bold"
                      >
                        Prev
                      </button>
                    )}
                    <button
                      onClick={() => {
                        setActiveTab("preparation");
                        setInterviewActive(false);
                      }}
                      className="px-6 py-3 text-sm bg-neutral-900 text-white hover:bg-neutral-800 rounded-xl font-bold"
                    >
                      Finish
                    </button>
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
"""

with open('frontend/src/components/student/StudentDashboard.js', 'w') as f:
    f.write(header_content + new_return)

print("Dashboard regenerated successfully.")
