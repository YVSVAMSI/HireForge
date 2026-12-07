import React, { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import client from "../api/client";
import { useAuth } from "../context/AuthContext";
import { C, FONT, card, btn } from "../components/ui/DS";

export default function Home() {
  const { user } = useAuth();
  const navigate = useNavigate();

  // Authenticated Student State: Eligible placements + Job-specific skill gap analysis
  const [eligibleJobs, setEligibleJobs] = useState([]);
  const [selectedJobId, setSelectedJobId] = useState("");
  const [prepContext, setPrepContext] = useState(null);
  const [loadingJobs, setLoadingJobs] = useState(false);
  const [loadingAnalysis, setLoadingAnalysis] = useState(false);
  const [error, setError] = useState("");
  const [snapshotFile, setSnapshotFile] = useState(null);
  const [snapshotAnalyzing, setSnapshotAnalyzing] = useState(false);
  const [snapshotResult, setSnapshotResult] = useState(null);
  const [snapshotError, setSnapshotError] = useState("");

  useEffect(() => {
    if (!user || user.role === "admin") return;

    const loadEligible = async () => {
      setLoadingJobs(true);
      setError("");
      try {
        const res = await client.get("/placements/eligible");
        const list = res.data || [];
        setEligibleJobs(list);
        if (list.length > 0) {
          setSelectedJobId(list[0].id);
        }
      } catch (err) {
        setError("Could not load eligible placement drives.");
      } finally {
        setLoadingJobs(false);
      }
    };
    loadEligible();
  }, [user]);

  useEffect(() => {
    if (!user || user.role === "admin" || !selectedJobId) {
      setPrepContext(null);
      return;
    }

    const loadGapAnalysis = async () => {
      setLoadingAnalysis(true);
      try {
        const res = await client.get(`/preparation/${selectedJobId}/context`);
        setPrepContext(res.data);
      } catch (err) {
        console.error("Failed to load skill gap analysis:", err);
        setPrepContext(null);
      } finally {
        setLoadingAnalysis(false);
      }
    };
    loadGapAnalysis();
  }, [user, selectedJobId]);

  // Logged-in Student Home: Job-Specific Preparation Overview
  if (user && user.role !== "admin") {
    const selectedJob =
      prepContext?.job || eligibleJobs.find((j) => j.id === selectedJobId);
    const matchingSkills = prepContext?.matching_skills || [];
    const missingSkills = prepContext?.missing_skills || [];
    const skillsToImprove = prepContext?.skills_to_improve || [];
    const recommendations = prepContext?.recommendations || [];

    return (
      <div className="min-h-screen bg-[#FAFAFA] py-10 px-6">
        <div className="max-w-6xl mx-auto space-y-8">
          {/* Header */}
          <div className="flex flex-col md:flex-row md:items-end justify-between gap-4 border-b border-[#EAEAEA] pb-6">
            <div>
              <span className="inline-block text-[11px] font-bold uppercase tracking-widest text-[#008080] bg-[#E6FAFA] px-3 py-1 rounded-full mb-2">
                Job-Specific Preparation Overview
              </span>
              <h1 className="text-3xl font-bold tracking-tight text-[#111111]">
                Welcome back, {user.name.split(" ")[0]}
              </h1>
              <p className="text-neutral-600 mt-1">
                Select an eligible placement drive posted by your admin to inspect your real skill gaps and start preparing.
              </p>
            </div>
            {selectedJob && (
              <button
                type="button"
                onClick={() => navigate(`/preparation?jobId=${selectedJob.id}`)}
                className="shrink-0 px-7 py-3.5 rounded-xl bg-[#111111] text-white font-bold hover:bg-neutral-800 transition-colors text-sm"
              >
                Prepare Now →
              </button>
            )}
          </div>

          {error && (
            <div className="p-4 bg-rose-50 border border-rose-200 rounded-xl text-rose-800 text-sm">
              {error}
            </div>
          )}

          {/* Eligible Target Role Selector */}
          <div className="bg-white border border-[#EAEAEA] rounded-2xl p-6 shadow-sm space-y-5">
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
              <div>
                <h2 className="text-lg font-bold text-[#111111]">
                  Target Role (Eligible Placement Drives)
                </h2>
                <p className="text-xs text-neutral-500 mt-0.5">
                  Showing only drives where you satisfy the admin's CGPA, 10th/12th, branch, and backlog criteria.
                </p>
              </div>
              {eligibleJobs.length > 0 && (
                <select
                  value={selectedJobId}
                  onChange={(e) => setSelectedJobId(e.target.value)}
                  className="px-4 py-2.5 rounded-xl border border-neutral-300 bg-neutral-50 font-semibold text-sm text-[#111111] focus:outline-none focus:border-black"
                >
                  {eligibleJobs.map((job) => (
                    <option key={job.id} value={job.id}>
                      {job.company} — {job.title}
                    </option>
                  ))}
                </select>
              )}
            </div>

            {loadingJobs ? (
              <div className="py-8 text-center text-sm text-neutral-500">
                Loading eligible placements...
              </div>
            ) : eligibleJobs.length === 0 ? (
              <div className="py-8 text-center space-y-3 bg-neutral-50 rounded-xl border border-neutral-200">
                <div className="font-semibold text-neutral-800">
                  No eligible placement drives found for your profile yet.
                </div>
                <p className="text-xs text-neutral-500 max-w-md mx-auto">
                  Check your academic profile (CGPA, 10th%, 12th%, Branch) or browse all drives in your Workspace.
                </p>
                <div className="flex justify-center gap-3 pt-2">
                  <button
                    type="button"
                    onClick={() => navigate("/profile")}
                    className="px-4 py-2 rounded-lg bg-[#111111] text-white text-xs font-bold"
                  >
                    Check Academic Profile
                  </button>
                  <button
                    type="button"
                    onClick={() => navigate("/workspace")}
                    className="px-4 py-2 rounded-lg border border-neutral-300 bg-white text-xs font-bold"
                  >
                    Open Workspace
                  </button>
                </div>
              </div>
            ) : (
              selectedJob && (
                <div className="border-t border-neutral-100 pt-5 space-y-5">
                  <div className="flex flex-col md:flex-row justify-between items-start gap-4">
                    <div>
                      <div className="flex items-center gap-2.5 flex-wrap">
                        <h3 className="text-xl font-bold text-[#111111]">
                          {selectedJob.title}
                        </h3>
                        <span className="text-[11px] font-bold px-2.5 py-0.5 rounded bg-emerald-50 text-emerald-700 border border-emerald-200">
                          ✓ Eligible
                        </span>
                      </div>
                      <div className="text-sm text-neutral-600 mt-1">
                        {selectedJob.company}
                        {selectedJob.location ? ` · ${selectedJob.location}` : ""}
                        {selectedJob.deadline ? ` · Deadline: ${selectedJob.deadline}` : ""}
                      </div>
                    </div>

                    <button
                      type="button"
                      onClick={() => navigate(`/preparation?jobId=${selectedJob.id}`)}
                      className="px-6 py-2.5 rounded-xl bg-[#008080] text-white text-sm font-bold hover:opacity-90 transition-opacity"
                    >
                      Prepare for {selectedJob.company} →
                    </button>
                  </div>

                  {selectedJob.required_skills?.length > 0 && (
                    <div>
                      <div className="text-xs font-bold uppercase tracking-wider text-neutral-400 mb-2">
                        Required Skills
                      </div>
                      <div className="flex flex-wrap gap-1.5">
                        {selectedJob.required_skills.map((skill) => (
                          <span
                            key={skill}
                            className="px-2.5 py-1 rounded-md bg-neutral-100 text-neutral-800 text-xs font-medium"
                          >
                            {skill}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}

                  <div>
                    <div className="text-xs font-bold uppercase tracking-wider text-neutral-400 mb-2">
                      Job Description Summary
                    </div>
                    <p className="text-sm text-neutral-700 bg-neutral-50 border border-neutral-200 rounded-xl p-4 whitespace-pre-wrap line-clamp-5">
                      {selectedJob.jd_text || selectedJob.description || "No detailed description provided."}
                    </p>
                  </div>
                </div>
              )
            )}
          </div>

          {/* Real Skill Gap Analysis & Recommendations */}
          {selectedJob && (
            <div className="bg-white border border-[#EAEAEA] rounded-2xl p-6 shadow-sm space-y-6">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-neutral-100 pb-4">
                <div>
                  <h2 className="text-lg font-bold text-[#111111]">
                    Skill Gap Analysis — {selectedJob.company} ({selectedJob.title})
                  </h2>
                  <p className="text-xs text-neutral-500">
                    Direct comparison between your uploaded resume/profile and this placement drive's requirements.
                  </p>
                </div>
                {prepContext && (
                  <span className="text-xs font-bold px-3 py-1 rounded-full bg-neutral-100 text-neutral-800">
                    JD ATS Score: {prepContext.ats_score}/100
                  </span>
                )}
              </div>

              {loadingAnalysis ? (
                <div className="py-8 text-center text-sm text-neutral-500">
                  Analyzing your profile against {selectedJob.company}'s requirements...
                </div>
              ) : prepContext ? (
                <>
                  {!prepContext.has_resume && (
                    <div className="p-4 bg-amber-50 border border-amber-200 rounded-xl text-amber-900 text-xs">
                      You haven't uploaded a primary resume yet — upload one below or in Profile so skill matching reflects all your skills.
                    </div>
                  )}

                  <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
                    <div className="p-4 rounded-xl bg-emerald-50/40 border border-emerald-200">
                      <div className="text-xs font-bold uppercase text-emerald-700 mb-2">
                        Matching Skills ({matchingSkills.length})
                      </div>
                      <ul className="space-y-1.5 text-sm text-emerald-900">
                        {matchingSkills.map((s) => (
                          <li key={s}>✓ {s}</li>
                        ))}
                        {matchingSkills.length === 0 && (
                          <li className="text-xs text-neutral-500">None identified yet</li>
                        )}
                      </ul>
                    </div>

                    <div className="p-4 rounded-xl bg-rose-50/40 border border-rose-200">
                      <div className="text-xs font-bold uppercase text-rose-700 mb-2">
                        Missing Skills ({missingSkills.length})
                      </div>
                      <ul className="space-y-1.5 text-sm text-rose-900">
                        {missingSkills.map((s) => (
                          <li key={s}>✕ {s}</li>
                        ))}
                        {missingSkills.length === 0 && (
                          <li className="text-xs text-emerald-700">No missing required skills</li>
                        )}
                      </ul>
                    </div>

                    <div className="p-4 rounded-xl bg-amber-50/40 border border-amber-200">
                      <div className="text-xs font-bold uppercase text-amber-800 mb-2">
                        Skills Requiring Improvement ({skillsToImprove.length})
                      </div>
                      <ul className="space-y-1.5 text-sm text-amber-900">
                        {skillsToImprove.map((s) => (
                          <li key={s}>→ {s}</li>
                        ))}
                        {skillsToImprove.length === 0 && (
                          <li className="text-xs text-neutral-500">None flagged</li>
                        )}
                      </ul>
                    </div>
                  </div>

                  <div>
                    <h3 className="text-xs font-bold uppercase tracking-wider text-neutral-500 mb-3">
                      Improvement Recommendations for {selectedJob.company}
                    </h3>
                    <ul className="space-y-2 text-sm text-neutral-700 list-disc pl-5">
                      {recommendations.map((rec, i) => (
                        <li key={i}>{rec}</li>
                      ))}
                      {recommendations.length === 0 && (
                        <li>Open Preparation to study core concepts and practice with the Gemini AI Mentor.</li>
                      )}
                    </ul>
                  </div>

                  <div className="pt-2 flex flex-wrap justify-between items-center gap-4 border-t border-neutral-100">
                    <div className="text-xs text-neutral-500">
                      Ready to start? Your roadmap and Gemini AI Mentor will open with this exact drive loaded.
                    </div>
                    <button
                      type="button"
                      onClick={() => navigate(`/preparation?jobId=${selectedJob.id}`)}
                      className="px-8 py-3.5 rounded-xl bg-[#111111] text-white font-bold hover:bg-neutral-800 transition-colors text-sm"
                    >
                      Prepare Now →
                    </button>
                  </div>
                </>
              ) : null}
            </div>
          )}

          {/* Last Card: Extract Everything & Google-Style ATS Evaluation */}
          <div className="bg-white border border-[#EAEAEA] rounded-2xl p-6 shadow-sm space-y-5">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <div>
                <h3 className="text-base font-bold text-[#111111]">
                  Resume Skill Extractor &amp; Google-Style ATS Check
                </h3>
                <p className="text-xs text-neutral-500 mt-0.5">
                  Upload any resume (PDF/DOCX) to extract skills, education, projects, experience, and compute a Google-rubric ATS score
                  {selectedJob ? ` evaluated against ${selectedJob.company}'s JD` : ""}. Your stored profile is not overwritten.
                </p>
              </div>
              <label className="cursor-pointer shrink-0 px-4 py-2.5 rounded-xl bg-[#111111] text-white text-xs font-bold hover:bg-neutral-800 transition-colors">
                {snapshotAnalyzing ? "Analyzing Resume..." : snapshotFile ? `Re-upload (${snapshotFile.name})` : "Upload Resume (PDF / DOCX)"}
                <input
                  type="file"
                  accept=".pdf,.doc,.docx"
                  className="hidden"
                  onChange={async (e) => {
                    const file = e.target.files?.[0];
                    if (!file) return;
                    setSnapshotFile(file);
                    setSnapshotError("");
                    setSnapshotAnalyzing(true);
                    try {
                      const fd = new FormData();
                      fd.append("file", file);
                      if (selectedJobId) fd.append("job_id", selectedJobId);
                      const res = await client.post("/analyze_resume", fd);
                      setSnapshotResult(res.data);
                    } catch (err) {
                      setSnapshotError(err.response?.data?.detail || "Failed to analyze resume.");
                    } finally {
                      setSnapshotAnalyzing(false);
                    }
                  }}
                />
              </label>
            </div>

            {snapshotError && (
              <div className="p-3 bg-rose-50 border border-rose-200 rounded-xl text-xs text-rose-800 font-medium">
                {snapshotError}
              </div>
            )}

            {snapshotResult && (
              <div className="border-t border-neutral-100 pt-5 space-y-5">
                {/* Score & Google Breakdown */}
                <div className="flex flex-col md:flex-row gap-5 items-start">
                  <div className="p-5 rounded-xl bg-neutral-50 border border-neutral-200 text-center min-w-[180px] shrink-0">
                    <div className="text-[11px] font-bold uppercase tracking-wider text-neutral-500 mb-1">
                      Google-Style ATS Score
                    </div>
                    <div className="text-4xl font-bold text-[#111111]">
                      {snapshotResult.ats?.score ?? 0}
                      <span className="text-base font-normal text-neutral-400">/100</span>
                    </div>
                    <div className="text-[11px] text-[#008080] font-semibold mt-1">
                      {snapshotResult.ats?.xyz_bullets_count ?? 0} XYZ Impact Bullets
                    </div>
                  </div>

                  <div className="flex-1 space-y-3 w-full">
                    <div className="grid grid-cols-2 sm:grid-cols-5 gap-2.5 text-xs">
                      {Object.entries(snapshotResult.ats?.breakdown || {}).map(([key, val]) => {
                        if (key === "word_count") return null;
                        const label = key.replace(/_/g, " ").replace(/\bscore\b/i, "").trim();
                        return (
                          <div key={key} className="p-2.5 rounded-lg bg-neutral-50 border border-neutral-200">
                            <div className="text-neutral-500 capitalize text-[11px]">{label}</div>
                            <div className="font-bold text-neutral-900 mt-0.5">{val}</div>
                          </div>
                        );
                      })}
                    </div>

                    {snapshotResult.ats?.suggestions?.length > 0 && (
                      <ul className="list-disc pl-5 text-xs text-neutral-700 space-y-1">
                        {snapshotResult.ats.suggestions.map((tip, i) => (
                          <li key={i}>{tip}</li>
                        ))}
                      </ul>
                    )}
                  </div>
                </div>

                {/* Extracted Skills */}
                {(() => {
                  const uniqueSkills = Array.from(
                    new Set((snapshotResult.canonical || []).map((c) => c.skill).filter(Boolean))
                  );
                  return (
                    <div>
                      <div className="text-xs font-bold uppercase tracking-wider text-neutral-500 mb-2">
                        Extracted Skills ({uniqueSkills.length})
                      </div>
                      <div className="flex flex-wrap gap-1.5">
                        {uniqueSkills.map((skill) => (
                          <span key={skill} className="px-2.5 py-1 rounded-md bg-[#E6FAFA] text-[#008080] text-xs font-semibold">
                            {skill}
                          </span>
                        ))}
                        {uniqueSkills.length === 0 && (
                          <span className="text-xs text-neutral-500">No canonical skills extracted.</span>
                        )}
                      </div>
                    </div>
                  );
                })()}

                {/* Extracted Structured Resume Details */}
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
                  <div className="p-4 rounded-xl bg-neutral-50 border border-neutral-200">
                    <div className="font-bold uppercase text-neutral-500 mb-2">
                      Education ({snapshotResult.structured_profile?.education?.length || 0})
                    </div>
                    <ul className="space-y-1.5 text-neutral-700">
                      {(snapshotResult.structured_profile?.education || []).slice(0, 4).map((ed, i) => (
                        <li key={i}>• {typeof ed === "string" ? ed : ed.text || ed.degree || ed.institution || "Degree entry"}</li>
                      ))}
                      {!(snapshotResult.structured_profile?.education?.length) && <li className="text-neutral-400">None detected</li>}
                    </ul>
                  </div>

                  <div className="p-4 rounded-xl bg-neutral-50 border border-neutral-200">
                    <div className="font-bold uppercase text-neutral-500 mb-2">
                      Experience ({(snapshotResult.structured_profile?.experience || snapshotResult.structured_profile?.internships || []).length})
                    </div>
                    <ul className="space-y-1.5 text-neutral-700">
                      {(snapshotResult.structured_profile?.experience || snapshotResult.structured_profile?.internships || []).slice(0, 4).map((ex, i) => (
                        <li key={i}>• {typeof ex === "string" ? ex : ex.text || ex.role || ex.company || ex.title || "Experience entry"}</li>
                      ))}
                      {!((snapshotResult.structured_profile?.experience || snapshotResult.structured_profile?.internships || []).length) && <li className="text-neutral-400">None detected</li>}
                    </ul>
                  </div>

                  <div className="p-4 rounded-xl bg-neutral-50 border border-neutral-200">
                    <div className="font-bold uppercase text-neutral-500 mb-2">
                      Projects ({snapshotResult.structured_profile?.projects?.length || 0})
                    </div>
                    <ul className="space-y-2 text-neutral-700">
                      {(snapshotResult.structured_profile?.projects || []).slice(0, 4).map((pr, i) => (
                        <li key={i}>
                          <div className="font-semibold text-neutral-900">
                            • {typeof pr === "string" ? pr : pr.title || pr.name || "Project"}
                          </div>
                          {pr?.technologies?.length > 0 && (
                            <div className="text-[11px] text-[#008080] pl-2.5 mt-0.5">
                              {pr.technologies.join(", ")}
                            </div>
                          )}
                        </li>
                      ))}
                      {!(snapshotResult.structured_profile?.projects?.length) && <li className="text-neutral-400">None detected</li>}
                    </ul>
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    );
  }

  // Public Visitor Landing Page
  return (
    <div style={{ background: C.bg, color: C.black, fontFamily: FONT }}>
      <section style={{ maxWidth: 1100, margin: "0 auto", padding: "72px 24px 56px", textAlign: "center" }}>
        <h1 style={{ fontSize: "clamp(42px, 6vw, 68px)", fontWeight: 700, letterSpacing: "-0.03em", lineHeight: 1.06, margin: "0 auto 20px", maxWidth: 820 }}>
          Prepare for the exact placement drives you qualify for.
        </h1>
        <p style={{ fontSize: 18, color: C.dark, maxWidth: 640, margin: "0 auto 32px", lineHeight: 1.6 }}>
          Check your academic eligibility, inspect real skill gaps against company job descriptions, and learn with a job-aware Gemini AI Mentor.
        </p>
        <div style={{ display: "flex", gap: 14, justifyContent: "center", flexWrap: "wrap" }}>
          <button
            onClick={() => navigate(user ? "/admin" : "/register")}
            style={btn(C.black, "white", { padding: "14px 28px", fontSize: 16 })}
          >
            {user?.role === "admin" ? "Open Admin Portal →" : "Get Started →"}
          </button>
          <button
            onClick={() => navigate("/guides")}
            style={btn(C.bgAlt, C.black, { padding: "14px 28px", fontSize: 16, border: `1px solid ${C.border}` })}
          >
            Guides &amp; Features
          </button>
        </div>
      </section>

      <section style={{ maxWidth: 1100, margin: "0 auto", padding: "0 24px 80px" }}>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-5">
          {[
            { num: "01", title: "Academic Eligibility", desc: "Automatic filtering by CGPA, 10th/12th%, branch, and backlogs." },
            { num: "02", title: "JD-Evaluated ATS", desc: "Google-style ATS scoring directly against the company's official JD." },
            { num: "03", title: "Skill Gap Roadmap", desc: "Traceable missing skills and persistent topic completion tracking." },
            { num: "04", title: "Gemini AI Mentor", desc: "Context-aware chatbot grounded in your resume, JD, and target role." },
          ].map((s) => (
            <div key={s.num} style={card({ padding: 24 })}>
              <div style={{ fontSize: 12, fontWeight: 700, color: "#008080", marginBottom: 8 }}>{s.num}</div>
              <div style={{ fontSize: 18, fontWeight: 700, marginBottom: 6 }}>{s.title}</div>
              <div style={{ fontSize: 14, color: C.dark, lineHeight: 1.5 }}>{s.desc}</div>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
