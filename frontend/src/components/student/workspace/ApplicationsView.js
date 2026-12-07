import React from "react";

export default function ApplicationsView({ applications }) {
  return (
    <div className="flex flex-col gap-6 w-full mt-4 font-sans text-neutral-900">
      <div className="flex justify-between items-end">
        <div>
          <h2 className="text-2xl font-bold text-neutral-900">My Applications</h2>
          <p className="text-sm text-neutral-600 mt-1">
            Official round-by-round progression managed by your college placement cell.
          </p>
        </div>
      </div>

      {applications.length === 0 ? (
        <div className="bg-white border border-neutral-200 rounded-xl p-12 text-center text-neutral-500 shadow-sm">
          You haven't applied to any opportunities yet.
        </div>
      ) : (
        <div className="space-y-4">
          {applications.map((app) => {
            const rounds = app.rounds || [];
            const isRejected =
              app.status === "Rejected" ||
              rounds.some((r) => r.status === "rejected");
            const isOffer =
              app.status === "Offer" ||
              rounds.some((r) => r.name === "Offer" && r.status === "cleared");
            const currentRound =
              app.current_round ||
              (
                rounds.find((r) => r.status === "pending") ||
                rounds.find((r) => r.status === "upcoming") ||
                rounds[rounds.length - 1]
              )?.name ||
              "Applied";

            let statusColor =
              "bg-blue-50 text-blue-700 border-blue-200";
            let displayStatus = "In Progress";
            if (isRejected) {
              statusColor = "bg-rose-50 text-rose-700 border-rose-200";
              displayStatus = "Rejected";
            } else if (isOffer) {
              statusColor = "bg-emerald-50 text-emerald-700 border-emerald-200";
              displayStatus = "Offer Received";
            }

            const resumeMode = app.resume_mode || app.resumeUsed || "general";
            const matchScore = Math.round(
              app.match_score ?? app.fitScore ?? 0
            );
            const atsScore = Math.round(app.ats_score ?? 0);

            return (
              <div
                key={app.id}
                className="bg-white border border-neutral-200 rounded-xl p-6 shadow-sm space-y-5"
              >
                {/* Header */}
                <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
                  <div>
                    <div className="flex items-center gap-3 flex-wrap">
                      <h3 className="text-lg font-bold text-neutral-900">
                        {app.company}
                      </h3>
                      <span className="text-sm font-medium text-neutral-600">
                        — {app.title}
                      </span>
                      <span
                        className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-bold border ${statusColor}`}
                      >
                        {displayStatus}
                      </span>
                    </div>
                    <div className="text-xs text-neutral-500 mt-1 flex flex-wrap gap-4">
                      <span>
                        Resume:{" "}
                        <strong className="capitalize text-neutral-700">
                          {resumeMode}
                        </strong>
                        {app.tailored_filename ? ` (${app.tailored_filename})` : ""}
                      </span>
                      <span>
                        ATS Score:{" "}
                        <strong className="text-neutral-700">
                          {atsScore}/100
                        </strong>
                      </span>
                      <span>
                        Role Match:{" "}
                        <strong className="text-neutral-700">
                          {matchScore}%
                        </strong>
                      </span>
                      <span>
                        Current Stage:{" "}
                        <strong className="text-neutral-800">
                          {currentRound}
                        </strong>
                      </span>
                    </div>
                  </div>
                </div>

                {/* Read-only Step-by-Step Round Tracker */}
                <div className="pt-2 overflow-x-auto">
                  <div className="flex items-center min-w-[620px]">
                    {rounds.map((r, idx) => {
                      const isLast = idx === rounds.length - 1;
                      const cleared = r.status === "cleared";
                      const pending = r.status === "pending";
                      const rejected = r.status === "rejected";

                      const nodeClass = cleared
                        ? "bg-emerald-600 text-white border-emerald-600"
                        : rejected
                        ? "bg-rose-600 text-white border-rose-600"
                        : pending
                        ? "bg-blue-600 text-white border-blue-600 ring-4 ring-blue-100"
                        : "bg-white text-neutral-400 border-neutral-300";

                      const labelClass = cleared
                        ? "text-emerald-700 font-semibold"
                        : rejected
                        ? "text-rose-700 font-bold"
                        : pending
                        ? "text-blue-700 font-bold"
                        : "text-neutral-400 font-medium";

                      const connectorClass = cleared
                        ? "bg-emerald-500"
                        : rejected
                        ? "bg-rose-300"
                        : "bg-neutral-200";

                      return (
                        <React.Fragment key={`${app.id}-${r.name}-${idx}`}>
                          <div className="flex flex-col items-center text-center min-w-[92px]">
                            <div
                              className={`w-8 h-8 rounded-full border-2 flex items-center justify-center text-xs font-bold transition-all ${nodeClass}`}
                            >
                              {cleared
                                ? "✓"
                                : rejected
                                ? "✕"
                                : pending
                                ? "●"
                                : idx + 1}
                            </div>
                            <span className={`text-[11px] mt-2 leading-tight ${labelClass}`}>
                              {r.name}
                            </span>
                          </div>
                          {!isLast && (
                            <div
                              className={`flex-1 h-0.5 -mt-5 mx-1 ${connectorClass}`}
                            />
                          )}
                        </React.Fragment>
                      );
                    })}
                  </div>
                </div>

                {/* Rejection / Admin Feedback Callout */}
                {(app.rejected_round || app.feedback) && (
                  <div
                    className={`p-3.5 rounded-lg border text-xs ${
                      isRejected
                        ? "bg-rose-50 border-rose-200 text-rose-900"
                        : "bg-neutral-50 border-neutral-200 text-neutral-700"
                    }`}
                  >
                    {app.rejected_round && (
                      <div className="font-bold">
                        Stopped at round: {app.rejected_round}
                      </div>
                    )}
                    {app.feedback && (
                      <div className="mt-0.5">
                        <strong>Admin Feedback:</strong> {app.feedback}
                      </div>
                    )}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
