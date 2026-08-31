import re

with open('frontend/src/pages/Home.js', 'r') as f:
    content = f.read()

# Replace TABS
old_tabs = """const TABS = [
  { id: "overview",  label: "Overview" },
  { id: "resume",    label: "Resume Fit" },
  { id: "evidence",  label: "Skill Evidence" },
  { id: "practice",  label: "Practice" },
  { id: "plan",      label: "7-Day Plan" },
  { id: "apply",     label: "Applications" },
  { id: "recruiter", label: "Recruiter View" },
];"""

new_tabs = """const TABS = [
  { id: "overview",  label: "Overview" },
  { id: "opportunities", label: "Opportunities" },
  { id: "applications",  label: "Applications" },
  { id: "preparation",  label: "Preparation" },
  { id: "progress",      label: "Progress" }
];"""

content = content.replace(old_tabs, new_tabs)

# Replace the activeTab switch block
old_switch = """            {activeTab === "overview"  && <TabOverview role={targetRole} handleSeedMock={handleSeedMock} loadingSeed={loadingSeed} profileData={profileData} />}
            {activeTab === "resume"    && <TabResume />}
            {activeTab === "evidence"  && <TabSkillEvidence />}
            {activeTab === "practice"  && <TabPractice handleSeedMock={handleSeedMock} loadingSeed={loadingSeed} />}
            {activeTab === "plan"      && <TabPlan />}
            {activeTab === "apply"     && <TabApply handleSeedMock={handleSeedMock} loadingSeed={loadingSeed} />}
            {activeTab === "recruiter" && <TabRecruiter />}"""

new_switch = """            {activeTab === "overview"  && <TabOverview role={targetRole} handleSeedMock={handleSeedMock} loadingSeed={loadingSeed} profileData={profileData} />}
            {activeTab === "opportunities" && (
                <div style={{ textAlign: "center", padding: "60px 0" }}>
                  <h3 style={{ fontSize: 24, fontWeight: 700, color: C.black, marginBottom: 12 }}>College Opportunities</h3>
                  <p style={{ fontSize: 16, color: C.dark }}>View jobs posted by your college and check your resume fit instantly.</p>
                  <button onClick={() => window.location.href='/workspace'} style={{ marginTop: 24, padding: "12px 24px", background: C.black, color: "white", borderRadius: 8, fontWeight: 700, cursor: "pointer" }}>Go to Workspace →</button>
                </div>
            )}
            {activeTab === "applications"     && <TabApply handleSeedMock={handleSeedMock} loadingSeed={loadingSeed} />}
            {activeTab === "preparation"  && <TabPractice handleSeedMock={handleSeedMock} loadingSeed={loadingSeed} />}
            {activeTab === "progress" && (
                <div style={{ textAlign: "center", padding: "60px 0" }}>
                  <h3 style={{ fontSize: 24, fontWeight: 700, color: C.black, marginBottom: 12 }}>Placement Progress</h3>
                  <p style={{ fontSize: 16, color: C.dark }}>Track your timeline of applied rounds, clearances, and offers.</p>
                  <button onClick={() => window.location.href='/workspace'} style={{ marginTop: 24, padding: "12px 24px", background: C.black, color: "white", borderRadius: 8, fontWeight: 700, cursor: "pointer" }}>Go to Workspace →</button>
                </div>
            )}"""

content = content.replace(old_switch, new_switch)

with open('frontend/src/pages/Home.js', 'w') as f:
    f.write(content)
