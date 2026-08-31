import re

with open('frontend/src/components/student/workspace/OverviewView.js', 'r') as f:
    content = f.read()

new_overview_view = """import React from "react";

export default function OverviewView({ profile, applications, setActiveTab }) {
  const activeApps = applications.filter(a => a.rounds.some(r => r.status === "pending" || r.status === "upcoming"));
  
  const upcomingRounds = [];
  activeApps.forEach(app => {
    const round = app.rounds.find(r => r.status === "pending") || app.rounds.find(r => r.status === "upcoming");
    if (round) {
      upcomingRounds.push({ company: app.company, title: app.title, round: round.name, date: app.dateApplied, missing: app.missingSkills });
    }
  });
  
  const nextRound = upcomingRounds[0];

  return (
    <div className="flex flex-col gap-8 w-full mt-4 font-sans text-neutral-900">
      
      {/* Actionable Banner */}
      <div className="flex flex-col md:flex-row justify-between items-center py-4 border-b border-neutral-200 gap-4">
        <div>
          <h2 className="text-xl font-bold text-neutral-900">Your Next Move</h2>
          {nextRound ? (
            <p className="text-sm text-neutral-600 mt-1">
              Prepare for <span className="font-semibold text-neutral-900">{nextRound.company} {nextRound.round}</span>. 
              {nextRound.missing?.length > 0 ? ` Focus on ${nextRound.missing[0]}.` : " Review fundamentals."}
            </p>
          ) : (
            <p className="text-sm text-neutral-600 mt-1">No immediate upcoming rounds. Start applying to new opportunities.</p>
          )}
        </div>
        <button 
          onClick={() => setActiveTab(nextRound ? "preparation" : "opportunities")}
          className="shrink-0 bg-neutral-900 text-white px-5 py-2.5 rounded-lg font-bold hover:bg-neutral-800 transition-colors text-sm"
        >
          {nextRound ? "Prepare Now →" : "View Opportunities →"}
        </button>
      </div>

      {/* 3-Column Compact Data Display */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
        
        {/* Active Applications */}
        <div>
          <div className="flex justify-between items-center mb-4">
            <h3 className="text-xs font-bold tracking-widest text-neutral-500 uppercase">Active Applications</h3>
            <button onClick={() => setActiveTab("applications")} className="text-xs font-bold text-neutral-400 hover:text-neutral-900 transition-colors">View All</button>
          </div>
          <div className="flex flex-col gap-3">
            {activeApps.slice(0, 5).map(app => (
              <div key={app.id} className="group flex justify-between items-center p-3 -mx-3 rounded-lg hover:bg-neutral-50 cursor-pointer transition-colors" onClick={() => setActiveTab("applications")}>
                <div>
                  <div className="text-sm font-bold text-neutral-900">{app.company}</div>
                  <div className="text-xs text-neutral-500">{app.title}</div>
                </div>
                <div className="text-xs font-semibold text-blue-700 bg-blue-50 px-2 py-1 rounded">In Progress</div>
              </div>
            ))}
            {activeApps.length === 0 && <div className="text-sm text-neutral-500">No active applications.</div>}
          </div>
        </div>

        {/* Upcoming Rounds */}
        <div>
          <h3 className="text-xs font-bold tracking-widest text-neutral-500 uppercase mb-4">Upcoming Rounds & Deadlines</h3>
          <div className="flex flex-col gap-3">
            {upcomingRounds.slice(0, 5).map((r, i) => (
              <div key={i} className="flex justify-between items-center p-3 -mx-3 rounded-lg border border-transparent hover:border-neutral-200 hover:shadow-sm transition-all bg-white cursor-pointer" onClick={() => setActiveTab("applications")}>
                <div>
                  <div className="text-sm font-bold text-neutral-900">{r.company}</div>
                  <div className="text-xs text-neutral-500">{r.round}</div>
                </div>
                <div className="text-xs font-medium text-neutral-400">Sep 5</div>
              </div>
            ))}
            {upcomingRounds.length === 0 && <div className="text-sm text-neutral-500">No upcoming rounds.</div>}
          </div>
        </div>

        {/* Placement Summary */}
        <div>
          <h3 className="text-xs font-bold tracking-widest text-neutral-500 uppercase mb-4">Placement Summary</h3>
          <div className="grid grid-cols-2 gap-3">
            <div className="p-4 bg-neutral-50 rounded-lg border border-neutral-100">
              <div className="text-2xl font-light text-neutral-900">{applications.length}</div>
              <div className="text-[10px] font-bold text-neutral-500 uppercase mt-1">Total Applied</div>
            </div>
            <div className="p-4 bg-emerald-50/50 rounded-lg border border-emerald-100">
              <div className="text-2xl font-light text-emerald-700">{applications.filter(a => a.rounds.some(r => r.name === "Offer" && r.status === "cleared")).length}</div>
              <div className="text-[10px] font-bold text-emerald-700 uppercase mt-1">Offers</div>
            </div>
            <div className="p-4 bg-cyan-50/50 rounded-lg border border-cyan-100">
              <div className="text-2xl font-light text-cyan-700">{applications.reduce((acc, app) => acc + app.rounds.filter(r => r.status === "cleared" && r.name !== "Applied").length, 0)}</div>
              <div className="text-[10px] font-bold text-cyan-700 uppercase mt-1">Rounds Cleared</div>
            </div>
            <div className="p-4 bg-rose-50/50 rounded-lg border border-rose-100">
              <div className="text-2xl font-light text-rose-700">{applications.filter(a => a.rounds.some(r => r.status === "rejected")).length}</div>
              <div className="text-[10px] font-bold text-rose-700 uppercase mt-1">Rejections</div>
            </div>
          </div>
        </div>

      </div>
    </div>
  );
}
"""

with open('frontend/src/components/student/workspace/OverviewView.js', 'w') as f:
    f.write(new_overview_view)

print("OverviewView updated to 3-column dense layout")
