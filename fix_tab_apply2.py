import re

with open('frontend/src/pages/Home.js', 'r') as f:
    content = f.read()

# Replace TabApply
match = re.search(r'function TabApply\([^)]*\)\s*\{', content)
start_idx = match.start()
end_idx = content.find('function TabRecruiter', start_idx)

new_tab_apply = """function TabApply({ profileData }) {
  const getMatchScore = (jobTitle) => {
    if (!profileData) return "--";
    const baseAts = profileData?.ats?.score || 85;
    const target = jobTitle.toLowerCase();
    
    let penalty = 15;
    if (target.includes("backend")) penalty = 0;
    else if (target.includes("software engineer")) penalty = 5;
    else if (target.includes("frontend")) penalty = 18;
    else if (target.includes("data") || target.includes("machine") || target.includes("ml")) penalty = 30;
    else if (target.includes("devops") || target.includes("cloud")) penalty = 20;

    if (profileData.career_goal && target.includes(profileData.career_goal.toLowerCase())) {
       penalty = 0;
    }
    
    return Math.max(0, baseAts - penalty);
  };

  const jobs = [
    { title: "Software Engineer", company: "TechCorp Solutions", location: "San Francisco, CA" },
    { title: "Data Scientist", company: "DataFlow Inc", location: "Austin, TX" },
    { title: "DevOps Engineer", company: "CloudScale Systems", location: "Seattle, WA" },
    { title: "Frontend Developer", company: "StartupXYZ", location: "Austin, TX" },
    { title: "Backend Developer", company: "TechCorp Solutions", location: "San Francisco, CA" },
    { title: "Data Scientist", company: "DataFlow Analytics", location: "New York, NY" },
    { title: "DevOps Engineer", company: "CloudScale Technologies", location: "Seattle, WA" },
    { title: "Backend Developer", company: "AI Innovations Inc", location: "Boston, MA" },
  ];

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16, padding: "12px 0", maxHeight: "600px", overflowY: "auto" }}>
      {jobs.map((job, idx) => {
        const matchScore = getMatchScore(job.title);
        const color = matchScore === "--" ? C.muted : (matchScore >= 80 ? C.emerald : matchScore >= 50 ? "#d97706" : "#e11d48");
        
        return (
          <div key={idx} style={{ ...card({ padding: "20px 24px", transition: "all 0.2s", cursor: "pointer" }), display: "flex", justifyContent: "space-between", alignItems: "center" }}
            onMouseEnter={e => { e.currentTarget.style.borderColor = C.cyan; e.currentTarget.style.transform = "translateY(-2px)"; }}
            onMouseLeave={e => { e.currentTarget.style.borderColor = C.border; e.currentTarget.style.transform = "none"; }}
          >
            <div>
              <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 8 }}>
                <span style={{ fontSize: 18, fontWeight: 700, color: C.black, fontFamily: FONT }}>{job.title}</span>
                <span style={{ fontSize: 11, fontWeight: 800, color: C.emerald, background: "#ecfdf5", padding: "4px 8px", borderRadius: 4, letterSpacing: "0.05em", fontFamily: FONT }}>ELIGIBLE</span>
              </div>
              <div style={{ fontSize: 14, color: C.dark, marginBottom: 12, fontFamily: FONT }}>{job.company} • {job.location}</div>
              <div style={{ fontSize: 13, color: C.muted, fontFamily: FONT }}>Deadline: Sep 5, 2026</div>
              <div style={{ fontSize: 13, fontWeight: 600, color: C.black, marginTop: 8, fontFamily: FONT }}>View Job →</div>
            </div>
            <div style={{ textAlign: "right", flexShrink: 0, paddingLeft: 16, borderLeft: `1px solid ${C.border}` }}>
              <div style={{ fontSize: 11, fontWeight: 700, color: C.muted, textTransform: "uppercase", letterSpacing: "0.05em", marginBottom: 6, fontFamily: FONT }}>Resume Match</div>
              <div style={{ fontSize: 32, fontWeight: 800, color: color, fontFamily: FONT }}>{matchScore}{matchScore !== "--" ? "%" : ""}</div>
            </div>
          </div>
        );
      })}
    </div>
  );
}

"""

content = content[:start_idx] + new_tab_apply + content[end_idx:]

with open('frontend/src/pages/Home.js', 'w') as f:
    f.write(content)

print("Updated TabApply to show Job Opportunities and dynamic matches")
