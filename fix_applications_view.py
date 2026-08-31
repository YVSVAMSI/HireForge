import re

with open('frontend/src/components/student/workspace/ApplicationsView.js', 'r') as f:
    content = f.read()

new_applications_view = """import React from "react";

export default function ApplicationsView({ applications, setApplications, setActiveTab }) {
  const ROUNDS = ["Applied", "Online Assessment", "Technical Round 1", "Technical Round 2", "HR", "Offer"];

  const updateRoundStatus = (appId, roundName, newStatus) => {
    setApplications(prev => prev.map(app => {
      if (app.id !== appId) return app;
      const updatedRounds = app.rounds.map(r => r.name === roundName ? { ...r, status: newStatus } : r);
      if (newStatus === "cleared") {
        const nextIdx = ROUNDS.indexOf(roundName) + 1;
        if (nextIdx < ROUNDS.length) {
           updatedRounds[nextIdx].status = "pending";
        }
      }
      return { ...app, rounds: updatedRounds };
    }));
  };

  return (
    <div className="flex flex-col gap-6 w-full mt-4 font-sans text-neutral-900">
      <div className="flex justify-between items-end">
        <div>
          <h2 className="text-2xl font-bold text-neutral-900">My Applications</h2>
          <p className="text-sm text-neutral-600 mt-1">Manage your active processes and upcoming rounds.</p>
        </div>
      </div>

      <div className="bg-white border border-neutral-200 rounded-xl shadow-sm overflow-hidden">
        <table className="w-full text-left border-collapse">
          <thead>
            <tr className="bg-neutral-50 border-b border-neutral-200 text-[11px] font-bold tracking-widest text-neutral-500 uppercase">
              <th className="p-4 pl-6">Company</th>
              <th className="p-4">Role</th>
              <th className="p-4">Resume Used</th>
              <th className="p-4">Resume Fit</th>
              <th className="p-4">Current Round</th>
              <th className="p-4">Status</th>
              <th className="p-4 pr-6 text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="text-sm text-neutral-800">
            {applications.map(app => {
              const currentRound = app.rounds.find(r => r.status === "pending") || app.rounds.find(r => r.status === "upcoming") || app.rounds[app.rounds.length-1];
              const isRejected = app.rounds.some(r => r.status === "rejected");
              const isOffer = app.rounds.some(r => r.name === "Offer" && r.status === "cleared");

              let statusColor = "bg-neutral-100 text-neutral-700 border-neutral-200";
              if (isRejected) statusColor = "bg-rose-50 text-rose-700 border-rose-200";
              else if (isOffer) statusColor = "bg-emerald-50 text-emerald-700 border-emerald-200";
              else if (currentRound.status === "pending") statusColor = "bg-blue-50 text-blue-700 border-blue-200";
              
              const displayStatus = isRejected ? "Rejected" : isOffer ? "Offer Received" : "In Progress";

              return (
                <tr key={app.id} className="border-b border-neutral-100 last:border-0 hover:bg-neutral-50/50 transition-colors group">
                  <td className="p-4 pl-6 font-bold text-neutral-900">{app.company}</td>
                  <td className="p-4 font-medium">{app.title}</td>
                  <td className="p-4 text-neutral-500 text-xs">
                    {app.resumeUsed === "general" ? "General" : "Specific"}
                  </td>
                  <td className="p-4">
                    <span className={`inline-flex items-center justify-center px-2 py-0.5 rounded text-xs font-bold ${app.fitScore >= 80 ? 'bg-emerald-50 text-emerald-700' : app.fitScore >= 50 ? 'bg-amber-50 text-amber-700' : 'bg-rose-50 text-rose-700'}`}>
                      {app.fitScore}%
                    </span>
                  </td>
                  <td className="p-4 font-medium text-neutral-600">{currentRound.name}</td>
                  <td className="p-4">
                    <span className={`inline-flex items-center justify-center px-2 py-0.5 rounded text-xs font-bold border ${statusColor}`}>
                      {displayStatus}
                    </span>
                  </td>
                  <td className="p-4 pr-6 text-right space-x-2">
                    {!isRejected && !isOffer && currentRound.status === "pending" && (
                      <>
                        <button onClick={() => updateRoundStatus(app.id, currentRound.name, "cleared")} className="px-3 py-1.5 text-xs font-bold bg-emerald-50 text-emerald-700 hover:bg-emerald-100 border border-emerald-200 rounded transition-colors">
                          Pass
                        </button>
                        <button onClick={() => updateRoundStatus(app.id, currentRound.name, "rejected")} className="px-3 py-1.5 text-xs font-bold bg-rose-50 text-rose-700 hover:bg-rose-100 border border-rose-200 rounded transition-colors">
                          Reject
                        </button>
                      </>
                    )}
                  </td>
                </tr>
              );
            })}
            {applications.length === 0 && (
              <tr>
                <td colSpan={7} className="p-8 text-center text-neutral-500 bg-white">
                  You haven't applied to any opportunities yet.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
"""

with open('frontend/src/components/student/workspace/ApplicationsView.js', 'w') as f:
    f.write(new_applications_view)

print("ApplicationsView updated to compact table layout")
