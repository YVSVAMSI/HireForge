import React, { useState, useEffect } from "react";
import client from "../../../api/client";
import UploadResume from "../UploadResume";

export default function OpportunitiesView({
  jobs,
  applications,
  onApplicationSubmitted,
  setActiveTab,
}) {
  const [selectedJob, setSelectedJob] = useState(null);
  const [matchResult, setMatchResult] = useState(null);
  const [resumeMode, setResumeMode] = useState("general");
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [downloadingJd, setDownloadingJd] = useState(false);
  const [jdPreviewUrl, setJdPreviewUrl] = useState(null);
  const [jdPreviewType, setJdPreviewType] = useState("");
  const [loadingJdPreview, setLoadingJdPreview] = useState(false);
  const [applyError, setApplyError] = useState("");
  const [filterMode, setFilterMode] = useState("all"); // "all" | "eligible"

  useEffect(() => {
    let active = true;
    let createdUrl = null;

    if (!selectedJob || !selectedJob.has_jd_file) {
      setJdPreviewUrl(null);
      setJdPreviewType("");
      return;
    }

    const loadPreview = async () => {
      setLoadingJdPreview(true);
      try {
        const res = await client.get(`/jobs/${selectedJob.id}/jd`, {
          responseType: "blob",
        });
        if (!active) return;
        const ctype =
          res.headers["content-type"] ||
          selectedJob.jd_content_type ||
          "application/pdf";
        const blob = new Blob([res.data], { type: ctype });
        createdUrl = window.URL.createObjectURL(blob);
        setJdPreviewUrl(createdUrl);
        setJdPreviewType(ctype);
      } catch (err) {
        console.error("Failed to load JD file preview", err);
        if (active) {
          setJdPreviewUrl(null);
          setJdPreviewType("");
        }
      } finally {
        if (active) setLoadingJdPreview(false);
      }
    };

    loadPreview();

    return () => {
      active = false;
      if (createdUrl) {
        window.URL.revokeObjectURL(createdUrl);
      }
    };
  }, [selectedJob]);

  const existingApp = selectedJob
    ? applications.find((a) => (a.job_id || a.jobId) === selectedJob.id)
    : null;

  const isEligible = selectedJob
    ? selectedJob.eligibility?.eligible !== false
    : true;

  const handleDownloadJd = async () => {
    if (!selectedJob) return;
    setDownloadingJd(true);
    try {
      const res = await client.get(`/jobs/${selectedJob.id}/jd?download=1`, {
        responseType: "blob",
      });
      const contentDisposition = res.headers["content-disposition"] || "";
      const match = contentDisposition.match(/filename="?([^"]+)"?/i);
      const filename =
        (match && match[1]) ||
        selectedJob.jd_filename ||
        `${selectedJob.company}_${selectedJob.title}_JD.txt`;

      const url = window.URL.createObjectURL(new Blob([res.data]));
      const link = document.createElement("a");
      link.href = url;
      link.setAttribute("download", filename);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
    } catch (err) {
      setApplyError("Could not download the official JD file.");
    } finally {
      setDownloadingJd(false);
    }
  };

  const handleRunMatch = async (resumeDataToUse = null) => {
    if (!selectedJob) return;
    setApplyError("");
    setIsAnalyzing(true);
    try {
      if (resumeMode === "general") {
        const res = await client.post(`/jobs/${selectedJob.id}/match`);
        setMatchResult({
          ats_score: res.data.ats_score_for_role ?? 0,
          ats_details: res.data.ats_details || null,
          match_score: res.data.match_score ?? 0,
          matched_skills: res.data.matched_skills || [],
          missing_skills: res.data.missing_skills || [],
          tailored_filename: null,
        });
      } else if (resumeDataToUse) {
        const jobMatch = resumeDataToUse.job_match || {};
        const atsScore = resumeDataToUse.ats?.score ?? 0;
        const fallbackMatched =
          resumeDataToUse.canonical
            ?.map((s) => s.skill)
            .filter((s) => selectedJob.required_skills?.includes(s)) || [];
        const fallbackMissing = (selectedJob.required_skills || []).filter(
          (s) => !fallbackMatched.includes(s)
        );
        setMatchResult({
          ats_score: atsScore,
          ats_details: resumeDataToUse.ats || null,
          match_score:
            jobMatch.match_score !== undefined
              ? jobMatch.match_score
              : fallbackMatched.length && selectedJob.required_skills?.length
              ? Math.round(
                  (fallbackMatched.length / selectedJob.required_skills.length) *
                    100
                )
              : 0,
          matched_skills: jobMatch.matched_skills || fallbackMatched,
          missing_skills: jobMatch.missing_skills || fallbackMissing,
          tailored_filename: resumeDataToUse.filename || null,
        });
      }
    } catch (err) {
      console.error(err);
      setApplyError(
        err.response?.data?.detail || "Failed to analyze resume against this role."
      );
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleApply = async () => {
    if (!selectedJob || !isEligible || !matchResult) return;
    setApplyError("");
    setIsSubmitting(true);
    try {
      await client.post("/applications", {
        job_id: selectedJob.id,
        resume_mode: resumeMode,
        ats_score: matchResult.ats_score,
        match_score: matchResult.match_score,
        matched_skills: matchResult.matched_skills,
        missing_skills: matchResult.missing_skills,
        tailored_filename: matchResult.tailored_filename,
      });
      if (onApplicationSubmitted) {
        await onApplicationSubmitted();
      }
      setSelectedJob(null);
      setMatchResult(null);
      setActiveTab("applications");
    } catch (err) {
      const detail = err.response?.data?.detail;
      if (detail && typeof detail === "object" && Array.isArray(detail.reasons)) {
        setApplyError(`${detail.message || "Not eligible"}: ${detail.reasons.join("; ")}`);
      } else if (typeof detail === "string") {
        setApplyError(detail);
      } else {
        setApplyError("Failed to submit application.");
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  const filteredJobs =
    filterMode === "eligible"
      ? jobs.filter((j) => j.eligibility?.eligible !== false)
      : jobs;

  if (selectedJob) {
    const eligReasons = selectedJob.eligibility?.reasons || [];
    const roundsList = selectedJob.rounds || [];
    const crit = selectedJob.eligibility_criteria || {};
    const officialJd = selectedJob.jd_text || selectedJob.description || "";
    const atsDetails = matchResult?.ats_details;

    return (
      <div className="flex flex-col gap-5 w-full mt-4">
        <button
          onClick={() => {
            setSelectedJob(null);
            setMatchResult(null);
            setApplyError("");
          }}
          className="text-sm font-medium text-neutral-500 hover:text-neutral-900 w-max flex items-center gap-2 transition-colors"
        >
          ← Back to Opportunities
        </button>

        <div className="bg-white border border-neutral-200 rounded-lg p-6 shadow-sm">
          <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-5 mb-8 border-b border-neutral-100 pb-8">
            <div>
              <h2 className="text-3xl font-bold text-neutral-900 mb-2">
                {selectedJob.title}
              </h2>
              <p className="text-lg text-neutral-600">
                {selectedJob.company}
                {selectedJob.location ? ` · ${selectedJob.location}` : ""}
                {selectedJob.salary_range ? ` · ${selectedJob.salary_range}` : ""}
              </p>
            </div>
            <div className="flex flex-col items-end gap-2">
              {isEligible ? (
                <span className="text-sm font-bold text-emerald-700 bg-emerald-50 px-4 py-2 rounded-lg border border-emerald-200">
                  ✓ Eligible
                </span>
              ) : (
                <span className="text-sm font-bold text-rose-700 bg-rose-50 px-4 py-2 rounded-lg border border-rose-200">
                  ✕ Not Eligible
                </span>
              )}
              <span className="text-sm text-neutral-500">
                Deadline: {selectedJob.deadline || "Open"}
              </span>
            </div>
          </div>

          {!isEligible && eligReasons.length > 0 && (
            <div className="mb-8 p-4 bg-rose-50 border border-rose-200 rounded-xl text-rose-900 text-sm">
              <div className="font-bold mb-1">
                You are not eligible for this placement drive:
              </div>
              <ul className="list-disc pl-5 space-y-1">
                {eligReasons.map((reason, idx) => (
                  <li key={idx}>{reason}</li>
                ))}
              </ul>
            </div>
          )}

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-12">
            <div className="lg:col-span-2 flex flex-col gap-5">
              <div>
                <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
                  <h3 className="text-sm font-bold tracking-widest text-neutral-400 uppercase">
                    Official Job Description (JD)
                  </h3>
                  <div className="flex flex-wrap gap-2">
                    {jdPreviewUrl && (
                      <a
                        href={jdPreviewUrl}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-lg border border-blue-200 bg-blue-50 hover:bg-blue-100 text-xs font-bold text-blue-700 transition-colors"
                      >
                        ↗ Open JD in New Tab
                      </a>
                    )}
                    {(selectedJob.has_jd_file || officialJd) && (
                      <button
                        type="button"
                        onClick={handleDownloadJd}
                        disabled={downloadingJd}
                        className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-lg border border-neutral-300 bg-neutral-50 hover:bg-neutral-100 text-xs font-bold text-neutral-800 transition-colors"
                      >
                        {downloadingJd
                          ? "Downloading..."
                          : selectedJob.jd_filename
                          ? `↓ Download JD (${selectedJob.jd_filename})`
                          : "↓ Download Official JD"}
                      </button>
                    )}
                  </div>
                </div>

                {selectedJob.has_jd_file && (
                  <div className="mb-4">
                    {loadingJdPreview ? (
                      <div className="p-6 bg-neutral-50 border border-neutral-200 rounded-xl text-sm text-neutral-500">
                        Loading attached JD document ({selectedJob.jd_filename})...
                      </div>
                    ) : jdPreviewUrl &&
                      (jdPreviewType.includes("pdf") ||
                        selectedJob.jd_filename?.toLowerCase().endsWith(".pdf")) ? (
                      <div className="border border-neutral-200 rounded-xl overflow-hidden bg-neutral-100">
                        <div className="px-4 py-2 bg-neutral-50 border-b border-neutral-200 text-xs font-semibold text-neutral-600 flex justify-between items-center">
                          <span>Attached PDF: {selectedJob.jd_filename || "Job Description.pdf"}</span>
                        </div>
                        <iframe
                          src={jdPreviewUrl}
                          title="Official Company JD PDF"
                          className="w-full h-[520px] bg-white"
                        />
                      </div>
                    ) : (
                      <div className="p-4 bg-blue-50/50 border border-blue-200 rounded-xl text-xs text-blue-900 font-medium">
                        Attached JD File: <strong>{selectedJob.jd_filename}</strong> — click Download JD above to open.
                      </div>
                    )}
                  </div>
                )}

                {officialJd ? (
                  <div className="bg-neutral-50/70 border border-neutral-200 rounded-xl p-5 text-base text-neutral-700 leading-relaxed whitespace-pre-wrap">
                    {officialJd}
                  </div>
                ) : (
                  !selectedJob.has_jd_file && (
                    <div className="bg-neutral-50/70 border border-neutral-200 rounded-xl p-5 text-base text-neutral-500">
                      No detailed job description provided.
                    </div>
                  )
                )}
              </div>

              <div>
                <h3 className="text-sm font-bold tracking-widest text-neutral-400 uppercase mb-4">
                  Required Skills
                </h3>
                <div className="flex flex-wrap gap-2">
                  {(selectedJob.required_skills || []).map((s) => (
                    <span
                      key={s}
                      className="px-3 py-1.5 text-sm font-medium text-neutral-700 bg-neutral-100 rounded-md"
                    >
                      {s}
                    </span>
                  ))}
                </div>
              </div>

              {selectedJob.preferred_skills?.length > 0 && (
                <div>
                  <h3 className="text-sm font-bold tracking-widest text-neutral-400 uppercase mb-3">
                    Preferred / Bonus Skills
                  </h3>
                  <div className="flex flex-wrap gap-2">
                    {selectedJob.preferred_skills.map((s) => (
                      <span
                        key={s}
                        className="px-3 py-1.5 text-xs font-medium text-neutral-600 bg-neutral-50 border border-neutral-200 rounded-md"
                      >
                        {s}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              {Object.keys(crit).length > 0 && (
                <div>
                  <h3 className="text-sm font-bold tracking-widest text-neutral-400 uppercase mb-3">
                    Eligibility Cutoffs
                  </h3>
                  <div className="flex flex-wrap gap-2 text-xs font-medium">
                    {crit.min_cgpa != null && (
                      <span className="px-3 py-1.5 bg-neutral-50 border border-neutral-200 rounded-md">
                        Min CGPA: {crit.min_cgpa}
                      </span>
                    )}
                    {crit.min_tenth_pct != null && (
                      <span className="px-3 py-1.5 bg-neutral-50 border border-neutral-200 rounded-md">
                        Min 10th: {crit.min_tenth_pct}%
                      </span>
                    )}
                    {crit.min_twelfth_pct != null && (
                      <span className="px-3 py-1.5 bg-neutral-50 border border-neutral-200 rounded-md">
                        Min 12th: {crit.min_twelfth_pct}%
                      </span>
                    )}
                    {crit.allowed_branches?.length > 0 && (
                      <span className="px-3 py-1.5 bg-neutral-50 border border-neutral-200 rounded-md">
                        Branches: {crit.allowed_branches.join(", ")}
                      </span>
                    )}
                    {crit.max_backlogs != null && (
                      <span className="px-3 py-1.5 bg-neutral-50 border border-neutral-200 rounded-md">
                        Max Backlogs: {crit.max_backlogs}
                      </span>
                    )}
                  </div>
                </div>
              )}
            </div>

            <div className="lg:col-span-1">
              <div className="bg-neutral-50 border border-neutral-200 rounded-lg p-5">
                <h3 className="text-sm font-bold tracking-widest text-neutral-400 uppercase mb-4">
                  Selection Process
                </h3>
                {roundsList.length > 0 ? (
                  <ul className="flex flex-col gap-4">
                    {roundsList.map((r, i) => (
                      <li
                        key={i}
                        className="flex items-center gap-4 text-base text-neutral-700"
                      >
                        <span className="w-8 h-8 rounded-full bg-white border border-neutral-300 flex items-center justify-center text-sm font-medium text-neutral-500">
                          {i + 1}
                        </span>
                        {r}
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p className="text-sm text-neutral-500">
                    Selection rounds will be shared by the placement cell.
                  </p>
                )}
              </div>
            </div>
          </div>

          {/* Application Area */}
          <div className="mt-12 pt-8 border-t border-neutral-100">
            <h3 className="text-sm font-bold tracking-widest text-neutral-400 uppercase mb-6">
              Apply to this Role
            </h3>

            {applyError && (
              <div className="mb-4 p-4 bg-rose-50 border border-rose-200 rounded-lg text-rose-800 text-sm font-medium">
                {applyError}
              </div>
            )}

            {existingApp || selectedJob.already_applied ? (
              <div className="p-5 bg-blue-50 border border-blue-200 rounded-lg text-blue-900">
                You have already applied to this role. Check your Applications tab to track progress.
              </div>
            ) : !matchResult ? (
              <div className="flex flex-col gap-5">
                <p className="text-base text-neutral-600">
                  Select a resume to evaluate your Google-style ATS score against {selectedJob.company}'s official JD.
                </p>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <label
                    className={`p-5 rounded-lg border-2 flex items-start gap-4 cursor-pointer transition-all ${
                      resumeMode === "general"
                        ? "border-blue-500 bg-blue-50/30"
                        : "border-neutral-200 hover:border-neutral-300"
                    }`}
                  >
                    <input
                      type="radio"
                      checked={resumeMode === "general"}
                      onChange={() => {
                        setResumeMode("general");
                        setMatchResult(null);
                      }}
                      className="mt-1"
                    />
                    <div>
                      <div className="text-lg font-bold text-neutral-900">
                        General Resume
                      </div>
                      <div className="text-sm text-neutral-500 mt-1">
                        Evaluate your primary profile resume against this JD
                      </div>
                    </div>
                  </label>

                  <div
                    className={`p-5 rounded-lg border-2 flex flex-col gap-4 transition-all ${
                      resumeMode === "specific"
                        ? "border-blue-500 bg-blue-50/30"
                        : "border-neutral-200 hover:border-neutral-300"
                    }`}
                  >
                    <label className="flex items-start gap-4 cursor-pointer">
                      <input
                        type="radio"
                        checked={resumeMode === "specific"}
                        onChange={() => {
                          setResumeMode("specific");
                          setMatchResult(null);
                        }}
                        className="mt-1"
                      />
                      <div>
                        <div className="text-lg font-bold text-neutral-900">
                          Specific Resume
                        </div>
                        <div className="text-sm text-neutral-500 mt-1">
                          Upload a tailored resume for JD-evaluated ATS + semantic role check
                        </div>
                      </div>
                    </label>
                    {resumeMode === "specific" && (
                      <div className="ml-2 pt-2">
                        <UploadResume
                          mode="analyze"
                          jobId={selectedJob.id}
                          onDataReceived={handleRunMatch}
                        />
                      </div>
                    )}
                  </div>
                </div>

                {resumeMode === "general" && (
                  <button
                    onClick={() => handleRunMatch()}
                    disabled={isAnalyzing}
                    className="px-8 py-4 bg-neutral-900 text-white rounded-lg font-medium hover:bg-neutral-800 transition-colors w-max text-lg disabled:opacity-50"
                  >
                    {isAnalyzing ? "Evaluating against JD..." : "Check JD ATS & Fit →"}
                  </button>
                )}
              </div>
            ) : (
              <div className="flex flex-col gap-5">
                <div className="flex flex-col md:flex-row gap-5 items-start">
                  <div className="grid grid-cols-2 gap-3 shrink-0 w-full md:w-auto">
                    <div className="p-5 bg-neutral-50 border border-neutral-200 rounded-lg text-center min-w-[165px]">
                      <div className="text-xs font-bold tracking-widest text-neutral-500 uppercase mb-2">
                        JD-Evaluated ATS
                      </div>
                      <div className="text-4xl font-light text-neutral-900">
                        {Math.round(matchResult.ats_score ?? 0)}
                        <span className="text-lg text-neutral-400">/100</span>
                      </div>
                    </div>
                    <div className="p-5 bg-neutral-50 border border-neutral-200 rounded-lg text-center min-w-[165px]">
                      <div className="text-xs font-bold tracking-widest text-neutral-500 uppercase mb-2">
                        Semantic Role Match
                      </div>
                      <div className="text-4xl font-light text-[#008080]">
                        {Math.round(matchResult.match_score ?? 0)}%
                      </div>
                    </div>
                  </div>

                  <div className="flex-1 grid grid-cols-1 md:grid-cols-2 gap-5 w-full">
                    <div>
                      <h4 className="text-sm font-bold text-neutral-900 mb-3 border-b border-neutral-100 pb-2">
                        Matching Skills
                      </h4>
                      <ul className="space-y-2">
                        {matchResult.matched_skills?.map((s) => (
                          <li
                            key={s}
                            className="text-base text-emerald-700 flex items-center gap-2"
                          >
                            <span className="text-emerald-500">✓</span> {s}
                          </li>
                        ))}
                        {!matchResult.matched_skills?.length && (
                          <li className="text-sm text-neutral-500">None</li>
                        )}
                      </ul>
                    </div>
                    <div>
                      <h4 className="text-sm font-bold text-neutral-900 mb-3 border-b border-neutral-100 pb-2">
                        Missing Skills
                      </h4>
                      <ul className="space-y-2">
                        {matchResult.missing_skills?.map((s) => (
                          <li
                            key={s}
                            className="text-base text-rose-700 flex items-center gap-2"
                          >
                            <span className="text-rose-500">✕</span> {s}
                          </li>
                        ))}
                        {!matchResult.missing_skills?.length && (
                          <li className="text-sm text-neutral-500">None</li>
                        )}
                      </ul>
                    </div>
                  </div>
                </div>

                {/* Google-style ATS Breakdown */}
                {atsDetails?.breakdown && (
                  <div className="bg-neutral-50 border border-neutral-200 rounded-xl p-4 space-y-3">
                    <div className="text-xs font-bold uppercase tracking-wider text-neutral-600">
                      Google-Style JD ATS Breakdown
                    </div>
                    <div className="grid grid-cols-2 sm:grid-cols-5 gap-3 text-xs">
                      {atsDetails.breakdown.required_skills_score !== undefined && (
                        <div className="bg-white p-2.5 rounded-lg border border-neutral-200">
                          <div className="text-neutral-500">Skills Match</div>
                          <div className="font-bold text-neutral-900 mt-0.5">
                            {atsDetails.breakdown.required_skills_score}/35
                          </div>
                        </div>
                      )}
                      {atsDetails.breakdown.jd_relevance_score !== undefined && (
                        <div className="bg-white p-2.5 rounded-lg border border-neutral-200">
                          <div className="text-neutral-500">JD Relevance</div>
                          <div className="font-bold text-neutral-900 mt-0.5">
                            {atsDetails.breakdown.jd_relevance_score}/25
                          </div>
                        </div>
                      )}
                      {atsDetails.breakdown.xyz_impact_score !== undefined && (
                        <div className="bg-white p-2.5 rounded-lg border border-neutral-200">
                          <div className="text-neutral-500">XYZ Impact</div>
                          <div className="font-bold text-neutral-900 mt-0.5">
                            {atsDetails.breakdown.xyz_impact_score}/20
                          </div>
                        </div>
                      )}
                      {atsDetails.breakdown.structure_score !== undefined && (
                        <div className="bg-white p-2.5 rounded-lg border border-neutral-200">
                          <div className="text-neutral-500">ATS Structure</div>
                          <div className="font-bold text-neutral-900 mt-0.5">
                            {atsDetails.breakdown.structure_score}/10
                          </div>
                        </div>
                      )}
                      {atsDetails.breakdown.readability_score !== undefined && (
                        <div className="bg-white p-2.5 rounded-lg border border-neutral-200">
                          <div className="text-neutral-500">Readability</div>
                          <div className="font-bold text-neutral-900 mt-0.5">
                            {atsDetails.breakdown.readability_score}/10
                          </div>
                        </div>
                      )}
                    </div>
                    {atsDetails.suggestions?.length > 0 && (
                      <ul className="text-xs text-neutral-600 list-disc pl-5 space-y-1">
                        {atsDetails.suggestions.map((tip, i) => (
                          <li key={i}>{tip}</li>
                        ))}
                      </ul>
                    )}
                  </div>
                )}

                <div className="flex flex-col sm:flex-row gap-3">
                  <button
                    type="button"
                    onClick={() => setMatchResult(null)}
                    className="px-6 py-4 border border-neutral-200 text-neutral-700 rounded-lg font-medium hover:bg-neutral-50 transition-colors text-base"
                  >
                    Re-check Resume
                  </button>
                  <button
                    onClick={handleApply}
                    disabled={!isEligible || isSubmitting}
                    title={
                      !isEligible
                        ? `Not eligible: ${eligReasons.join("; ")}`
                        : "Submit application"
                    }
                    className="flex-1 py-4 bg-blue-600 text-white rounded-lg font-medium hover:bg-blue-700 transition-colors text-lg text-center disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    {!isEligible
                      ? "Ineligible — Application Blocked"
                      : isSubmitting
                      ? "Submitting Application..."
                      : "Submit Application"}
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-5 w-full mt-4">
      <div className="flex flex-col sm:flex-row sm:justify-between sm:items-end gap-4 mb-2">
        <div>
          <h2 className="text-lg font-bold text-neutral-900">
            College Opportunities
          </h2>
          <p className="text-base text-neutral-600 mt-1">
            Jobs and internships posted by your placement cell.
          </p>
        </div>

        <div className="inline-flex rounded-xl border border-neutral-200 bg-white p-1 self-start">
          <button
            type="button"
            onClick={() => setFilterMode("all")}
            className={`px-4 py-1.5 rounded-lg text-xs font-bold transition-colors ${
              filterMode === "all"
                ? "bg-neutral-900 text-white"
                : "text-neutral-600 hover:text-neutral-900"
            }`}
          >
            All Drives ({jobs.length})
          </button>
          <button
            type="button"
            onClick={() => setFilterMode("eligible")}
            className={`px-4 py-1.5 rounded-lg text-xs font-bold transition-colors ${
              filterMode === "eligible"
                ? "bg-emerald-600 text-white"
                : "text-neutral-600 hover:text-neutral-900"
            }`}
          >
            Eligible for Me (
            {jobs.filter((j) => j.eligibility?.eligible !== false).length})
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {filteredJobs.map((job) => {
          const cardEligible = job.eligibility?.eligible !== false;
          const cardReasons = job.eligibility?.reasons || [];
          const isApplied =
            job.already_applied ||
            applications.some((a) => (a.job_id || a.jobId) === job.id);

          return (
            <div
              key={job.id}
              onClick={() => setSelectedJob(job)}
              className="bg-white border border-neutral-200 rounded-xl p-6 hover:-translate-y-1 hover:shadow-lg hover:border-blue-300 transition-all cursor-pointer group flex flex-col h-full min-h-[220px]"
            >
              <div className="flex justify-between items-start mb-4 gap-2">
                <div className="flex items-center gap-2 flex-wrap">
                  {cardEligible ? (
                    <span className="text-[10px] font-bold text-emerald-700 bg-emerald-50 px-2.5 py-1 rounded border border-emerald-200 uppercase tracking-wide">
                      ✓ Eligible
                    </span>
                  ) : (
                    <span
                      title={cardReasons.join(" | ")}
                      className="text-[10px] font-bold text-rose-700 bg-rose-50 px-2.5 py-1 rounded border border-rose-200 uppercase tracking-wide"
                    >
                      ✕ Not Eligible
                    </span>
                  )}
                  {isApplied && (
                    <span className="text-[10px] font-bold text-blue-700 bg-blue-50 px-2.5 py-1 rounded border border-blue-200 uppercase tracking-wide">
                      Applied
                    </span>
                  )}
                  {job.jd_filename && (
                    <span className="text-[10px] font-bold text-neutral-600 bg-neutral-100 px-2 py-1 rounded border border-neutral-200">
                      JD Attached
                    </span>
                  )}
                </div>
                <span className="text-xs font-semibold text-neutral-400">
                  {job.deadline || "Open"}
                </span>
              </div>

              <div className="flex-1 text-left">
                <h3 className="text-lg font-bold text-neutral-900 leading-tight mb-2 group-hover:text-blue-700 transition-colors">
                  {job.title}
                </h3>
                <p className="text-sm font-medium text-neutral-600 mb-1">
                  {job.company}
                </p>
                <p className="text-xs text-neutral-500">{job.location}</p>
                {!cardEligible && cardReasons.length > 0 && (
                  <p className="text-xs text-rose-600 mt-2 line-clamp-2">
                    {cardReasons[0]}
                  </p>
                )}
              </div>

              <div className="mt-6 pt-4 border-t border-neutral-100 flex items-center justify-between">
                <span className="text-xs font-bold text-neutral-400 uppercase tracking-wider">
                  View JD & Details
                </span>
                <span className="w-8 h-8 rounded-full bg-blue-50 text-blue-600 flex items-center justify-center group-hover:bg-blue-600 group-hover:text-white transition-colors">
                  →
                </span>
              </div>
            </div>
          );
        })}
        {filteredJobs.length === 0 && (
          <div className="md:col-span-2 py-12 text-center text-neutral-500 bg-white border border-neutral-200 rounded-lg">
            {filterMode === "eligible"
              ? "No drives currently match your academic eligibility criteria. Update your academic profile or check All Drives."
              : "No opportunities available right now."}
          </div>
        )}
      </div>
    </div>
  );
}
