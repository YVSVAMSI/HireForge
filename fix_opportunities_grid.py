import re

with open('frontend/src/components/student/workspace/OpportunitiesView.js', 'r') as f:
    content = f.read()

old_list = """      <div className="flex flex-col gap-4">
        {jobs.map(job => (
          <div 
            key={job.id} 
            onClick={() => setSelectedJob(job)}
            className="bg-white border border-neutral-200 rounded-lg p-5 hover:-translate-y-0.5 hover:shadow-md hover:border-blue-200 transition-all cursor-pointer group flex flex-col md:flex-row justify-between md:items-center gap-4"
          >
            <div className="flex-1">
              <div className="flex items-center gap-3 mb-2">
                <h3 className="text-xl font-bold text-neutral-900">{job.title}</h3>
                <span className="text-[10px] font-bold text-emerald-700 bg-emerald-50 px-2.5 py-1 rounded border border-emerald-200 uppercase">Eligible</span>
              </div>
              <p className="text-base text-neutral-600">{job.company} • {job.location}</p>
            </div>
            <div className="flex flex-col md:items-end gap-3">
              <span className="text-sm text-neutral-500">Deadline: Sep 5, 2026</span>
              <span className="text-sm font-medium text-blue-600 group-hover:text-blue-700">View Job →</span>
            </div>
          </div>
        ))}"""

new_grid = """      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {jobs.map(job => (
          <div 
            key={job.id} 
            onClick={() => setSelectedJob(job)}
            className="bg-white border border-neutral-200 rounded-xl p-6 hover:-translate-y-1 hover:shadow-lg hover:border-blue-300 transition-all cursor-pointer group flex flex-col h-full min-h-[220px]"
          >
            <div className="flex justify-between items-start mb-4">
              <span className="text-[10px] font-bold text-emerald-700 bg-emerald-50 px-2.5 py-1 rounded border border-emerald-200 uppercase tracking-wide">Eligible</span>
              <span className="text-xs font-semibold text-neutral-400">Sep 5, 2026</span>
            </div>
            
            <div className="flex-1">
              <h3 className="text-lg font-bold text-neutral-900 leading-tight mb-2 group-hover:text-blue-700 transition-colors">{job.title}</h3>
              <p className="text-sm font-medium text-neutral-600 mb-1">{job.company}</p>
              <p className="text-xs text-neutral-500">{job.location}</p>
            </div>
            
            <div className="mt-6 pt-4 border-t border-neutral-100 flex items-center justify-between">
              <span className="text-xs font-bold text-neutral-400 uppercase tracking-wider">View Details</span>
              <span className="w-8 h-8 rounded-full bg-blue-50 text-blue-600 flex items-center justify-center group-hover:bg-blue-600 group-hover:text-white transition-colors">
                →
              </span>
            </div>
          </div>
        ))}"""

content = content.replace(old_list, new_grid)

with open('frontend/src/components/student/workspace/OpportunitiesView.js', 'w') as f:
    f.write(content)
