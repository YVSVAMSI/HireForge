import re

# --- Fix OpportunitiesView.js grid ---
with open('frontend/src/components/student/workspace/OpportunitiesView.js', 'r') as f:
    content = f.read()

match = re.search(r'<div className="flex flex-col gap-4">\s*\{jobs\.map', content)
if match:
    start_idx = match.start()
    end_idx = content.find('{jobs.length === 0', start_idx)
    
    new_grid = """<div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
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
            
            <div className="flex-1 text-left">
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
        ))}
        """
    content = content[:start_idx] + new_grid + content[end_idx:]
    with open('frontend/src/components/student/workspace/OpportunitiesView.js', 'w') as f:
        f.write(content)
    print("Fixed OpportunitiesView grid")


# --- Fix Home.js ---
with open('frontend/src/pages/Home.js', 'r') as f:
    home_content = f.read()

# 1. Pass role/level to TabRecruiter
home_content = home_content.replace('<TabRecruiter />', '<TabRecruiter role={targetRole} level={targetLevel} />')

# 2. Update TabRecruiter definition
old_tab_recruiter = """function TabRecruiter() {
  const profile = {
    name: "Alex Developer",
    title: "Backend Engineer",
    summary: "Software engineer with 2 years of experience building scalable backend services in Java and Python. Strong focus on database optimization and API design.",
"""
new_tab_recruiter = """function TabRecruiter({ role, level }) {
  const profile = {
    name: "Alex Developer",
    title: role,
    summary: `${level} ${role} with experience building scalable services. Strong focus on optimization and design.`,
"""
home_content = home_content.replace(old_tab_recruiter, new_tab_recruiter)

# 3. Update TabOverview "What should I do next"
old_next_steps = """{[
            { title: "Improve System Design", desc: "High impact · ~3 days", icon: "1" },
            { title: "Add Docker project evidence", desc: "Medium impact · ~2 days", icon: "2" },
            { title: "Complete mock interview", desc: "High impact · ~30 min", icon: "3" },
          ].map((item, i) => ("""
new_next_steps = """{[
            { title: `Improve ${role.includes('Data') ? 'Data Modeling' : role.includes('Frontend') ? 'React Patterns' : 'System Design'}`, desc: "High impact · ~3 days", icon: "1" },
            { title: `Add ${role.includes('Data') ? 'Pipeline' : role.includes('Frontend') ? 'Component' : 'Docker'} project evidence`, desc: "Medium impact · ~2 days", icon: "2" },
            { title: `Complete mock interview (${level})`, desc: "High impact · ~30 min", icon: "3" },
          ].map((item, i) => ("""
home_content = home_content.replace(old_next_steps, new_next_steps)

with open('frontend/src/pages/Home.js', 'w') as f:
    f.write(home_content)
print("Fixed Home.js")

