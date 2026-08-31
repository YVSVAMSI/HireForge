import re

with open('frontend/src/pages/Home.js', 'r') as f:
    content = f.read()

# Make sure we pass role, level, profileData to all tabs in the switch block
old_switch = """            {activeTab === "overview"  && <TabOverview role={targetRole} handleSeedMock={handleSeedMock} loadingSeed={loadingSeed} profileData={profileData} />}
            {activeTab === "resume"    && <TabResume />}
            {activeTab === "evidence"  && <TabSkillEvidence />}
            {activeTab === "practice"  && <TabPractice handleSeedMock={handleSeedMock} loadingSeed={loadingSeed} />}
            {activeTab === "plan"      && <TabPlan />}
            {activeTab === "apply"     && <TabApply profileData={profileData} />}
            {activeTab === "recruiter" && <TabRecruiter />}"""

new_switch = """            {activeTab === "overview"  && <TabOverview role={targetRole} handleSeedMock={handleSeedMock} loadingSeed={loadingSeed} profileData={profileData} />}
            {activeTab === "resume"    && <TabResume role={targetRole} level={targetLevel} profileData={profileData} />}
            {activeTab === "evidence"  && <TabSkillEvidence role={targetRole} level={targetLevel} />}
            {activeTab === "practice"  && <TabPractice role={targetRole} level={targetLevel} handleSeedMock={handleSeedMock} loadingSeed={loadingSeed} />}
            {activeTab === "plan"      && <TabPlan role={targetRole} level={targetLevel} />}
            {activeTab === "apply"     && <TabApply profileData={profileData} />}
            {activeTab === "recruiter" && <TabRecruiter />}"""

content = content.replace(old_switch, new_switch)


# --- TabResume ---
old_tab_resume = """function TabResume() {
  const checks = [
    { label: "ATS Compatibility",   pct: 92 },
    { label: "Keyword Coverage",    pct: 87 },
    { label: "Impact Statements",   pct: 79 },
  ];"""

new_tab_resume = """function TabResume({ role, level, profileData }) {
  const getRolePenalty = (r) => {
    if (r === "Backend Engineer") return 0;
    if (r === "Software Engineer") return 4;
    if (r === "Full Stack Developer") return 12;
    if (r === "Frontend Developer") return 22;
    if (r === "Data Engineer") return 31;
    if (r === "ML Engineer") return 38;
    return 15;
  };
  const rolePenalty = getRolePenalty(role);
  const levelPenalty = level === "Student" ? 5 : level === "Fresher" ? 0 : -8;
  const totalPenalty = Math.max(-10, rolePenalty + levelPenalty);
  
  const baseAts = profileData?.ats?.score || 92;

  const checks = [
    { label: "ATS Compatibility",   pct: Math.max(0, Math.min(100, baseAts - Math.floor(totalPenalty * 0.3))) },
    { label: "Keyword Coverage",    pct: Math.max(0, Math.min(100, 87 - totalPenalty)) },
    { label: "Impact Statements",   pct: Math.max(0, Math.min(100, 79 - Math.floor(totalPenalty * 0.6))) },
  ];"""
content = content.replace(old_tab_resume, new_tab_resume)


# --- TabPractice ---
old_tab_practice = """function TabPractice({ handleSeedMock, loadingSeed }) {
  const scores = [
    { label: "Technical Depth",  score: 7 },
    { label: "Communication",    score: 8 },
    { label: "System Design",    score: 5 },
    { label: "Trade-offs",       score: 4 },
  ];"""

new_tab_practice = """function TabPractice({ role, level, handleSeedMock, loadingSeed }) {
  const getRolePenalty = (r) => {
    if (r === "Backend Engineer") return 0;
    if (r === "Software Engineer") return 1;
    if (r === "Full Stack Developer") return 2;
    if (r === "Frontend Developer") return 3;
    if (r === "Data Engineer") return 4;
    if (r === "ML Engineer") return 5;
    return 2;
  };
  const p = getRolePenalty(role) + (level === "Experienced" ? -1 : 0);

  const scores = [
    { label: "Technical Depth",  score: Math.max(1, 7 - Math.floor(p/2)) },
    { label: "Communication",    score: 8 },
    { label: "System Design",    score: Math.max(1, 5 - Math.floor(p/1.5)) },
    { label: "Trade-offs",       score: Math.max(1, 4 - Math.floor(p/2)) },
  ];"""
content = content.replace(old_tab_practice, new_tab_practice)


# --- TabPlan ---
old_tab_plan = """function TabPlan() {
  const [done, setDone] = useState({});
  const days = [
    { day: 1, task: "Docker fundamentals",              time: "45 min" },
    { day: 2, task: "Containerize existing project",    time: "60 min" },
    { day: 3, task: "Docker networking",                time: "45 min" },
    { day: 4, task: "Deploy backend project",           time: "90 min" },
    { day: 5, task: "System design fundamentals",       time: "60 min" },
    { day: 6, task: "Mock interview — backend",         time: "30 min" },
    { day: 7, task: "Re-evaluate profile",              time: "15 min" },
  ];"""

new_tab_plan = """function TabPlan({ role, level }) {
  const [done, setDone] = useState({});
  const targetName = role.split(" ")[0].toLowerCase();
  
  const days = [
    { day: 1, task: `${role} fundamentals`,              time: level === "Experienced" ? "30 min" : "60 min" },
    { day: 2, task: `Build ${targetName} project`,       time: level === "Experienced" ? "60 min" : "120 min" },
    { day: 3, task: `Advanced ${targetName} patterns`,   time: "45 min" },
    { day: 4, task: `Deploy ${targetName} project`,      time: "90 min" },
    { day: 5, task: "System design fundamentals",        time: level === "Experienced" ? "90 min" : "45 min" },
    { day: 6, task: `Mock interview — ${targetName}`,    time: "45 min" },
    { day: 7, task: "Re-evaluate profile",               time: "15 min" },
  ];"""
content = content.replace(old_tab_plan, new_tab_plan)
content = content.replace("7-Day Backend Improvement Plan", "7-Day {role} Improvement Plan")


# --- TabSkillEvidence ---
old_tab_skill_evidence = """function TabSkillEvidence() {
  const skills = [
    {
      name: "Java", confidence: "HIGH CONFIDENCE", tagBg: C.greenL, tagC: C.green,"""

new_tab_skill_evidence = """function TabSkillEvidence({ role, level }) {
  const isData = role.includes("Data") || role.includes("ML");
  const isFront = role.includes("Frontend");
  
  const s1 = isData ? "Python" : isFront ? "JavaScript" : "Java";
  const s2 = isData ? "Pandas" : isFront ? "React" : "Docker";
  const s3 = isData ? "SQL" : isFront ? "CSS" : "System Design";
  
  const p = role === "Backend Engineer" ? 0 : 1; // Simplify

  const skills = [
    {
      name: s1, confidence: "HIGH CONFIDENCE", tagBg: C.greenL, tagC: C.green,"""
content = content.replace(old_tab_skill_evidence, new_tab_skill_evidence)
content = content.replace('name: "Docker"', 'name: s2')
content = content.replace('name: "System Design"', 'name: s3')


with open('frontend/src/pages/Home.js', 'w') as f:
    f.write(content)
