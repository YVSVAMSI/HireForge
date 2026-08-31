import React, { useState } from "react";
import client from "../../../api/client";
import UploadResume from "../UploadResume";

export default function OpportunitiesView({ jobs, applications, setApplications, setActiveTab }) {
  const [selectedJob, setSelectedJob] = useState(null);
  const [matchResult, setMatchResult] = useState(null);
  const [resumeMode, setResumeMode] = useState("general");
  const [isAnalyzing, setIsAnalyzing] = useState(false);

  // Determine if already applied
  const existingApp = selectedJob ? applications.find(a => a.jobId === selectedJob.id) : null;

  const handleRunMatch = async (resumeDataToUse = null) => {
    if (!selectedJob) return;
    setIsAnalyzing(true);
    try {
      if (resumeMode === "general") {
        const res = await client.post(`/jobs/${selectedJob.id}/match`);
        setMatchResult(res.data);
      } else {
        if (resumeDataToUse) {
           const score = resumeDataToUse.ats?.score || 85;
           const matched = resumeDataToUse.canonical?.map(s => s.skill).filter(s => selectedJob.required_skills.includes(s)) || [];
           const missing = selectedJob.required_skills.filter(s => !matched.includes(s));
           setMatchResult({
             match_score: score,
             matched_skills: matched,
             missing_skills: missing
           });
        }
      }
    } catch (err) {
      console.error(err);
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleApply = () => {
    const newApp = {
      id: "app_" + Date.now(),
      jobId: selectedJob.id,
      company: selectedJob.company,
      title: selectedJob.title,
      dateApplied: new Date().toISOString().split('T')[0],
      resumeUsed: resumeMode,
      fitScore: Math.round(matchResult.match_score),
      missingSkills: matchResult.missing_skills,
      rounds: [
        { name: "Applied", status: "cleared" },
        { name: "Online Assessment", status: "pending" },
        { name: "Technical Round 1", status: "upcoming" },
        { name: "Technical Round 2", status: "upcoming" },
        { name: "HR", status: "upcoming" },
        { name: "Offer", status: "upcoming" }
      ]
    };
    setApplications(prev => [...prev, newApp]);
    setActiveTab("applications");
  };

  if (selectedJob) {
    return (
      <div className="flex flex-col gap-5 w-full mt-4">
        <button onClick={() => { setSelectedJob(null); setMatchResult(null); }} className="text-sm font-medium text-neutral-500 hover:text-neutral-900 w-max flex items-center gap-2 transition-colors">
          ← Back to Opportunities
        </button>

        <div className="bg-white border border-neutral-200 rounded-lg p-6 shadow-sm">
          <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-5 mb-8 border-b border-neutral-100 pb-8">
            <div>
              <h2 className="text-3xl font-bold text-neutral-900 mb-2">{selectedJob.title}</h2>
              <p className="text-lg text-neutral-600">{selectedJob.company}</p>
            </div>
            <div className="flex flex-col items-end gap-2">
              <span className="text-sm font-bold text-emerald-700 bg-emerald-50 px-4 py-2 rounded-lg border border-emerald-200">
                ✓ Eligible
              </span>
              <span className="text-sm text-neutral-500">Deadline: {new Date(Date.now() + 7*86400000).toLocaleDateString()}</span>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-12">
            <div className="lg:col-span-2 flex flex-col gap-5">
              <div>
                <h3 className="text-sm font-bold tracking-widest text-neutral-400 uppercase mb-4">Job Description</h3>
                <p className="text-lg text-neutral-700 leading-relaxed whitespace-pre-wrap">{selectedJob.description}</p>
              </div>
              
              <div>
                <h3 className="text-sm font-bold tracking-widest text-neutral-400 uppercase mb-4">Required Skills</h3>
                <div className="flex flex-wrap gap-2">
                  {selectedJob.required_skills.map(s => (
                    <span key={s} className="px-3 py-1.5 text-sm font-medium text-neutral-700 bg-neutral-100 rounded-md">
                      {s}
                    </span>
                  ))}
                </div>
              </div>
            </div>

            <div className="lg:col-span-1">
              <div className="bg-neutral-50 border border-neutral-200 rounded-lg p-5">
                <h3 className="text-sm font-bold tracking-widest text-neutral-400 uppercase mb-4">Selection Process</h3>
                <ul className="flex flex-col gap-4">
                  {["Application Review", "Online Assessment", "Technical Round 1", "Technical Round 2", "HR Interview"].map((r, i) => (
                    <li key={i} className="flex items-center gap-4 text-base text-neutral-700">
                      <span className="w-8 h-8 rounded-full bg-white border border-neutral-300 flex items-center justify-center text-sm font-medium text-neutral-500">{i + 1}</span>
                      {r}
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          </div>

          {/* Application Area */}
          <div className="mt-12 pt-8 border-t border-neutral-100">
            <h3 className="text-sm font-bold tracking-widest text-neutral-400 uppercase mb-6">Apply to this Role</h3>
            
            {existingApp ? (
              <div className="p-5 bg-blue-50 border border-blue-200 rounded-lg text-blue-900">
                You have already applied to this role. Check your Applications tab to track progress.
              </div>
            ) : !matchResult ? (
              <div className="flex flex-col gap-5">
                <p className="text-base text-neutral-600">Select the resume you want to use for this application.</p>
                
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <label className={`p-5 rounded-lg border-2 flex items-start gap-4 cursor-pointer transition-all ${resumeMode === "general" ? "border-blue-500 bg-blue-50/30" : "border-neutral-200 hover:border-neutral-300"}`}>
                    <input type="radio" checked={resumeMode === "general"} onChange={() => setResumeMode("general")} className="mt-1" />
                    <div>
                      <div className="text-lg font-bold text-neutral-900">General Resume</div>
                      <div className="text-sm text-neutral-500 mt-1">Use your primary profile resume</div>
                    </div>
                  </label>

                  <div className={`p-5 rounded-lg border-2 flex flex-col gap-4 transition-all ${resumeMode === "specific" ? "border-blue-500 bg-blue-50/30" : "border-neutral-200 hover:border-neutral-300"}`}>
                    <label className="flex items-start gap-4 cursor-pointer">
                      <input type="radio" checked={resumeMode === "specific"} onChange={() => setResumeMode("specific")} className="mt-1" />
                      <div>
                        <div className="text-lg font-bold text-neutral-900">Specific Resume</div>
                        <div className="text-sm text-neutral-500 mt-1">Upload a tailored resume</div>
                      </div>
                    </label>
                    {resumeMode === "specific" && (
                      <div className="ml-8 pt-2">
                        <UploadResume mode="analyze" onDataReceived={handleRunMatch} />
                      </div>
                    )}
                  </div>
                </div>

                {resumeMode === "general" && (
                  <button onClick={() => handleRunMatch()} disabled={isAnalyzing} className="px-8 py-4 bg-neutral-900 text-white rounded-lg font-medium hover:bg-neutral-800 transition-colors w-max text-lg disabled:opacity-50">
                    {isAnalyzing ? "Analyzing Fit..." : "Check Resume Fit →"}
                  </button>
                )}
              </div>
            ) : (
              <div className="flex flex-col gap-5">
                <div className="flex flex-col md:flex-row gap-5 items-start">
                  <div className="p-6 bg-neutral-50 border border-neutral-200 rounded-lg text-center shrink-0 min-w-[200px]">
                    <div className="text-sm font-bold tracking-widest text-neutral-500 uppercase mb-2">Resume Fit</div>
                    <div className="text-5xl font-light text-neutral-900">{Math.round(matchResult.match_score)}%</div>
                  </div>
                  
                  <div className="flex-1 grid grid-cols-1 md:grid-cols-2 gap-5">
                    <div>
                      <h4 className="text-sm font-bold text-neutral-900 mb-3 border-b border-neutral-100 pb-2">Matching Skills</h4>
                      <ul className="space-y-2">
                        {matchResult.matched_skills?.map(s => <li key={s} className="text-base text-emerald-700 flex items-center gap-2"><span className="text-emerald-500">✓</span> {s}</li>)}
                        {!matchResult.matched_skills?.length && <li className="text-sm text-neutral-500">None</li>}
                      </ul>
                    </div>
                    <div>
                      <h4 className="text-sm font-bold text-neutral-900 mb-3 border-b border-neutral-100 pb-2">Missing Skills</h4>
                      <ul className="space-y-2">
                        {matchResult.missing_skills?.map(s => <li key={s} className="text-base text-rose-700 flex items-center gap-2"><span className="text-rose-500">✕</span> {s}</li>)}
                        {!matchResult.missing_skills?.length && <li className="text-sm text-neutral-500">None</li>}
                      </ul>
                    </div>
                  </div>
                </div>
                
                <button onClick={handleApply} className="w-full py-4 bg-blue-600 text-white rounded-lg font-medium hover:bg-blue-700 transition-colors text-lg text-center">
                  Submit Application
                </button>
              </div>
            )}
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-5 w-full mt-4">
      <div className="flex justify-between items-end mb-4">
        <div>
          <h2 className="text-lg font-bold text-neutral-900">College Opportunities</h2>
          <p className="text-base text-neutral-600 mt-1">Jobs and internships posted by your placement cell.</p>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {jobs.map(job => (
          <div 
            key={job.id} 
            onClick={() => setSelectedJob(job)}
            className="bg-white border border-neutral-200 rounded-xl p-6 hover:-translate-y-1 hover:shadow-lg hover:border-blue-300 transition-all cursor-pointer group flex flex-col h-full min-h-[220px]"
          >
            <div className="flex justify-between items-start mb-4">
              <span className="text-[10px] font-bold text-emerald-700 bg-emerald-50 px-2.5 py-1 rounded border border-emerald-200 uppercase tracking-wide">Eligible</span>
              <span className="text-xs font-semibold text-neutral-400">Sep 5, 2026</span>
            </div>
            
            <div className="flex-1 text-left">
              <h3 className="text-lg font-bold text-neutral-900 leading-tight mb-2 group-hover:text-blue-700 transition-colors">{job.title}</h3>
              <p className="text-sm font-medium text-neutral-600 mb-1">{job.company}</p>
              <p className="text-xs text-neutral-500">{job.location}</p>
            </div>
            
            <div className="mt-6 pt-4 border-t border-neutral-100 flex items-center justify-between">
              <span className="text-xs font-bold text-neutral-400 uppercase tracking-wider">View Details</span>
              <span className="w-8 h-8 rounded-full bg-blue-50 text-blue-600 flex items-center justify-center group-hover:bg-blue-600 group-hover:text-white transition-colors">
                →
              </span>
            </div>
          </div>
        ))}
        {jobs.length === 0 && (
          <div className="py-12 text-center text-neutral-500 bg-white border border-neutral-200 rounded-lg">
            No opportunities available right now.
          </div>
        )}
      </div>
    </div>
  );
}
