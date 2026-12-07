import React, { useState, useEffect } from "react";
import client from "../api/client";
import { useAuth } from "../context/AuthContext";

const SUGGESTED_ROUNDS = [
  "Aptitude Test",
  "Online Assessment",
  "Coding Round",
  "Group Discussion",
  "Technical Round 1",
  "Technical Round 2",
  "System Design",
  "Managerial Round",
  "HR Interview",
];

export default function AdminDashboard() {
  const { user, logout } = useAuth();
  const [drives, setDrives] = useState([]);
  const [loadingDrives, setLoadingDrives] = useState(true);
  const [selectedDrive, setSelectedDrive] = useState(null);
  const [applicants, setApplicants] = useState([]);
  const [loadingApplicants, setLoadingApplicants] = useState(false);

  // Create Drive form state
  const [company, setCompany] = useState("");
  const [title, setTitle] = useState("");
  const [location, setLocation] = useState("");
  const [salaryRange, setSalaryRange] = useState("");
  const [deadline, setDeadline] = useState("");
  const [description, setDescription] = useState("");
  const [requiredSkills, setRequiredSkills] = useState("");
  const [preferredSkills, setPreferredSkills] = useState("");
  const [minCgpa, setMinCgpa] = useState("");
  const [minTenth, setMinTenth] = useState("");
  const [minTwelfth, setMinTwelfth] = useState("");
  const [allowedBranches, setAllowedBranches] = useState("");
  const [maxBacklogs, setMaxBacklogs] = useState("0");
  const [jdFile, setJdFile] = useState(null);

  // Custom Selection Process Builder (no pre-filled static default)
  const [customRounds, setCustomRounds] = useState([]);
  const [newRoundInput, setNewRoundInput] = useState("");

  const [publishing, setPublishing] = useState(false);
  const [publishResult, setPublishResult] = useState(null);
  const [error, setError] = useState("");
  const [feedbackByApp, setFeedbackByApp] = useState({});
  const [updatingAppId, setUpdatingAppId] = useState(null);

  const fetchDrives = async () => {
    setLoadingDrives(true);
    try {
      const res = await client.get("/admin/jobs");
      setDrives(res.data || []);
    } catch (err) {
      console.error("Failed to fetch admin drives:", err);
    } finally {
      setLoadingDrives(false);
    }
  };

  useEffect(() => {
    fetchDrives();
  }, []);

  const fetchApplicants = async (drive) => {
    setSelectedDrive(drive);
    setLoadingApplicants(true);
    try {
      const res = await client.get(`/admin/jobs/${drive.id}/applicants`);
      setApplicants(res.data || []);
    } catch (err) {
      console.error("Failed to fetch applicants:", err);
      setApplicants([]);
    } finally {
      setLoadingApplicants(false);
    }
  };

  const addCustomRound = (name) => {
    const trimmed = name.trim();
    if (!trimmed) return;
    if (customRounds.some((r) => r.toLowerCase() === trimmed.toLowerCase())) return;
    setCustomRounds((prev) => [...prev, trimmed]);
    setNewRoundInput("");
  };

  const removeCustomRound = (idx) => {
    setCustomRounds((prev) => prev.filter((_, i) => i !== idx));
  };

  const moveRound = (idx, delta) => {
    const target = idx + delta;
    if (target < 0 || target >= customRounds.length) return;
    const copy = [...customRounds];
    const [item] = copy.splice(idx, 1);
    copy.splice(target, 0, item);
    setCustomRounds(copy);
  };

  const handleCreateDrive = async (e) => {
    e.preventDefault();
    setError("");
    setPublishResult(null);

    if (customRounds.length === 0) {
      setError("Please add at least one selection round for this company's hiring process.");
      return;
    }
    if (!description.trim() && !jdFile) {
      setError("Please provide a Job Description or upload a JD PDF/DOCX file so students receive the JD and ATS can evaluate against it.");
      return;
    }

    const fullRounds = ["Applied", ...customRounds, "Offer"];
    setPublishing(true);

    try {
      let res;
      if (jdFile) {
        const formData = new FormData();
        formData.append("file", jdFile);
        formData.append("company", company);
        formData.append("title", title);
        formData.append("location", location);
        formData.append("salary_range", salaryRange);
        formData.append("deadline", deadline);
        formData.append("description", description);
        formData.append("jd_text", description);
        formData.append("required_skills", requiredSkills);
        formData.append("preferred_skills", preferredSkills);
        formData.append("rounds", JSON.stringify(fullRounds));
        if (minCgpa !== "") formData.append("min_cgpa", minCgpa);
        if (minTenth !== "") formData.append("min_tenth_pct", minTenth);
        if (minTwelfth !== "") formData.append("min_twelfth_pct", minTwelfth);
        if (allowedBranches.trim() !== "") formData.append("allowed_branches", allowedBranches);
        if (maxBacklogs !== "") formData.append("max_backlogs", maxBacklogs);
        res = await client.post("/admin/jobs", formData);
      } else {
        const skillsList = requiredSkills
          .split(",")
          .map((s) => s.trim())
          .filter(Boolean);
        const prefList = preferredSkills
          .split(",")
          .map((s) => s.trim())
          .filter(Boolean);
        const branchesList = allowedBranches
          .split(",")
          .map((b) => b.trim())
          .filter(Boolean);

        const payload = {
          company,
          title,
          location,
          salary_range: salaryRange,
          deadline: deadline || null,
          description,
          jd_text: description,
          required_skills: skillsList,
          preferred_skills: prefList,
          rounds: fullRounds,
          eligibility_criteria: {
            min_cgpa: minCgpa !== "" ? parseFloat(minCgpa) : null,
            min_tenth_pct: minTenth !== "" ? parseFloat(minTenth) : null,
            min_twelfth_pct: minTwelfth !== "" ? parseFloat(minTwelfth) : null,
            allowed_branches: branchesList.length > 0 ? branchesList : null,
            max_backlogs: maxBacklogs !== "" ? parseInt(maxBacklogs, 10) : null,
          },
        };
        res = await client.post("/admin/jobs", payload);
      }

      setPublishResult({
        company: res.data.company,
        title: res.data.title,
        notified_count: res.data.notified_count ?? 0,
        jd_filename: res.data.jd_filename,
        jd_warning: res.data.jd_warning,
      });

      // Reset form
      setCompany("");
      setTitle("");
      setLocation("");
      setSalaryRange("");
      setDeadline("");
      setDescription("");
      setRequiredSkills("");
      setPreferredSkills("");
      setMinCgpa("");
      setMinTenth("");
      setMinTwelfth("");
      setAllowedBranches("");
      setMaxBacklogs("0");
      setJdFile(null);
      setCustomRounds([]);
      setNewRoundInput("");

      await fetchDrives();
    } catch (err) {
      const detail = err.response?.data?.detail;
      setError(typeof detail === "string" ? detail : "Failed to publish placement drive.");
    } finally {
      setPublishing(false);
    }
  };

  const handleDeleteDrive = async (driveId, e) => {
    e.stopPropagation();
    if (!window.confirm("Delete this placement drive?")) return;
    try {
      await client.delete(`/admin/jobs/${driveId}`);
      if (selectedDrive?.id === driveId) {
        setSelectedDrive(null);
        setApplicants([]);
      }
      await fetchDrives();
    } catch (err) {
      alert("Failed to delete drive.");
    }
  };

  const handleStageAction = async (appId, action) => {
    setUpdatingAppId(appId);
    try {
      await client.patch(`/admin/applications/${appId}/stage`, {
        action,
        feedback: feedbackByApp[appId] || null,
      });
      if (selectedDrive) {
        await fetchApplicants(selectedDrive);
      }
      await fetchDrives();
    } catch (err) {
      alert(err.response?.data?.detail || "Failed to update application stage.");
    } finally {
      setUpdatingAppId(null);
    }
  };

  return (
    <div className="min-h-screen bg-[#FAFAFA] py-10 px-6">
      <div className="max-w-7xl mx-auto space-y-10">
        {/* Header */}
        <div className="flex flex-col md:flex-row md:items-end justify-between gap-4 border-b border-[#EAEAEA] pb-6">
          <div>
            <span className="inline-block text-[11px] font-bold uppercase tracking-widest text-[#008080] bg-[#E6FAFA] px-3 py-1 rounded-full mb-2">
              Placement Cell Admin Portal
            </span>
            <h1 className="text-3xl font-bold tracking-tight text-[#111111]">
              Campus Drives & Shortlisting
            </h1>
            <p className="text-neutral-600 mt-1">
              Signed in as {user?.name || "Administrator"} ({user?.email})
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-4 text-sm">
            <div className="bg-white border border-[#EAEAEA] rounded-xl px-4 py-3">
              <div className="text-xs text-neutral-500 uppercase font-bold">Total Drives</div>
              <div className="text-2xl font-bold text-[#111111]">{drives.length}</div>
            </div>
            <div className="bg-white border border-[#EAEAEA] rounded-xl px-4 py-3">
              <div className="text-xs text-neutral-500 uppercase font-bold">Total Applicants</div>
              <div className="text-2xl font-bold text-[#008080]">
                {drives.reduce((acc, d) => acc + (d.applicant_count || 0), 0)}
              </div>
            </div>
            <button
              type="button"
              onClick={logout}
              className="px-4 py-2.5 rounded-xl border border-rose-200 bg-white text-rose-600 font-semibold hover:bg-rose-50 transition-colors"
            >
              Sign out
            </button>
          </div>
        </div>

        {/* Create Placement Drive */}
        <div className="bg-white border border-[#EAEAEA] rounded-2xl p-8 shadow-sm">
          <h2 className="text-xl font-bold text-[#111111] mb-1">Create Placement Drive</h2>
          <p className="text-sm text-neutral-500 mb-6">
            Define the company's custom selection rounds, upload/paste the official JD (sent to students and used for Google-style ATS scoring), and set academic eligibility cutoffs.
          </p>

          {error && (
            <div className="mb-6 p-4 bg-rose-50 text-rose-700 border border-rose-200 rounded-xl text-sm font-medium">
              {error}
            </div>
          )}

          {publishResult && (
            <div className="mb-6 p-4 bg-emerald-50 text-emerald-800 border border-emerald-200 rounded-xl text-sm space-y-2">
              <div className="flex items-center justify-between">
                <div>
                  <strong>Published:</strong> {publishResult.title} at {publishResult.company} —{" "}
                  <span className="font-bold">
                    Notified {publishResult.notified_count} eligible student
                    {publishResult.notified_count === 1 ? "" : "s"}
                  </span>
                  {publishResult.jd_filename ? ` (JD "${publishResult.jd_filename}" sent to students)` : ""}.
                </div>
                <button
                  onClick={() => setPublishResult(null)}
                  className="text-xs font-bold underline ml-4"
                >
                  Dismiss
                </button>
              </div>
              {publishResult.jd_warning && (
                <div className="p-2.5 bg-amber-50 border border-amber-200 rounded-lg text-amber-800 text-xs">
                  ⚠️ {publishResult.jd_warning}
                </div>
              )}
            </div>
          )}

          <form onSubmit={handleCreateDrive} className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div>
                <label className="block text-xs font-bold uppercase text-neutral-600 mb-1.5">
                  Company Name *
                </label>
                <input
                  type="text"
                  required
                  value={company}
                  onChange={(e) => setCompany(e.target.value)}
                  placeholder="e.g. Google India"
                  className="w-full px-3.5 py-2.5 rounded-xl border border-[#EAEAEA] focus:outline-none focus:border-black text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-bold uppercase text-neutral-600 mb-1.5">
                  Role / Title *
                </label>
                <input
                  type="text"
                  required
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  placeholder="e.g. Software Engineer, University Grad"
                  className="w-full px-3.5 py-2.5 rounded-xl border border-[#EAEAEA] focus:outline-none focus:border-black text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-bold uppercase text-neutral-600 mb-1.5">
                  Location
                </label>
                <input
                  type="text"
                  value={location}
                  onChange={(e) => setLocation(e.target.value)}
                  placeholder="e.g. Bengaluru / Hyderabad"
                  className="w-full px-3.5 py-2.5 rounded-xl border border-[#EAEAEA] focus:outline-none focus:border-black text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-bold uppercase text-neutral-600 mb-1.5">
                  CTC / Salary Range
                </label>
                <input
                  type="text"
                  value={salaryRange}
                  onChange={(e) => setSalaryRange(e.target.value)}
                  placeholder="e.g. 24 LPA"
                  className="w-full px-3.5 py-2.5 rounded-xl border border-[#EAEAEA] focus:outline-none focus:border-black text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-bold uppercase text-neutral-600 mb-1.5">
                  Application Deadline
                </label>
                <input
                  type="date"
                  value={deadline}
                  onChange={(e) => setDeadline(e.target.value)}
                  className="w-full px-3.5 py-2.5 rounded-xl border border-[#EAEAEA] focus:outline-none focus:border-black text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-bold uppercase text-neutral-600 mb-1.5">
                  Required Skills (comma-separated)
                </label>
                <input
                  type="text"
                  value={requiredSkills}
                  onChange={(e) => setRequiredSkills(e.target.value)}
                  placeholder="Python, Go, Distributed Systems, SQL"
                  className="w-full px-3.5 py-2.5 rounded-xl border border-[#EAEAEA] focus:outline-none focus:border-black text-sm"
                />
              </div>
              <div className="md:col-span-3">
                <label className="block text-xs font-bold uppercase text-neutral-600 mb-1.5">
                  Preferred / Bonus Skills (comma-separated)
                </label>
                <input
                  type="text"
                  value={preferredSkills}
                  onChange={(e) => setPreferredSkills(e.target.value)}
                  placeholder="Kubernetes, gRPC, Terraform"
                  className="w-full px-3.5 py-2.5 rounded-xl border border-[#EAEAEA] focus:outline-none focus:border-black text-sm"
                />
              </div>
            </div>

            {/* Official JD Section */}
            <div className="bg-[#FAFAFA] border border-[#EAEAEA] rounded-xl p-5 space-y-3">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                <div>
                  <h3 className="text-xs font-bold uppercase tracking-wider text-neutral-700">
                    Official Company Job Description (JD) *
                  </h3>
                  <p className="text-xs text-neutral-500">
                    Sent directly to eligible students and used to evaluate Google-style ATS relevance.
                  </p>
                </div>
                <div className="flex items-center gap-2">
                  <label className="cursor-pointer inline-flex items-center gap-2 px-3.5 py-2 rounded-lg border border-[#EAEAEA] bg-white hover:bg-neutral-50 text-xs font-bold transition-colors">
                    <span>{jdFile ? `Attached: ${jdFile.name}` : "Upload JD PDF / DOCX / TXT"}</span>
                    <input
                      type="file"
                      accept=".pdf,.doc,.docx,.txt"
                      className="hidden"
                      onChange={(e) => setJdFile(e.target.files?.[0] || null)}
                    />
                  </label>
                  {jdFile && (
                    <button
                      type="button"
                      onClick={() => setJdFile(null)}
                      className="text-xs text-rose-600 font-bold hover:underline"
                    >
                      Remove
                    </button>
                  )}
                </div>
              </div>
              <textarea
                rows={4}
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder="Paste the company's full Job Description, responsibilities, and qualifications here (or attach a JD PDF/DOCX above)..."
                className="w-full px-3.5 py-2.5 rounded-xl border border-[#EAEAEA] bg-white focus:outline-none focus:border-black text-sm"
              />
            </div>

            {/* Custom Selection Process Builder */}
            <div className="bg-[#FAFAFA] border border-[#EAEAEA] rounded-xl p-5 space-y-4">
              <div>
                <h3 className="text-xs font-bold uppercase tracking-wider text-neutral-700">
                  Selection Process (Company-Specific Hiring Rounds) *
                </h3>
                <p className="text-xs text-neutral-500 mt-0.5">
                  Add the exact rounds for this drive in order (no static default is forced). "Applied" starts the pipeline and "Offer" concludes it.
                </p>
              </div>

              <div className="flex gap-2">
                <input
                  type="text"
                  value={newRoundInput}
                  onChange={(e) => setNewRoundInput(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter") {
                      e.preventDefault();
                      addCustomRound(newRoundInput);
                    }
                  }}
                  placeholder="Enter round name (e.g. DSA Coding Screen, System Design, Hiring Manager)"
                  className="flex-1 px-3.5 py-2 rounded-lg border border-[#EAEAEA] bg-white text-sm"
                />
                <button
                  type="button"
                  onClick={() => addCustomRound(newRoundInput)}
                  className="px-4 py-2 rounded-lg bg-[#111111] text-white text-xs font-bold hover:bg-neutral-800"
                >
                  + Add Round
                </button>
              </div>

              {/* Quick-add suggestions */}
              <div className="flex flex-wrap gap-1.5">
                {SUGGESTED_ROUNDS.map((r) => {
                  const already = customRounds.some((cr) => cr.toLowerCase() === r.toLowerCase());
                  return (
                    <button
                      key={r}
                      type="button"
                      disabled={already}
                      onClick={() => addCustomRound(r)}
                      className={`text-xs px-2.5 py-1 rounded-full border transition-colors ${
                        already
                          ? "bg-neutral-100 text-neutral-400 border-neutral-200 cursor-not-allowed"
                          : "bg-white text-neutral-700 border-neutral-300 hover:border-black"
                      }`}
                    >
                      + {r}
                    </button>
                  );
                })}
              </div>

              {/* Configured Pipeline */}
              <div className="bg-white border border-[#EAEAEA] rounded-xl p-4">
                <div className="text-[11px] font-bold uppercase text-neutral-500 mb-2">
                  Configured Pipeline Preview
                </div>
                {customRounds.length === 0 ? (
                  <div className="text-xs text-amber-700 font-medium">
                    No selection rounds added yet. Add at least 1 round above before publishing.
                  </div>
                ) : (
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="text-xs font-bold px-2.5 py-1 rounded-lg bg-emerald-50 text-emerald-700 border border-emerald-200">
                      1. Applied
                    </span>
                    <span className="text-neutral-400 text-xs">→</span>
                    {customRounds.map((round, idx) => (
                      <React.Fragment key={`${round}-${idx}`}>
                        <div className="inline-flex items-center gap-1.5 text-xs font-semibold px-2.5 py-1 rounded-lg bg-blue-50 text-blue-900 border border-blue-200">
                          <span>{idx + 2}. {round}</span>
                          <button
                            type="button"
                            onClick={() => moveRound(idx, -1)}
                            disabled={idx === 0}
                            className="text-blue-600 hover:text-black disabled:opacity-30"
                            title="Move earlier"
                          >
                            ↑
                          </button>
                          <button
                            type="button"
                            onClick={() => moveRound(idx, 1)}
                            disabled={idx === customRounds.length - 1}
                            className="text-blue-600 hover:text-black disabled:opacity-30"
                            title="Move later"
                          >
                            ↓
                          </button>
                          <button
                            type="button"
                            onClick={() => removeCustomRound(idx)}
                            className="text-rose-600 hover:text-rose-800 ml-0.5 font-bold"
                            title="Remove round"
                          >
                            ✕
                          </button>
                        </div>
                        <span className="text-neutral-400 text-xs">→</span>
                      </React.Fragment>
                    ))}
                    <span className="text-xs font-bold px-2.5 py-1 rounded-lg bg-neutral-100 text-neutral-700 border border-neutral-200">
                      {customRounds.length + 2}. Offer
                    </span>
                  </div>
                )}
              </div>
            </div>

            {/* Academic Eligibility Criteria */}
            <div className="bg-[#FAFAFA] border border-[#EAEAEA] rounded-xl p-5">
              <h3 className="text-xs font-bold uppercase tracking-wider text-neutral-600 mb-4">
                Academic Eligibility Criteria (Leave blank if no cutoff)
              </h3>
              <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-5 gap-4">
                <div>
                  <label className="block text-xs font-medium text-neutral-600 mb-1">
                    Min CGPA (0–10)
                  </label>
                  <input
                    type="number"
                    step="0.01"
                    min="0"
                    max="10"
                    value={minCgpa}
                    onChange={(e) => setMinCgpa(e.target.value)}
                    placeholder="e.g. 7.5"
                    className="w-full px-3 py-2 rounded-lg border border-[#EAEAEA] bg-white text-sm"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium text-neutral-600 mb-1">
                    Min 10th %
                  </label>
                  <input
                    type="number"
                    step="0.1"
                    min="0"
                    max="100"
                    value={minTenth}
                    onChange={(e) => setMinTenth(e.target.value)}
                    placeholder="e.g. 60"
                    className="w-full px-3 py-2 rounded-lg border border-[#EAEAEA] bg-white text-sm"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium text-neutral-600 mb-1">
                    Min 12th %
                  </label>
                  <input
                    type="number"
                    step="0.1"
                    min="0"
                    max="100"
                    value={minTwelfth}
                    onChange={(e) => setMinTwelfth(e.target.value)}
                    placeholder="e.g. 75"
                    className="w-full px-3 py-2 rounded-lg border border-[#EAEAEA] bg-white text-sm"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium text-neutral-600 mb-1">
                    Allowed Branches
                  </label>
                  <input
                    type="text"
                    value={allowedBranches}
                    onChange={(e) => setAllowedBranches(e.target.value)}
                    placeholder="CSE, ISE, ECE"
                    className="w-full px-3 py-2 rounded-lg border border-[#EAEAEA] bg-white text-sm"
                  />
                </div>
                <div>
                  <label className="block text-xs font-medium text-neutral-600 mb-1">
                    Max Backlogs
                  </label>
                  <input
                    type="number"
                    min="0"
                    value={maxBacklogs}
                    onChange={(e) => setMaxBacklogs(e.target.value)}
                    placeholder="0"
                    className="w-full px-3 py-2 rounded-lg border border-[#EAEAEA] bg-white text-sm"
                  />
                </div>
              </div>
            </div>

            <div className="flex justify-end pt-2">
              <button
                type="submit"
                disabled={publishing}
                className="px-8 py-3 bg-[#111111] text-white font-semibold rounded-xl hover:bg-neutral-800 transition-colors disabled:opacity-50 text-sm"
              >
                {publishing ? "Publishing & Notifying..." : "Publish Placement Drive →"}
              </button>
            </div>
          </form>
        </div>

        {/* Posted Drives & Applicants */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
          {/* Left: Drives List */}
          <div className="lg:col-span-5 space-y-4">
            <h2 className="text-lg font-bold text-[#111111]">Posted Placement Drives</h2>
            {loadingDrives ? (
              <div className="p-6 bg-white border border-[#EAEAEA] rounded-2xl text-sm text-neutral-500">
                Loading drives...
              </div>
            ) : drives.length === 0 ? (
              <div className="p-6 bg-white border border-[#EAEAEA] rounded-2xl text-sm text-neutral-500">
                No placement drives created yet.
              </div>
            ) : (
              <div className="space-y-3">
                {drives.map((drive) => {
                  const isSelected = selectedDrive?.id === drive.id;
                  const crit = drive.eligibility_criteria || {};
                  return (
                    <div
                      key={drive.id}
                      onClick={() => fetchApplicants(drive)}
                      className={`p-5 rounded-2xl border cursor-pointer transition-all ${
                        isSelected
                          ? "bg-white border-[#111111] shadow-md"
                          : "bg-white border-[#EAEAEA] hover:border-neutral-400"
                      }`}
                    >
                      <div className="flex justify-between items-start gap-3">
                        <div>
                          <div className="font-bold text-[#111111]">{drive.title}</div>
                          <div className="text-sm text-neutral-600">{drive.company}</div>
                        </div>
                        <span className="shrink-0 text-xs font-bold px-2.5 py-1 rounded-full bg-[#E6FAFA] text-[#008080]">
                          {drive.applicant_count ?? 0} Applicants
                        </span>
                      </div>

                      <div className="flex flex-wrap gap-1.5 mt-3">
                        {drive.jd_filename && (
                          <span className="text-[11px] bg-blue-50 text-blue-700 px-2 py-0.5 rounded font-medium">
                            JD: {drive.jd_filename}
                          </span>
                        )}
                        {crit.min_cgpa != null && (
                          <span className="text-[11px] bg-neutral-100 text-neutral-700 px-2 py-0.5 rounded">
                            CGPA ≥ {crit.min_cgpa}
                          </span>
                        )}
                        {crit.min_tenth_pct != null && (
                          <span className="text-[11px] bg-neutral-100 text-neutral-700 px-2 py-0.5 rounded">
                            10th ≥ {crit.min_tenth_pct}%
                          </span>
                        )}
                        {crit.min_twelfth_pct != null && (
                          <span className="text-[11px] bg-neutral-100 text-neutral-700 px-2 py-0.5 rounded">
                            12th ≥ {crit.min_twelfth_pct}%
                          </span>
                        )}
                        {crit.allowed_branches?.length > 0 && (
                          <span className="text-[11px] bg-neutral-100 text-neutral-700 px-2 py-0.5 rounded">
                            {crit.allowed_branches.join(", ")}
                          </span>
                        )}
                      </div>

                      {drive.rounds?.length > 0 && (
                        <div className="mt-2.5 text-[11px] text-neutral-500">
                          Rounds: {drive.rounds.join(" → ")}
                        </div>
                      )}

                      <div className="mt-4 pt-3 border-t border-neutral-100 flex justify-between items-center text-xs text-neutral-500">
                        <span>{drive.deadline ? `Deadline: ${drive.deadline}` : drive.location || "Campus Drive"}</span>
                        <button
                          type="button"
                          onClick={(e) => handleDeleteDrive(drive.id, e)}
                          className="text-rose-600 hover:underline font-medium"
                        >
                          Delete
                        </button>
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </div>

          {/* Right: Applicants Panel */}
          <div className="lg:col-span-7">
            <div className="bg-white border border-[#EAEAEA] rounded-2xl p-6 shadow-sm min-h-[360px]">
              {!selectedDrive ? (
                <div className="h-full flex flex-col items-center justify-center py-20 text-center text-neutral-500">
                  <div className="text-lg font-semibold text-neutral-700 mb-1">
                    Select a drive to manage applicants
                  </div>
                  <p className="text-sm max-w-sm">
                    Review student academic profiles, tailored Google-style ATS & semantic match scores, and advance candidates across your custom rounds.
                  </p>
                </div>
              ) : (
                <div>
                  <div className="flex justify-between items-center border-b border-[#EAEAEA] pb-4 mb-5">
                    <div>
                      <h3 className="text-lg font-bold text-[#111111]">
                        {selectedDrive.company} — {selectedDrive.title}
                      </h3>
                      <p className="text-xs text-neutral-500 mt-0.5">
                        {applicants.length} total applicant{applicants.length === 1 ? "" : "s"}
                      </p>
                    </div>
                  </div>

                  {loadingApplicants ? (
                    <div className="py-12 text-center text-sm text-neutral-500">Loading applicants...</div>
                  ) : applicants.length === 0 ? (
                    <div className="py-12 text-center text-sm text-neutral-500">
                      No students have applied to this drive yet.
                    </div>
                  ) : (
                    <div className="space-y-4">
                      {applicants.map((app) => {
                        const isFinalized = app.status === "Rejected" || app.status === "Offer";
                        return (
                          <div
                            key={app.id}
                            className="p-4 rounded-xl border border-[#EAEAEA] bg-[#FAFAFA] space-y-3"
                          >
                            <div className="flex flex-wrap justify-between items-start gap-2">
                              <div>
                                <div className="font-bold text-[#111111]">
                                  {app.student_name}{" "}
                                  <span className="text-xs font-normal text-neutral-500">
                                    ({app.student_email})
                                  </span>
                                </div>
                                <div className="text-xs text-neutral-600 mt-1 flex flex-wrap gap-3">
                                  <span>Branch: <strong>{app.branch || "N/A"}</strong></span>
                                  <span>CGPA: <strong>{app.cgpa ?? "N/A"}</strong></span>
                                  <span>10th: <strong>{app.tenth_pct != null ? `${app.tenth_pct}%` : "N/A"}</strong></span>
                                  <span>12th: <strong>{app.twelfth_pct != null ? `${app.twelfth_pct}%` : "N/A"}</strong></span>
                                  <span>Backlogs: <strong>{app.active_backlogs ?? 0}</strong></span>
                                </div>
                              </div>

                              <div className="flex items-center gap-2">
                                <span
                                  className={`text-xs font-bold px-2.5 py-1 rounded-full border ${
                                    app.status === "Offer"
                                      ? "bg-emerald-50 text-emerald-700 border-emerald-200"
                                      : app.status === "Rejected"
                                      ? "bg-rose-50 text-rose-700 border-rose-200"
                                      : "bg-blue-50 text-blue-700 border-blue-200"
                                  }`}
                                >
                                  {app.status}
                                </span>
                              </div>
                            </div>

                            <div className="flex flex-wrap items-center gap-4 text-xs bg-white border border-[#EAEAEA] rounded-lg px-3 py-2">
                              <span>
                                Resume: <strong className="capitalize">{app.resume_mode}</strong>
                              </span>
                              <span>
                                JD ATS Score: <strong>{Math.round(app.ats_score || 0)}/100</strong>
                              </span>
                              <span>
                                Role Match: <strong>{Math.round(app.match_score || 0)}%</strong>
                              </span>
                              <span>
                                Current Round: <strong>{app.current_round}</strong>
                              </span>
                            </div>

                            {!isFinalized ? (
                              <div className="flex flex-col sm:flex-row gap-2 pt-1">
                                <input
                                  type="text"
                                  value={feedbackByApp[app.id] || ""}
                                  onChange={(e) =>
                                    setFeedbackByApp((prev) => ({
                                      ...prev,
                                      [app.id]: e.target.value,
                                    }))
                                  }
                                  placeholder="Optional feedback for student..."
                                  className="flex-1 px-3 py-1.5 rounded-lg border border-[#EAEAEA] bg-white text-xs"
                                />
                                <button
                                  type="button"
                                  disabled={updatingAppId === app.id}
                                  onClick={() => handleStageAction(app.id, "cleared")}
                                  className="px-4 py-1.5 rounded-lg bg-emerald-600 text-white text-xs font-bold hover:bg-emerald-700 disabled:opacity-50"
                                >
                                  Pass Round
                                </button>
                                <button
                                  type="button"
                                  disabled={updatingAppId === app.id}
                                  onClick={() => handleStageAction(app.id, "rejected")}
                                  className="px-4 py-1.5 rounded-lg bg-rose-600 text-white text-xs font-bold hover:bg-rose-700 disabled:opacity-50"
                                >
                                  Reject
                                </button>
                              </div>
                            ) : (
                              app.feedback && (
                                <div className="text-xs text-neutral-600 italic">
                                  Feedback: {app.feedback}
                                </div>
                              )
                            )}
                          </div>
                        );
                      })}
                    </div>
                  )}
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
