import re

with open('frontend/src/pages/Home.js', 'r') as f:
    content = f.read()

# Update TabOverview to use tighter grid instead of huge cards
old_tab_overview = """function TabOverview({ role, handleSeedMock, loadingSeed, profileData }) {
  // Calculate deterministic penalty for visual feedback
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
  const interviewReadiness = Math.max(0, baseInterview - penalty);

  return (
    <div style={{ display: "flex", gap: 32, padding: "24px 0", fontFamily: FONT }}>
      {/* Left Col */}
      <div style={{ flex: 1, ...card({ padding: "40px" }) }}>
        <div style={{ display: "flex", alignItems: "center", gap: 32, marginBottom: 48 }}>
          <div style={{ position: "relative", width: 100, height: 100, borderRadius: "50%", background: "#f8fafc", display: "flex", alignItems: "center", justifyContent: "center" }}>
            <svg style={{ position: "absolute", top: 0, left: 0, width: "100%", height: "100%", transform: "rotate(-90deg)" }}>
              <circle cx="50" cy="50" r="46" fill="none" stroke="#e2e8f0" strokeWidth="8" />
              <circle cx="50" cy="50" r="46" fill="none" stroke={C.cyan} strokeWidth="8" strokeDasharray="289" strokeDashoffset={289 - (289 * overallScore) / 100} strokeLinecap="round" style={{ transition: "stroke-dashoffset 1s ease" }} />
            </svg>
            <div style={{ textAlign: "center" }}>
              <div style={{ fontSize: 32, fontWeight: 800, color: C.black, lineHeight: 1 }}>{overallScore}</div>
              <div style={{ fontSize: 11, color: C.muted, fontWeight: 700, marginTop: 4 }}>/ 100</div>
            </div>
          </div>
          <div>
            <div style={{ fontSize: 11, fontWeight: 800, color: C.muted, textTransform: "uppercase", letterSpacing: "0.05em", marginBottom: 8 }}>Career Readiness</div>
            <div style={{ fontSize: 24, fontWeight: 700, color: C.black }}>{role}</div>
          </div>
        </div>

        <div style={{ display: "flex", flexDirection: "column", gap: 24 }}>
          {[
            { label: "Resume Match", val: ats },
            { label: "Technical Skills", val: techSkills },
            { label: "Interview Readiness", val: interviewReadiness },
            { label: "Portfolio", val: portfolio },
          ].map(m => (
            <div key={m.label}>
              <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 8 }}>
                <span style={{ fontSize: 13, fontWeight: 600, color: C.dark }}>{m.label}</span>
                <span style={{ fontSize: 13, fontWeight: 800, color: C.black }}>{m.val}%</span>
              </div>
              <div style={{ width: "100%", height: 6, background: "#f1f5f9", borderRadius: 3, overflow: "hidden" }}>
                <div style={{ width: `${m.val}%`, height: "100%", background: C.cyan, borderRadius: 3, transition: "width 1s ease" }} />
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Right Col */}
      <div style={{ flex: 1 }}>
        <h3 style={{ fontSize: 12, fontWeight: 800, color: C.muted, textTransform: "uppercase", letterSpacing: "0.05em", marginBottom: 16 }}>What should I do next?</h3>
        <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
          {[
            { title: "Improve System Design", desc: "High impact · ~3 days", icon: "1" },
            { title: "Add Docker project evidence", desc: "Medium impact · ~2 days", icon: "2" },
            { title: "Complete mock interview", desc: "High impact · ~30 min", icon: "3" },
          ].map((item, i) => (
            <div key={i} style={{ ...card({ padding: "20px 24px" }), display: "flex", alignItems: "center", gap: 16, cursor: "pointer", transition: "all 0.2s" }}
              onMouseEnter={e => { e.currentTarget.style.borderColor = C.cyan; e.currentTarget.style.transform = "translateX(4px)"; }}
              onMouseLeave={e => { e.currentTarget.style.borderColor = C.border; e.currentTarget.style.transform = "none"; }}
              onClick={handleSeedMock}
            >
              <div style={{ width: 32, height: 32, borderRadius: 8, background: "#f8fafc", border: `1px solid ${C.border}`, display: "flex", alignItems: "center", justifyContent: "center", fontSize: 12, fontWeight: 700, color: C.dark }}>{item.icon}</div>
              <div style={{ flex: 1 }}>
                <div style={{ fontSize: 14, fontWeight: 700, color: C.black, marginBottom: 4 }}>{item.title}</div>
                <div style={{ fontSize: 12, color: C.muted }}>{item.desc}</div>
              </div>
              <div style={{ color: C.muted }}>→</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}"""

new_tab_overview = """function TabOverview({ role, handleSeedMock, loadingSeed, profileData }) {
  // Calculate deterministic penalty for visual feedback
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
  const interviewReadiness = Math.max(0, baseInterview - penalty);

  return (
    <div style={{ display: "flex", gap: 32, padding: "16px 0", fontFamily: FONT }}>
      {/* Left Col */}
      <div style={{ flex: 1 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 24, marginBottom: 32 }}>
          <div style={{ position: "relative", width: 80, height: 80, borderRadius: "50%", background: "#f8fafc", display: "flex", alignItems: "center", justifyContent: "center" }}>
            <svg style={{ position: "absolute", top: 0, left: 0, width: "100%", height: "100%", transform: "rotate(-90deg)" }}>
              <circle cx="40" cy="40" r="36" fill="none" stroke="#e2e8f0" strokeWidth="6" />
              <circle cx="40" cy="40" r="36" fill="none" stroke={C.cyan} strokeWidth="6" strokeDasharray="226" strokeDashoffset={226 - (226 * overallScore) / 100} strokeLinecap="round" style={{ transition: "stroke-dashoffset 1s ease" }} />
            </svg>
            <div style={{ textAlign: "center" }}>
              <div style={{ fontSize: 24, fontWeight: 800, color: C.black, lineHeight: 1 }}>{overallScore}</div>
            </div>
          </div>
          <div>
            <div style={{ fontSize: 11, fontWeight: 800, color: C.muted, textTransform: "uppercase", letterSpacing: "0.05em", marginBottom: 4 }}>Career Readiness</div>
            <div style={{ fontSize: 20, fontWeight: 700, color: C.black }}>{role}</div>
          </div>
        </div>

        <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
          {[
            { label: "Resume Match", val: ats },
            { label: "Technical Skills", val: techSkills },
            { label: "Interview Readiness", val: interviewReadiness },
            { label: "Portfolio", val: portfolio },
          ].map(m => (
            <div key={m.label}>
              <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 6 }}>
                <span style={{ fontSize: 13, fontWeight: 600, color: C.dark }}>{m.label}</span>
                <span style={{ fontSize: 13, fontWeight: 800, color: C.black }}>{m.val}%</span>
              </div>
              <div style={{ width: "100%", height: 6, background: "#f1f5f9", borderRadius: 3, overflow: "hidden" }}>
                <div style={{ width: `${m.val}%`, height: "100%", background: C.cyan, borderRadius: 3, transition: "width 1s ease" }} />
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Right Col */}
      <div style={{ flex: 1, paddingLeft: 32, borderLeft: `1px solid ${C.border}` }}>
        <h3 style={{ fontSize: 12, fontWeight: 800, color: C.muted, textTransform: "uppercase", letterSpacing: "0.05em", marginBottom: 16 }}>What should I do next?</h3>
        <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
          {[
            { title: "Improve System Design", desc: "High impact · ~3 days", icon: "1" },
            { title: "Add Docker project evidence", desc: "Medium impact · ~2 days", icon: "2" },
            { title: "Complete mock interview", desc: "High impact · ~30 min", icon: "3" },
          ].map((item, i) => (
            <div key={i} style={{ padding: "16px", borderRadius: 8, border: `1px solid ${C.border}`, display: "flex", alignItems: "center", gap: 12, cursor: "pointer", transition: "all 0.2s" }}
              onMouseEnter={e => { e.currentTarget.style.borderColor = C.cyan; e.currentTarget.style.transform = "translateX(2px)"; e.currentTarget.style.boxShadow = "0 2px 8px rgba(0,0,0,0.02)"; }}
              onMouseLeave={e => { e.currentTarget.style.borderColor = C.border; e.currentTarget.style.transform = "none"; e.currentTarget.style.boxShadow = "none"; }}
              onClick={handleSeedMock}
            >
              <div style={{ width: 28, height: 28, borderRadius: 6, background: "#f8fafc", border: `1px solid ${C.border}`, display: "flex", alignItems: "center", justifyContent: "center", fontSize: 11, fontWeight: 700, color: C.dark }}>{item.icon}</div>
              <div style={{ flex: 1 }}>
                <div style={{ fontSize: 13, fontWeight: 700, color: C.black, marginBottom: 2 }}>{item.title}</div>
                <div style={{ fontSize: 11, color: C.muted }}>{item.desc}</div>
              </div>
              <div style={{ color: C.muted, fontSize: 14 }}>→</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}"""

content = content.replace(old_tab_overview, new_tab_overview)

with open('frontend/src/pages/Home.js', 'w') as f:
    f.write(content)
