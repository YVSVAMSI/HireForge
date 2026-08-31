import React from "react";

export default function ProgressView({ applications }) {
  // Aggregate stats
  const totalApps = applications.length;
  const rejections = applications.filter(a => a.rounds.some(r => r.status === "rejected")).length;
  const offers = applications.filter(a => a.rounds.some(r => r.name === "Offer" && r.status === "cleared")).length;
  
  // Create a timeline of events from the applications
  const timelineEvents = [];
  applications.forEach(app => {
    timelineEvents.push({
      date: app.dateApplied,
      company: app.company,
      title: app.title,
      event: "Applied",
      status: "cleared"
    });
    app.rounds.forEach(r => {
      if (r.name !== "Applied" && (r.status === "cleared" || r.status === "rejected")) {
        timelineEvents.push({
          date: app.dateApplied, // In a real app we'd have timestamps for each round
          company: app.company,
          title: app.title,
          event: r.name,
          status: r.status
        });
      }
    });
  });

  return (
    <div className="flex flex-col gap-5 w-full mt-4">
      <div>
        <h2 className="text-lg font-bold text-neutral-900">Placement Journey</h2>
        <p className="text-base text-neutral-600 mt-1">A timeline of your progress across all applications.</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-5 mb-4">
        <div className="bg-white border border-neutral-200 p-5 rounded-lg shadow-sm">
          <div className="text-sm font-bold tracking-widest text-neutral-400 uppercase mb-1">Applications</div>
          <div className="text-4xl font-light text-neutral-900">{totalApps}</div>
        </div>
        <div className="bg-white border border-neutral-200 p-5 rounded-lg shadow-sm">
          <div className="text-sm font-bold tracking-widest text-neutral-400 uppercase mb-1">Rejections</div>
          <div className="text-4xl font-light text-rose-600">{rejections}</div>
        </div>
        <div className="bg-white border border-neutral-200 p-5 rounded-lg shadow-sm">
          <div className="text-sm font-bold tracking-widest text-neutral-400 uppercase mb-1">Offers</div>
          <div className="text-4xl font-light text-emerald-600">{offers}</div>
        </div>
      </div>

      <div className="bg-white border border-neutral-200 rounded-lg shadow-sm overflow-hidden">
        <table className="w-full text-left border-collapse">
          <thead>
            <tr className="bg-neutral-50 border-b border-neutral-200 text-[11px] font-bold tracking-widest text-neutral-500 uppercase">
              <th className="p-4 pl-6 w-32">Date</th>
              <th className="p-4">Company</th>
              <th className="p-4">Role</th>
              <th className="p-4">Stage Completed</th>
              <th className="p-4 pr-6 w-32">Result</th>
            </tr>
          </thead>
          <tbody className="text-sm text-neutral-700">
            {timelineEvents.map((evt, idx) => (
              <tr key={idx} className="border-b border-neutral-100 last:border-0 hover:bg-neutral-50/50 transition-colors">
                <td className="p-4 pl-6 font-medium text-neutral-500">{evt.date}</td>
                <td className="p-4 font-bold text-neutral-900">{evt.company}</td>
                <td className="p-4">{evt.title}</td>
                <td className="p-4">{evt.event}</td>
                <td className="p-4 pr-6">
                  <span className={`inline-flex items-center justify-center px-2.5 py-1 rounded text-xs font-bold ${
                    evt.status === "cleared" ? "bg-emerald-50 text-emerald-700 border border-emerald-200" :
                    evt.status === "rejected" ? "bg-rose-50 text-rose-700 border border-rose-200" :
                    "bg-neutral-100 text-neutral-600 border border-neutral-200"
                  }`}>
                    {evt.status.charAt(0).toUpperCase() + evt.status.slice(1)}
                  </span>
                </td>
              </tr>
            ))}
            {timelineEvents.length === 0 && (
              <tr>
                <td colSpan={5} className="p-6 text-center text-neutral-500">No progress history yet.</td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
