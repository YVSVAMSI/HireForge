import re

with open('frontend/src/pages/Home.js', 'r') as f:
    content = f.read()

old_logic = """  const overallScore = profileData?.career_readiness?.score || profileData?.ats?.score || 85;
  const ats = profileData?.ats?.score || 88;
  const techSkills = profileData?.canonical?.length ? Math.min(100, profileData.canonical.length * 5) : 74;
  const portfolio = profileData?.structured_profile?.projects?.length ? Math.min(100, profileData.structured_profile.projects.length * 20) : 79;
  const interviewReadiness = profileData ? Math.min(100, Math.floor((ats + techSkills) / 2)) : 81;"""

new_logic = """  // Calculate penalty if target role changes
  const isTargetMatched = !profileData || (profileData.career_goal && role.toLowerCase().includes(profileData.career_goal.toLowerCase())) || role === "Backend Engineer";
  const penalty = isTargetMatched ? 0 : 18;

  const baseScore = profileData?.career_readiness?.score || profileData?.ats?.score || 85;
  const overallScore = Math.max(0, baseScore - penalty);
  
  const ats = profileData?.ats?.score || 88;
  const techSkills = profileData?.canonical?.length ? Math.min(100, profileData.canonical.length * 5) : 74;
  const portfolio = profileData?.structured_profile?.projects?.length ? Math.min(100, profileData.structured_profile.projects.length * 20) : 79;
  
  const baseInterview = profileData ? Math.min(100, Math.floor((ats + techSkills) / 2)) : 81;
  const interviewReadiness = Math.max(0, baseInterview - penalty);"""

content = content.replace(old_logic, new_logic)

with open('frontend/src/pages/Home.js', 'w') as f:
    f.write(content)
