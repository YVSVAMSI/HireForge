import re

with open('frontend/src/pages/Home.js', 'r') as f:
    content = f.read()

old_logic = """  // Calculate penalty if target role changes
  const isTargetMatched = !profileData || (profileData.career_goal && role.toLowerCase().includes(profileData.career_goal.toLowerCase())) || role === "Backend Engineer";
  const penalty = isTargetMatched ? 0 : 18;

  const baseScore = profileData?.career_readiness?.score || profileData?.ats?.score || 85;
  const overallScore = Math.max(0, baseScore - penalty);
  
  const ats = profileData?.ats?.score || 88;
  const techSkills = profileData?.canonical?.length ? Math.min(100, profileData.canonical.length * 5) : 74;
  const portfolio = profileData?.structured_profile?.projects?.length ? Math.min(100, profileData.structured_profile.projects.length * 20) : 79;
  
  const baseInterview = profileData ? Math.min(100, Math.floor((ats + techSkills) / 2)) : 81;
  const interviewReadiness = Math.max(0, baseInterview - penalty);"""

new_logic = """  // Calculate deterministic penalty for visual feedback
  const getRolePenalty = (r) => {
    if (r === "Backend Engineer") return 0;
    if (r === "Software Engineer") return 4;
    if (r === "Full Stack Developer") return 12;
    if (r === "Frontend Developer") return 22;
    if (r === "Data Engineer") return 31;
    if (r === "ML Engineer") return 38;
    return 15;
  };
  const penalty = getRolePenalty(role);

  const baseScore = profileData?.career_readiness?.score || profileData?.ats?.score || 85;
  const overallScore = Math.max(0, baseScore - penalty);
  
  const baseAts = profileData?.ats?.score || 88;
  const ats = Math.max(0, baseAts - Math.floor(penalty * 0.5));
  
  const baseTech = profileData?.canonical?.length ? Math.min(100, profileData.canonical.length * 5) : 74;
  const techSkills = Math.max(0, baseTech - penalty);
  
  const basePortfolio = profileData?.structured_profile?.projects?.length ? Math.min(100, profileData.structured_profile.projects.length * 20) : 79;
  const portfolio = Math.max(0, basePortfolio - Math.floor(penalty * 0.3));
  
  const baseInterview = profileData ? Math.min(100, Math.floor((baseAts + baseTech) / 2)) : 81;
  const interviewReadiness = Math.max(0, baseInterview - penalty);"""

content = content.replace(old_logic, new_logic)

with open('frontend/src/pages/Home.js', 'w') as f:
    f.write(content)

print("Updated TabOverview penalty logic")
