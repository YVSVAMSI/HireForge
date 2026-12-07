import React, { useMemo, useState, useEffect } from "react";

export default function PreparationView({
  applications,
  setActiveTab,
  onStartInterview,
  // AI Career Assistant
  chatHistory,
  chatMessage,
  setChatMessage,
  chatLoading,
  onSendChatMessage,
  onLoadChatHistory,
  chatEndRef,
  // Mock Interview
  interviewRole,
  setInterviewRole,
  onGenerateMockInterview,
  loading,
  // Learning Roadmap
  roadmap,
  onToggleWeek,
  // Resume Optimizer
  targetRole,
  setTargetRole,
  optimizing,
  optimizedResume,
  onOptimizeResume,
}) {
  const [prepTool, setPrepTool] = useState("assistant"); // "assistant" | "interview" | "roadmap" | "optimizer"

  useEffect(() => {
    if (onLoadChatHistory) {
      onLoadChatHistory();
    }
  }, []);

  const upcomingRound = useMemo(() => {
    for (const app of applications) {
      if (app.status === "Rejected" || app.rounds?.some((r) => r.status === "rejected")) continue;
      const pending = app.rounds?.find((r) => r.status === "pending");
      if (pending) {
        return { company: app.company, title: app.title, round: pending.name };
      }
    }
    return null;
  }, [applications]);

  useEffect(() => {
    if (upcomingRound?.title && !targetRole) {
      setTargetRole(upcomingRound.title);
    }
  }, [upcomingRound]);

  // Aggregate missing skills across active applications
  const missingSkillStats = useMemo(() => {
    const stats = {};
    applications.forEach((app) => {
      if (app.status === "Rejected" || app.rounds?.some((r) => r.status === "rejected")) return;

      (app.missingSkills || app.missing_skills || []).forEach((skill) => {
        if (!stats[skill]) {
          stats[skill] = { count: 0, companies: [] };
        }
        stats[skill].count += 1;
        if (!stats[skill].companies.includes(app.company)) {
          stats[skill].companies.push(app.company);
        }
      });
    });

    return Object.entries(stats)
      .map(([skill, data]) => ({ skill, ...data }))
      .sort((a, b) => b.count - a.count);
  }, [applications]);

  const QUICK_PROMPTS = [
    upcomingRound
      ? `How should I prepare for ${upcomingRound.company} ${upcomingRound.round}?`
      : "How can I improve my ATS score?",
    "What skills should I focus on next?",
    "Create a 4-week placement prep plan",
    "Give me 3 technical interview questions for my profile",
  ];

  const weeks = roadmap?.weeks || roadmap?.plan || [];

  return (
    <div className="flex flex-col gap-6 w-full mt-4">
      {/* Header + Upcoming Round Context */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 bg-white border border-neutral-200 rounded-xl p-5 shadow-sm">
        <div>
          <h2 className="text-lg font-bold text-neutral-900">
            Preparation & AI Career Co-Pilot
          </h2>
          <p className="text-sm text-neutral-600 mt-1">
            {upcomingRound
              ? `Preparing for ${upcomingRound.company} (${upcomingRound.title}) — ${upcomingRound.round}.`
              : "Practice mock interviews, chat with the AI Career Assistant, and follow your personalized roadmap."}
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          {[
            { id: "assistant", label: "AI Career Assistant" },
            { id: "interview", label: "Mock Interview" },
            { id: "roadmap", label: "Learning Roadmap" },
            { id: "optimizer", label: "Resume Optimizer" },
          ].map((t) => (
            <button
              key={t.id}
              type="button"
              onClick={() => setPrepTool(t.id)}
              className={`px-3.5 py-2 rounded-lg text-xs font-bold transition-colors ${
                prepTool === t.id
                  ? "bg-neutral-900 text-white"
                  : "bg-neutral-100 text-neutral-700 hover:bg-neutral-200"
              }`}
            >
              {t.label}
            </button>
          ))}
        </div>
      </div>

      {/* 1. AI Career Assistant */}
      {prepTool === "assistant" && (
        <div className="bg-white border border-neutral-200 rounded-xl p-6 shadow-sm flex flex-col gap-4">
          <div className="flex flex-wrap justify-between items-center gap-2 border-b border-neutral-100 pb-3">
            <div>
              <h3 className="text-base font-bold text-neutral-900">
                AI Career Assistant
              </h3>
              <p className="text-xs text-neutral-500">
                Ask about your resume, ATS score, interview strategy, or missing skills.
              </p>
            </div>
          </div>

          <div className="flex flex-wrap gap-2">
            {QUICK_PROMPTS.map((qp) => (
              <button
                key={qp}
                type="button"
                onClick={() => {
                  setChatMessage(qp);
                }}
                className="text-xs px-3 py-1.5 rounded-full border border-neutral-200 bg-neutral-50 hover:border-neutral-400 text-neutral-700 transition-colors"
              >
                {qp}
              </button>
            ))}
          </div>

          <div className="border border-neutral-200 rounded-xl bg-neutral-50/50 p-4 h-80 overflow-y-auto space-y-3">
            {(!chatHistory || chatHistory.length === 0) ? (
              <div className="h-full flex flex-col items-center justify-center text-center text-neutral-500 text-sm px-6">
                <div className="font-semibold text-neutral-700 mb-1">
                  Start a conversation with your Career Co-Pilot
                </div>
                <p className="text-xs max-w-md">
                  Click one of the prompts above or type your own question below to get personalized guidance based on your resume and target drives.
                </p>
              </div>
            ) : (
              chatHistory.map((msg, idx) => (
                <div
                  key={idx}
                  className={`flex flex-col ${
                    msg.role === "user" ? "items-end" : "items-start"
                  }`}
                >
                  <div
                    className={`max-w-[85%] rounded-xl px-4 py-3 text-sm whitespace-pre-wrap ${
                      msg.role === "user"
                        ? "bg-neutral-900 text-white"
                        : "bg-white border border-neutral-200 text-neutral-800"
                    }`}
                  >
                    {msg.content}
                  </div>
                  {msg.suggestions?.length > 0 && (
                    <div className="flex flex-wrap gap-1.5 mt-2">
                      {msg.suggestions.map((sug, sIdx) => (
                        <button
                          key={sIdx}
                          type="button"
                          onClick={() => setChatMessage(sug)}
                          className="text-[11px] px-2.5 py-1 rounded-full bg-[#E6FAFA] text-[#008080] font-medium hover:opacity-80"
                        >
                          {sug}
                        </button>
                      ))}
                    </div>
                  )}
                </div>
              ))
            )}
            {chatLoading && (
              <div className="text-xs text-neutral-500 italic">
                Assistant is thinking...
              </div>
            )}
            <div ref={chatEndRef} />
          </div>

          <form onSubmit={onSendChatMessage} className="flex gap-2">
            <input
              type="text"
              value={chatMessage}
              onChange={(e) => setChatMessage(e.target.value)}
              placeholder="Ask anything about your resume, JD fit, or upcoming interview..."
              className="flex-1 px-4 py-3 rounded-xl border border-neutral-200 text-sm focus:outline-none focus:border-neutral-900"
            />
            <button
              type="submit"
              disabled={chatLoading || !chatMessage.trim()}
              className="px-6 py-3 rounded-xl bg-neutral-900 text-white text-sm font-bold hover:bg-neutral-800 disabled:opacity-50"
            >
              {chatLoading ? "Sending..." : "Send"}
            </button>
          </form>
        </div>
      )}

      {/* 2. Mock Interview Simulator */}
      {prepTool === "interview" && (
        <div className="bg-white border border-neutral-200 rounded-xl p-6 shadow-sm space-y-5">
          <div>
            <h3 className="text-base font-bold text-neutral-900">
              AI Mock Interview Practice
            </h3>
            <p className="text-xs text-neutral-500 mt-1">
              Generate a tailored 5-question interview session based on your resume skills and target role, with automated scoring and feedback.
            </p>
          </div>

          <div className="flex flex-col sm:flex-row gap-3">
            <input
              type="text"
              value={interviewRole}
              onChange={(e) => setInterviewRole(e.target.value)}
              placeholder="Target Role (e.g. Software Engineer)"
              className="flex-1 px-4 py-2.5 rounded-xl border border-neutral-200 text-sm"
            />
            <button
              type="button"
              disabled={loading}
              onClick={onGenerateMockInterview}
              className="px-6 py-2.5 rounded-xl bg-neutral-900 text-white text-sm font-bold hover:bg-neutral-800 disabled:opacity-50"
            >
              {loading ? "Generating..." : "Start 5-Question Mock Interview →"}
            </button>
          </div>
        </div>
      )}

      {/* 3. Personalized Learning Roadmap */}
      {prepTool === "roadmap" && (
        <div className="bg-white border border-neutral-200 rounded-xl p-6 shadow-sm space-y-4">
          <div className="flex justify-between items-center">
            <div>
              <h3 className="text-base font-bold text-neutral-900">
                Personalized Learning Roadmap
              </h3>
              <p className="text-xs text-neutral-500 mt-1">
                Weekly skill-building plan generated from your resume gaps.
              </p>
            </div>
            {roadmap?.completion_pct !== undefined && (
              <span className="text-xs font-bold px-3 py-1 rounded-full bg-[#E6FAFA] text-[#008080]">
                {roadmap.completion_pct}% Completed
              </span>
            )}
          </div>

          {weeks.length === 0 ? (
            <div className="text-sm text-neutral-500 py-6 text-center bg-neutral-50 rounded-xl">
              Upload your primary resume or match a job to generate your weekly learning roadmap.
            </div>
          ) : (
            <div className="space-y-3">
              {weeks.map((wk, idx) => {
                const weekNum = wk.week || idx + 1;
                return (
                  <div
                    key={weekNum}
                    className="p-4 rounded-xl border border-neutral-200 bg-neutral-50/50 flex flex-col sm:flex-row sm:items-center justify-between gap-3"
                  >
                    <div>
                      <div className="text-sm font-bold text-neutral-900">
                        Week {weekNum}: {(wk.skills || []).join(", ") || wk.focus || "Skill Building"}
                      </div>
                      {wk.objectives?.length > 0 && (
                        <ul className="text-xs text-neutral-600 mt-1 list-disc pl-4 space-y-0.5">
                          {wk.objectives.map((g, gi) => (
                            <li key={gi}>{g}</li>
                          ))}
                        </ul>
                      )}
                      {wk.mini_project && (
                        <div className="text-xs text-neutral-700 mt-1">
                          <strong>Mini-project:</strong> {wk.mini_project}
                        </div>
                      )}
                      {wk.resources?.length > 0 && (
                        <div className="text-[11px] text-neutral-500 mt-1">
                          Resources: {wk.resources.map((r) => r.title).join(" · ")}
                        </div>
                      )}
                    </div>
                    <button
                      type="button"
                      onClick={() => onToggleWeek(weekNum, true)}
                      className="shrink-0 px-3.5 py-1.5 rounded-lg border border-neutral-300 bg-white hover:bg-emerald-50 hover:border-emerald-300 text-xs font-bold text-neutral-700"
                    >
                      Mark Week Complete ✓
                    </button>
                  </div>
                );
              })}
            </div>
          )}
        </div>
      )}

      {/* 4. Resume Optimizer */}
      {prepTool === "optimizer" && (
        <div className="bg-white border border-neutral-200 rounded-xl p-6 shadow-sm space-y-4">
          <div>
            <h3 className="text-base font-bold text-neutral-900">
              AI Resume Optimizer
            </h3>
            <p className="text-xs text-neutral-500 mt-1">
              Get Google-style bullet rewrites and optimization suggestions for a target role.
            </p>
          </div>
          <div className="flex flex-col sm:flex-row gap-3">
            <input
              type="text"
              value={targetRole}
              onChange={(e) => setTargetRole(e.target.value)}
              placeholder="Target Role (e.g. Backend Engineer)"
              className="flex-1 px-4 py-2.5 rounded-xl border border-neutral-200 text-sm"
            />
            <button
              type="button"
              disabled={optimizing}
              onClick={onOptimizeResume}
              className="px-6 py-2.5 rounded-xl bg-neutral-900 text-white text-sm font-bold hover:bg-neutral-800 disabled:opacity-50"
            >
              {optimizing ? "Optimizing..." : "Optimize Resume →"}
            </button>
          </div>

          {optimizedResume && (
            <div className="bg-neutral-50 border border-neutral-200 rounded-xl p-4 space-y-3 text-sm">
              {optimizedResume.sections?.map((sec, i) => (
                <div key={i} className="bg-white border border-neutral-200 rounded-lg p-3 space-y-2">
                  <div className="text-xs font-bold uppercase text-neutral-600">
                    {sec.section}
                  </div>
                  <div className="text-xs text-neutral-800 whitespace-pre-wrap">
                    {sec.optimized}
                  </div>
                  {sec.improvements?.length > 0 && (
                    <div className="flex flex-wrap gap-1.5">
                      {sec.improvements.map((imp, idx) => (
                        <span key={idx} className="text-[10px] px-2 py-0.5 rounded bg-emerald-50 text-emerald-700 font-semibold">
                          ✓ {imp}
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              ))}
              {optimizedResume.tips?.length > 0 && (
                <ul className="list-disc pl-5 text-xs text-neutral-700 space-y-1">
                  {optimizedResume.tips.map((s, i) => (
                    <li key={i}>{s}</li>
                  ))}
                </ul>
              )}
            </div>
          )}
        </div>
      )}

      {/* Skill Gaps Across Active Applications */}
      {missingSkillStats.length > 0 && (
        <div className="flex flex-col gap-3">
          <h3 className="text-sm font-bold tracking-widest text-neutral-400 uppercase">
            Skill Gaps From Active Applications
          </h3>
          {missingSkillStats.map((item) => {
            const priority = item.count >= 3 ? "HIGH" : item.count === 2 ? "MEDIUM" : "LOW";
            const priorityColors = {
              HIGH: "text-rose-700 bg-rose-50 border-rose-200",
              MEDIUM: "text-amber-700 bg-amber-50 border-amber-200",
              LOW: "text-emerald-700 bg-emerald-50 border-emerald-200",
            };

            return (
              <div
                key={item.skill}
                className="bg-white border border-neutral-200 rounded-lg p-5 flex flex-col md:flex-row justify-between md:items-center gap-5 shadow-sm hover:border-neutral-300 transition-colors"
              >
                <div className="flex-1">
                  <div className="flex items-center gap-4 mb-2">
                    <h4 className="text-lg font-bold text-neutral-900">{item.skill}</h4>
                    <span
                      className={`text-[10px] font-bold px-2 py-1 rounded border uppercase tracking-wider ${priorityColors[priority]}`}
                    >
                      Priority: {priority}
                    </span>
                  </div>
                  <p className="text-sm text-neutral-600">
                    Required by {item.count} applied{" "}
                    {item.count === 1 ? "company" : "companies"}:{" "}
                    <span className="font-medium text-neutral-800">
                      {item.companies.join(", ")}
                    </span>
                  </p>
                </div>

                <button
                  onClick={() => onStartInterview(item.skill)}
                  className="bg-neutral-900 text-white px-6 py-3 rounded-lg font-medium hover:bg-neutral-800 transition-colors text-sm whitespace-nowrap"
                >
                  Practice Interview →
                </button>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
