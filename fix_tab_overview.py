import re

with open('frontend/src/pages/Home.js', 'r') as f:
    content = f.read()

# Replace TabOverview metrics and gauge
old_overview = """function TabOverview({ role, handleSeedMock, loadingSeed, profileData }) {
  const [hovAction, setHovAction] = useState(null);
  
  const actions = [
    { n: 1, title: "Improve System Design", impact: "High impact", time: "~3 days" },
    { n: 2, title: "Add Docker project evidence", impact: "Medium impact", time: "~2 days" },
    { n: 3, title: "Complete mock interview", impact: "High impact", time: "~30 min" },
  ];
  
  const metrics = [
    { label: "Resume Match",    pct: 88, color: C.cyan },
    { label: "Technical Skills", pct: 74, color: C.cyan },
    { label: "Interview Readiness", pct: 81, color: C.cyan },
    { label: "Portfolio",     pct: 79, color: C.cyan },
  ];"""

new_overview = """function TabOverview({ role, handleSeedMock, loadingSeed, profileData }) {
  const [hovAction, setHovAction] = useState(null);
  
  const actions = [
    { n: 1, title: profileData ? "Address keyword gaps" : "Improve System Design", impact: "High impact", time: "~3 days" },
    { n: 2, title: profileData ? "Update project impact" : "Add Docker project evidence", impact: "Medium impact", time: "~2 days" },
    { n: 3, title: "Complete mock interview", impact: "High impact", time: "~30 min" },
  ];
  
  const overallScore = profileData?.career_readiness?.score || profileData?.ats?.score || 85;
  const ats = profileData?.ats?.score || 88;
  const techSkills = profileData?.canonical?.length ? Math.min(100, profileData.canonical.length * 5) : 74;
  const portfolio = profileData?.structured_profile?.projects?.length ? Math.min(100, profileData.structured_profile.projects.length * 20) : 79;
  const interviewReadiness = profileData ? Math.min(100, Math.floor((ats + techSkills) / 2)) : 81;

  const metrics = [
    { label: "Resume Match",    pct: ats, color: C.cyan },
    { label: "Technical Skills", pct: techSkills, color: C.cyan },
    { label: "Interview Readiness", pct: interviewReadiness, color: C.cyan },
    { label: "Portfolio",     pct: portfolio, color: C.cyan },
  ];"""

content = content.replace(old_overview, new_overview)

# Also fix the gauge values inside TabOverview
content = content.replace("<CircleGauge value={85}", "<CircleGauge value={overallScore}")
content = content.replace("<AnimNum target={85} />", "<AnimNum target={overallScore} />")

with open('frontend/src/pages/Home.js', 'w') as f:
    f.write(content)

print("Updated TabOverview to use profileData")
