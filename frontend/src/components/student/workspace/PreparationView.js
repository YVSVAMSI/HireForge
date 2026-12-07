import React, { useState, useEffect, useRef } from "react";
import { useSearchParams, useNavigate } from "react-router-dom";
import client from "../../../api/client";

function FormattedMessage({ content }) {
  const parts = String(content || "").split(/(```[\s\S]*?```)/g);
  return (
    <div className="space-y-2 text-sm leading-relaxed">
      {parts.map((part, idx) => {
        if (part.startsWith("```") && part.endsWith("```")) {
          const inner = part.slice(3, -3).replace(/^[a-zA-Z0-9_-]+\n/, "");
          return (
            <pre
              key={idx}
              className="bg-neutral-900 text-neutral-100 rounded-lg p-3 overflow-x-auto text-xs font-mono"
            >
              <code>{inner}</code>
            </pre>
          );
        }
        const lines = part.split("\n");
        return (
          <div key={idx} className="space-y-1">
            {lines.map((line, lIdx) => {
              if (!line.trim()) return <div key={lIdx} className="h-1" />;
              const segments = line.split(/(`[^`]+`|\*\*[^*]+\*\*)/g);
              return (
                <p key={lIdx} className="whitespace-pre-wrap">
                  {segments.map((seg, sIdx) => {
                    if (seg.startsWith("`") && seg.endsWith("`")) {
                      return (
                        <code
                          key={sIdx}
                          className="bg-neutral-200/70 text-neutral-900 px-1.5 py-0.5 rounded text-xs font-mono"
                        >
                          {seg.slice(1, -1)}
                        </code>
                      );
                    }
                    if (seg.startsWith("**") && seg.endsWith("**")) {
                      return (
                        <strong key={sIdx} className="font-semibold">
                          {seg.slice(2, -2)}
                        </strong>
                      );
                    }
                    return <React.Fragment key={sIdx}>{seg}</React.Fragment>;
                  })}
                </p>
              );
            })}
          </div>
        );
      })}
    </div>
  );
}

export default function PreparationView({ initialJobId = null }) {
  const [searchParams, setSearchParams] = useSearchParams();
  const navigate = useNavigate();

  const [eligibleJobs, setEligibleJobs] = useState([]);
  const [selectedJobId, setSelectedJobId] = useState(
    initialJobId || searchParams.get("jobId") || ""
  );
  const [contextData, setContextData] = useState(null);
  const [loadingJobs, setLoadingJobs] = useState(true);
  const [loadingContext, setLoadingContext] = useState(false);
  const [contextError, setContextError] = useState("");

  const [activeSection, setActiveSection] = useState("chat"); // "chat" | "roadmap" | "overview"
  const [messages, setMessages] = useState([]);
  const [chatInput, setChatInput] = useState("");
  const [sending, setSending] = useState(false);
  const [chatError, setChatError] = useState("");
  const [togglingTopic, setTogglingTopic] = useState(null);
  const chatEndRef = useRef(null);

  useEffect(() => {
    const paramJobId = initialJobId || searchParams.get("jobId");
    if (paramJobId && paramJobId !== selectedJobId) {
      setSelectedJobId(paramJobId);
    }
  }, [initialJobId, searchParams]);

  useEffect(() => {
    const fetchEligible = async () => {
      setLoadingJobs(true);
      try {
        const res = await client.get("/placements/eligible");
        const list = res.data || [];
        setEligibleJobs(list);
        if (list.length > 0) {
          const urlJobId = initialJobId || searchParams.get("jobId");
          const match = urlJobId && list.find((j) => j.id === urlJobId);
          setSelectedJobId(match ? match.id : list[0].id);
        }
      } catch (err) {
        console.error("Failed to fetch eligible placements:", err);
        setContextError("Could not load your eligible placements.");
      } finally {
        setLoadingJobs(false);
      }
    };
    fetchEligible();
  }, []);

  useEffect(() => {
    if (!selectedJobId) {
      setContextData(null);
      setMessages([]);
      return;
    }

    const fetchContext = async () => {
      setLoadingContext(true);
      setContextError("");
      setChatError("");
      try {
        const res = await client.get(`/preparation/${selectedJobId}/context`);
        setContextData(res.data);
        setMessages(res.data.messages || []);
      } catch (err) {
        const detail = err.response?.data?.detail;
        setContextError(
          typeof detail === "string"
            ? detail
            : detail?.message || "Failed to load preparation workspace for this role."
        );
        setContextData(null);
      } finally {
        setLoadingContext(false);
      }
    };
    fetchContext();
  }, [selectedJobId]);

  useEffect(() => {
    if (chatEndRef.current) {
      chatEndRef.current.scrollIntoView({ behavior: "smooth" });
    }
  }, [messages, sending]);

  const handleJobChange = (newJobId) => {
    setSelectedJobId(newJobId);
    if (searchParams.has("jobId")) {
      setSearchParams({ jobId: newJobId });
    }
  };

  const sendMessage = async (textToSend) => {
    const trimmed = (textToSend ?? chatInput).trim();
    if (!trimmed || !selectedJobId || sending) return;

    setChatError("");
    setSending(true);
    setChatInput("");

    // Optimistic user bubble
    const optimisticMsg = {
      role: "user",
      content: trimmed,
      timestamp: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, optimisticMsg]);

    try {
      const res = await client.post(`/preparation/${selectedJobId}/chat`, {
        message: trimmed,
      });
      setMessages(res.data.messages || []);
    } catch (err) {
      // Remove optimistic message on failure and show the real AI provider error
      setMessages((prev) => prev.slice(0, -1));
      setChatInput(trimmed);
      const detail = err.response?.data?.detail;
      setChatError(
        typeof detail === "string"
          ? detail
          : "AI Mentor failed to respond. Check your API key configuration on the backend."
      );
    } finally {
      setSending(false);
    }
  };

  const handleClearChat = async () => {
    if (!selectedJobId) return;
    try {
      await client.delete(`/preparation/${selectedJobId}/chat`);
      setMessages([]);
      setChatError("");
    } catch (err) {
      setChatError("Could not clear chat history.");
    }
  };

  const handleToggleTopic = async (topicId, currentCompleted) => {
    if (!selectedJobId) return;
    setTogglingTopic(topicId);
    try {
      const res = await client.patch(`/preparation/${selectedJobId}/progress`, {
        topic_id: topicId,
        completed: !currentCompleted,
      });
      setContextData((prev) =>
        prev
          ? {
              ...prev,
              roadmap: res.data.roadmap,
              progress: res.data.progress,
            }
          : prev
      );
    } catch (err) {
      console.error("Failed to update topic progress:", err);
    } finally {
      setTogglingTopic(null);
    }
  };

  if (loadingJobs) {
    return (
      <div className="bg-white border border-neutral-200 rounded-xl p-10 text-center text-sm text-neutral-500 mt-4">
        Loading your eligible placements...
      </div>
    );
  }

  if (eligibleJobs.length === 0) {
    return (
      <div className="bg-white border border-neutral-200 rounded-xl p-10 text-center space-y-4 mt-4">
        <h3 className="text-lg font-bold text-neutral-900">
          No Eligible Placement Drives Available Yet
        </h3>
        <p className="text-sm text-neutral-600 max-w-md mx-auto">
          Make sure your academic eligibility profile (CGPA, 10th %, 12th %, Branch, Backlogs) is updated, or wait for your placement admin to publish a drive you qualify for.
        </p>
        <div className="flex justify-center gap-3">
          <button
            type="button"
            onClick={() => navigate("/profile")}
            className="px-5 py-2.5 rounded-xl bg-neutral-900 text-white text-sm font-semibold hover:bg-neutral-800"
          >
            Update Academic Profile
          </button>
          <button
            type="button"
            onClick={() => navigate("/workspace")}
            className="px-5 py-2.5 rounded-xl border border-neutral-200 text-sm font-semibold hover:bg-neutral-50"
          >
            View All Drives
          </button>
        </div>
      </div>
    );
  }

  const job = contextData?.job;
  const missingSkills = contextData?.missing_skills || [];
  const matchingSkills = contextData?.matching_skills || [];
  const roadmap = contextData?.roadmap || [];
  const progress = contextData?.progress || {
    completed_count: 0,
    total_count: 0,
    completion_pct: 0,
  };
  const nextRound =
    (job?.rounds || []).find((r) => !["applied", "offer"].includes(r.toLowerCase())) ||
    "Technical Interview";

  const starterPrompts = job
    ? [
        missingSkills.length > 0
          ? `Explain ${missingSkills[0]} with a practical example for ${job.company}`
          : `Give me a challenging technical question for ${job.title} at ${job.company}`,
        `How should I prepare for ${job.company}'s ${nextRound}?`,
        `Give me a coding exercise aligned with ${job.title} and give hints first`,
        `What are the most important SQL / CS concepts for this JD?`,
      ]
    : [];

  return (
    <div className="flex flex-col gap-5 w-full mt-4">
      {/* Top Bar: Non-overlapping stacked rows */}
      <div className="bg-white border border-neutral-200 rounded-xl p-5 shadow-sm space-y-4">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div className="space-y-1.5 min-w-0 flex-1">
            <div className="text-[11px] font-bold uppercase tracking-widest text-[#008080]">
              Target Eligible Placement
            </div>
            <select
              value={selectedJobId}
              onChange={(e) => handleJobChange(e.target.value)}
              className="w-full md:w-auto md:min-w-[320px] max-w-full px-3.5 py-2.5 rounded-xl border border-neutral-300 bg-neutral-50 font-bold text-neutral-900 text-sm focus:outline-none focus:border-black"
            >
              {eligibleJobs.map((ej) => (
                <option key={ej.id} value={ej.id}>
                  {ej.company} — {ej.title}
                </option>
              ))}
            </select>
          </div>

          <div className="flex items-center justify-between md:justify-end gap-4 shrink-0">
            <div className="md:text-right">
              <div className="text-[11px] font-bold uppercase text-neutral-400">
                Roadmap Progress
              </div>
              <div className="text-sm font-bold text-neutral-900">
                {progress.completed_count} / {progress.total_count} topics ({progress.completion_pct}%)
              </div>
            </div>
          </div>
        </div>

        {job && (
          <div className="pt-3 border-t border-neutral-100 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div className="flex flex-wrap items-center gap-1.5 text-xs text-neutral-600">
              <span className="font-bold text-neutral-500 uppercase text-[10px] mr-1">Rounds:</span>
              {(job.rounds || []).map((r, i) => (
                <React.Fragment key={`${r}-${i}`}>
                  <span className="px-2 py-0.5 rounded bg-neutral-100 text-neutral-800 font-medium">
                    {r}
                  </span>
                  {i < (job.rounds || []).length - 1 && (
                    <span className="text-neutral-400">→</span>
                  )}
                </React.Fragment>
              ))}
            </div>

            <div className="flex gap-1.5 bg-neutral-100 p-1 rounded-xl self-start sm:self-auto shrink-0">
              {[
                { id: "chat", label: "AI Mentor Chat" },
                { id: "roadmap", label: "Roadmap" },
                { id: "overview", label: "Job & Gaps" },
              ].map((tab) => (
                <button
                  key={tab.id}
                  type="button"
                  onClick={() => setActiveSection(tab.id)}
                  className={`px-3.5 py-2 rounded-lg text-xs font-bold transition-colors whitespace-nowrap ${
                    activeSection === tab.id
                      ? "bg-neutral-900 text-white"
                      : "text-neutral-600 hover:text-neutral-900"
                  }`}
                >
                  {tab.label}
                </button>
              ))}
            </div>
          </div>
        )}
      </div>

      {contextError && (
        <div className="p-4 bg-rose-50 border border-rose-200 rounded-xl text-rose-800 text-sm font-medium">
          {contextError}
        </div>
      )}

      {loadingContext ? (
        <div className="bg-white border border-neutral-200 rounded-xl p-10 text-center text-sm text-neutral-500">
          Loading preparation context...
        </div>
      ) : (
        contextData && (
          <>
            {/* Compact Skill Gap Strip */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="bg-white border border-neutral-200 rounded-xl p-4">
                <div className="text-xs font-bold uppercase text-emerald-700 mb-2">
                  Matching Skills ({matchingSkills.length})
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {matchingSkills.length > 0 ? (
                    matchingSkills.map((s) => (
                      <span
                        key={s}
                        className="px-2.5 py-1 rounded-md bg-emerald-50 text-emerald-800 border border-emerald-200 text-xs font-medium"
                      >
                        ✓ {s}
                      </span>
                    ))
                  ) : (
                    <span className="text-xs text-neutral-500">
                      No matching required skills detected yet.
                    </span>
                  )}
                </div>
              </div>

              <div className="bg-white border border-neutral-200 rounded-xl p-4">
                <div className="text-xs font-bold uppercase text-rose-700 mb-2">
                  Missing Skills / Focus Areas ({missingSkills.length})
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {missingSkills.length > 0 ? (
                    missingSkills.map((s) => (
                      <span
                        key={s}
                        className="px-2.5 py-1 rounded-md bg-rose-50 text-rose-800 border border-rose-200 text-xs font-medium"
                      >
                        ✕ {s}
                      </span>
                    ))
                  ) : (
                    <span className="text-xs text-emerald-700 font-medium">
                      All listed required skills matched! Focus on round readiness & depth.
                    </span>
                  )}
                </div>
              </div>
            </div>

            {/* 1. AI MENTOR CHAT BOX */}
            {activeSection === "chat" && (
              <div className="bg-white border border-neutral-200 rounded-xl shadow-sm overflow-hidden flex flex-col">
                <div className="px-5 py-4 border-b border-neutral-100 bg-neutral-50 flex flex-wrap justify-between items-center gap-3">
                  <div>
                    <h3 className="text-base font-bold text-neutral-900">
                      AI Preparation Mentor — {job.company} ({job.title})
                    </h3>
                    <p className="text-xs text-neutral-500">
                      Context-aware mentor using your resume, this job's JD, your skill gaps, and conversation history.
                    </p>
                  </div>
                  {messages.length > 0 && (
                    <button
                      type="button"
                      onClick={handleClearChat}
                      className="text-xs font-semibold text-neutral-500 hover:text-rose-600 px-3 py-1.5 rounded-lg border border-neutral-200 bg-white"
                    >
                      Clear Chat
                    </button>
                  )}
                </div>

                {/* Starter Prompts */}
                <div className="px-5 py-3 border-b border-neutral-100 flex flex-wrap gap-2 bg-white">
                  {starterPrompts.map((prompt) => (
                    <button
                      key={prompt}
                      type="button"
                      disabled={sending}
                      onClick={() => sendMessage(prompt)}
                      className="text-xs px-3 py-1.5 rounded-full border border-neutral-200 bg-neutral-50 hover:border-neutral-900 text-neutral-700 transition-colors disabled:opacity-50"
                    >
                      {prompt}
                    </button>
                  ))}
                </div>

                {/* Chat Messages */}
                <div className="p-5 h-[430px] overflow-y-auto space-y-4 bg-neutral-50/40">
                  {messages.length === 0 ? (
                    <div className="h-full flex flex-col items-center justify-center text-center text-neutral-500 px-6">
                      <div className="text-base font-semibold text-neutral-800 mb-1">
                        Ask anything about preparing for {job.company}
                      </div>
                      <p className="text-xs max-w-md">
                        Ask for concept explanations, coding exercises, SQL/DBMS queries, code reviews, or what to study next for your missing skills.
                      </p>
                    </div>
                  ) : (
                    messages.map((msg, idx) => {
                      const isUser = msg.role === "user";
                      return (
                        <div
                          key={idx}
                          className={`flex ${isUser ? "justify-end" : "justify-start"}`}
                        >
                          <div
                            className={`max-w-[85%] rounded-2xl px-4 py-3 ${
                              isUser
                                ? "bg-neutral-900 text-white"
                                : "bg-white border border-neutral-200 text-neutral-800 shadow-xs"
                            }`}
                          >
                            <div
                              className={`text-[10px] font-bold uppercase tracking-wider mb-1 ${
                                isUser ? "text-neutral-400" : "text-[#008080]"
                              }`}
                            >
                              {isUser ? "You" : "AI Mentor"}
                            </div>
                            <FormattedMessage content={msg.content} />
                          </div>
                        </div>
                      );
                    })
                  )}
                  {sending && (
                    <div className="flex justify-start">
                      <div className="bg-white border border-neutral-200 rounded-2xl px-4 py-3 text-xs text-neutral-500 italic">
                        AI Mentor is thinking...
                      </div>
                    </div>
                  )}
                  <div ref={chatEndRef} />
                </div>

                {chatError && (
                  <div className="mx-5 my-2 p-3 bg-rose-50 border border-rose-200 rounded-xl text-xs font-medium text-rose-800">
                    ⚠️ {chatError}
                  </div>
                )}

                {/* Input Bar */}
                <form
                  onSubmit={(e) => {
                    e.preventDefault();
                    sendMessage();
                  }}
                  className="p-4 border-t border-neutral-200 bg-white flex gap-2"
                >
                  <input
                    type="text"
                    value={chatInput}
                    onChange={(e) => setChatInput(e.target.value)}
                    placeholder={`Ask AI Mentor how to prepare for ${job.title} at ${job.company}...`}
                    className="flex-1 px-4 py-3 rounded-xl border border-neutral-200 text-sm focus:outline-none focus:border-neutral-900"
                  />
                  <button
                    type="submit"
                    disabled={sending || !chatInput.trim()}
                    className="px-6 py-3 rounded-xl bg-neutral-900 text-white text-sm font-bold hover:bg-neutral-800 disabled:opacity-50"
                  >
                    {sending ? "Sending..." : "Send"}
                  </button>
                </form>
              </div>
            )}

            {/* 2. PERSISTENT LEARNING ROADMAP */}
            {activeSection === "roadmap" && (
              <div className="bg-white border border-neutral-200 rounded-xl p-6 shadow-sm space-y-4">
                <div className="flex justify-between items-center border-b border-neutral-100 pb-3">
                  <div>
                    <h3 className="text-base font-bold text-neutral-900">
                      Job-Specific Learning Roadmap
                    </h3>
                    <p className="text-xs text-neutral-500">
                      Ordered by priority for {job.company} — {job.title}. Completion is saved to MongoDB.
                    </p>
                  </div>
                  <span className="text-xs font-bold px-3 py-1 rounded-full bg-[#E6FAFA] text-[#008080]">
                    {progress.completion_pct}% Complete
                  </span>
                </div>

                {roadmap.length === 0 ? (
                  <p className="text-sm text-neutral-500 py-6 text-center">
                    No roadmap topics generated for this drive.
                  </p>
                ) : (
                  <div className="space-y-3">
                    {roadmap.map((topic) => (
                      <div
                        key={topic.id}
                        className={`p-5 rounded-xl border transition-colors ${
                          topic.completed
                            ? "bg-emerald-50/40 border-emerald-200"
                            : "bg-neutral-50/60 border-neutral-200"
                        }`}
                      >
                        <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-3">
                          <div className="space-y-2 flex-1">
                            <div className="flex items-center gap-2 flex-wrap">
                              <span
                                className={`text-[10px] font-bold uppercase px-2 py-0.5 rounded border ${
                                  topic.priority_rank === 1
                                    ? "bg-rose-50 text-rose-700 border-rose-200"
                                    : topic.priority_rank === 2
                                    ? "bg-amber-50 text-amber-700 border-amber-200"
                                    : "bg-blue-50 text-blue-700 border-blue-200"
                                }`}
                              >
                                {topic.priority}
                              </span>
                              <h4 className="text-base font-bold text-neutral-900">
                                {topic.topic}
                              </h4>
                            </div>

                            <p className="text-xs text-neutral-700">
                              <strong>Why required:</strong> {topic.why_required}
                            </p>
                            {topic.concepts?.length > 0 && (
                              <p className="text-xs text-neutral-600">
                                <strong>Concepts:</strong> {topic.concepts.join(" · ")}
                              </p>
                            )}
                            {topic.exercises?.length > 0 && (
                              <p className="text-xs text-neutral-600">
                                <strong>Exercise:</strong> {topic.exercises[0]}
                              </p>
                            )}
                            {topic.expected_outcome && (
                              <p className="text-xs text-neutral-600">
                                <strong>Outcome:</strong> {topic.expected_outcome}
                              </p>
                            )}
                          </div>

                          <div className="flex sm:flex-col gap-2 shrink-0">
                            <button
                              type="button"
                              disabled={togglingTopic === topic.id}
                              onClick={() => handleToggleTopic(topic.id, topic.completed)}
                              className={`px-4 py-2 rounded-lg text-xs font-bold border transition-colors ${
                                topic.completed
                                  ? "bg-emerald-600 text-white border-emerald-600"
                                  : "bg-white text-neutral-800 border-neutral-300 hover:border-black"
                              }`}
                            >
                              {topic.completed ? "✓ Completed" : "Mark Completed"}
                            </button>
                            <button
                              type="button"
                              onClick={() => {
                                setActiveSection("chat");
                                sendMessage(
                                  `Teach me "${topic.topic}" with practical examples and a quick exercise for ${job.company}.`
                                );
                              }}
                              className="px-4 py-2 rounded-lg text-xs font-bold bg-neutral-900 text-white hover:bg-neutral-800"
                            >
                              Ask Mentor →
                            </button>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}

            {/* 3. JOB & GAP OVERVIEW */}
            {activeSection === "overview" && (
              <div className="bg-white border border-neutral-200 rounded-xl p-6 shadow-sm space-y-6">
                <div>
                  <h3 className="text-base font-bold text-neutral-900 mb-2">
                    Official Job Description — {job.company} ({job.title})
                  </h3>
                  <div className="bg-neutral-50 border border-neutral-200 rounded-xl p-4 text-sm text-neutral-700 whitespace-pre-wrap leading-relaxed">
                    {job.jd_text || job.description || "No detailed job description provided."}
                  </div>
                </div>

                {contextData.recommendations?.length > 0 && (
                  <div>
                    <h4 className="text-xs font-bold uppercase tracking-wider text-neutral-500 mb-3">
                      Job-Specific Improvement Recommendations
                    </h4>
                    <ul className="space-y-2 text-sm text-neutral-700 list-disc pl-5">
                      {contextData.recommendations.map((rec, i) => (
                        <li key={i}>{rec}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            )}
          </>
        )
      )}
    </div>
  );
}
