import re

with open("src/pages/Home.js", "r") as f:
    content = f.read()

# 1. We need client to fetch profile in Home.js
if "import client from" not in content:
    content = content.replace('import { useNavigate } from "react-router-dom";', 'import { useNavigate } from "react-router-dom";\nimport client from "../api/client";\nimport { useEffect } from "react";')

# 2. Add profile state to Home component
home_comp_search = r'export default function Home\([^)]*\)\s*\{([\s\S]*?)const navigate = useNavigate\(\);'
home_comp_replace = r'''export default function Home({ onUploaded, handleSeedMock, loadingSeed }) {
  const { user } = require("../context/AuthContext").useAuth();
  const navigate = useNavigate();
  const [profileData, setProfileData] = useState(null);

  useEffect(() => {
    if (user && user.profile_setup_completed) {
      client.get("/student/me").then(res => setProfileData(res.data)).catch(err => console.error(err));
    }
  }, [user]);
'''
content = re.sub(r'export default function Home\([^)]*\)\s*\{[\s\S]*?const navigate = useNavigate\(\);', home_comp_replace, content)

# 3. Add useState to import if missing
if "useState" not in content[:200]:
    content = content.replace("import React from", "import React, { useState } from")

# 4. Modify FEATURES to be a function or component that takes profileData
# Wait, replacing FEATURES globally is hard. Let's just pass profileData down to where it's needed.
# But FEATURES is declared outside! Let's move it inside Home or make it a function getFeatures(profileData)
features_code = r'''const getFeatures = (p) => {
  const ats = p?.ats?.score || 92;
  const match = p?.career_readiness?.score || 88;
  const skills = p?.canonical?.length || 24;
  const proj = p?.structured_profile?.projects?.length || 4;
  
  return [
  {
    id: "resume", title: "Resume Fit",
    desc: "See exactly how your resume scores against any role — ATS compatibility, keyword gaps, and impact quality.",
    stats: [{ l: "Resume Match", v: ats }],
    strengths: ["Strong technical vocabulary", "Clear experience structure"],
    gaps: ["Impact metrics", "Cloud keywords"],
  },
  {
    id: "roles", title: "Role Match",
    desc: "Compare your full profile against specific roles and see where you stand today.",
    stats: [{ l: "Backend Engineer", v: match }, { l: "Full Stack Dev", v: Math.max(match-5, 0) }],
    strengths: ["High technical alignment", "Relevant project experience"],
    gaps: ["System design exposure", "Cloud deployment"],
  },
  {
    id: "evidence", title: "Skill Evidence",
    desc: "Move beyond percentages. Know which skills are proven and which ones still need evidence.",
    stats: [{ l: "Skills identified", v: skills }, { l: "Projects", raw: proj }],
    strengths: ["Java: 4/4 evidence signals", "React: 3/4 signals"],
    gaps: ["Docker: 0/4 signals", "System Design: 1/4 signals"],
  },
  {
    id: "practice", title: "Interview Practice",
    desc: "Role-specific technical and behavioral sessions with adaptive follow-up based on your weak points.",
    stats: [{ l: "Technical", v: 81 }, { l: "Behavioral", v: 76 }],
    strengths: ["Strong technical answers", "Good STAR structure"],
    gaps: ["System design depth", "Trade-off reasoning"],
  },
  {
    id: "portfolio", title: "Portfolio Review",
    desc: "Understand how a recruiter sees your GitHub and projects — commit quality, README depth, and live demos.",
    stats: [{ l: "Commit consistency", v: 88 }, { l: "Project quality", v: 80 }],
    strengths: ["Regular commit history", "Diverse project types"],
    gaps: ["Add live demos", "Improve README quality"],
  },
  {
    id: "readiness", title: "Career Progress",
    desc: "Track your week-over-week progress. See how close you are getting to your target role.",
    stats: [{ l: "This week", v: 81 }, { l: "Last week", v: 68 }],
    strengths: ["+13% improvement this week", "Consistent practice sessions"],
    gaps: ["Complete remaining gap skills", "Add project evidence"],
  },
]};
'''
content = re.sub(r'const FEATURES = \[.*?\];', features_code, content, flags=re.DOTALL)

# Update FEATURES map usage
content = content.replace("FEATURES.map", "getFeatures(profileData).map")

# Pass profileData to TabOverview
content = content.replace('<TabOverview role={targetRole} handleSeedMock={handleSeedMock} loadingSeed={loadingSeed} />', '<TabOverview role={targetRole} handleSeedMock={handleSeedMock} loadingSeed={loadingSeed} profileData={profileData} />')
content = content.replace('function TabOverview({ role, handleSeedMock, loadingSeed }) {', 'function TabOverview({ role, handleSeedMock, loadingSeed, profileData }) {')

# Modify TabOverview logic
taboverview_replace = r'''  const overallScore = profileData?.career_readiness?.score || 85;
  const metrics = [
    { label: "Resume Match",      pct: profileData?.ats?.score || 88 },
    { label: "Technical Skills",  pct: profileData?.career_readiness?.details?.skills_score || 74 },
    { label: "Interview Readiness", pct: profileData?.career_readiness?.details?.interview_score || 81 },
    { label: "Portfolio",         pct: profileData?.career_readiness?.details?.github_score || 79 }
  ];'''
content = re.sub(r'const overallScore = 85;[\s\S]*?pct: 79 \}\s*\];', taboverview_replace, content)

with open("src/pages/Home.js", "w") as f:
    f.write(content)
