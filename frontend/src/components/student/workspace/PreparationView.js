import React, { useMemo } from "react";

export default function PreparationView({ applications, setActiveTab, onStartInterview }) {
  // Aggregate missing skills across applications
  const missingSkillStats = useMemo(() => {
    const stats = {};
    applications.forEach(app => {
      // Only count active apps
      if (app.rounds.some(r => r.status === "rejected")) return;
      
      app.missingSkills?.forEach(skill => {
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

  return (
    <div className="flex flex-col gap-5 w-full mt-4">
      <div>
        <h2 className="text-lg font-bold text-neutral-900">Preparation Focus</h2>
        <p className="text-base text-neutral-600 mt-1">Based on the gaps between your resume and your active applications.</p>
      </div>

      {missingSkillStats.length > 0 ? (
        <div className="flex flex-col gap-5">
          {missingSkillStats.map((item, idx) => {
            const priority = item.count >= 3 ? "HIGH" : item.count === 2 ? "MEDIUM" : "LOW";
            const priorityColors = {
              "HIGH": "text-rose-700 bg-rose-50 border-rose-200",
              "MEDIUM": "text-amber-700 bg-amber-50 border-amber-200",
              "LOW": "text-emerald-700 bg-emerald-50 border-emerald-200"
            };

            return (
              <div key={item.skill} className="bg-white border border-neutral-200 rounded-lg p-5 flex flex-col md:flex-row justify-between md:items-center gap-5 shadow-sm hover:border-neutral-300 transition-colors">
                <div className="flex-1">
                  <div className="flex items-center gap-4 mb-2">
                    <h3 className="text-lg font-bold text-neutral-900">{item.skill}</h3>
                    <span className={`text-[10px] font-bold px-2 py-1 rounded border uppercase tracking-wider ${priorityColors[priority]}`}>
                      Priority: {priority}
                    </span>
                  </div>
                  <p className="text-sm text-neutral-600">
                    Required by {item.count} applied {item.count === 1 ? 'company' : 'companies'}: <span className="font-medium text-neutral-800">{item.companies.join(", ")}</span>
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
      ) : (
        <div className="bg-white border border-neutral-200 rounded-lg p-12 text-center shadow-sm">
          <h3 className="text-lg font-bold text-neutral-900 mb-2">You're fully aligned!</h3>
          <p className="text-base text-neutral-600 mb-6">You don't have any missing skills for your active applications right now.</p>
          <button onClick={() => setActiveTab("opportunities")} className="bg-neutral-900 text-white px-6 py-3 rounded-lg font-medium hover:bg-neutral-800 transition-colors text-sm">
            Find more opportunities
          </button>
        </div>
      )}
    </div>
  );
}
