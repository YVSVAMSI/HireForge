import React, { useState, useEffect } from "react";
import client from "../api/client";
import { useNavigate } from "react-router-dom";
import UploadResume from "../components/student/UploadResume";
import { C, FONT, card, btn, tag, ProgressBar, AnimNum, CircleGauge, CyanAccentBar, useTilt, useScrollReveal } from "../components/ui/DS";

/* ─── Target Role Widget ─────────────────────────────── */
const ROLES = ["Backend Engineer", "Frontend Developer", "Full Stack Developer", "Data Engineer", "ML Engineer", "Software Engineer"];
const LEVELS = ["Student", "Intern", "Fresher / Graduate", "1–2 years exp"];

function TargetRoleWidget({ selected, setSelected, level, setLevel }) {
  return (
    <div style={{
      display: "inline-flex", alignItems: "center", flexWrap: "wrap", gap: 10,
      background: C.bgAlt, border: `1px solid ${C.border}`, borderRadius: 14,
      padding: "12px 18px", fontFamily: FONT,
    }}>
      <span style={{ fontSize: 13, color: C.muted, fontWeight: 500 }}>Target role:</span>
      <select
        value={selected}
        onChange={e => setSelected(e.target.value)}
        style={{
          border: "none", background: "white", borderRadius: 8,
          padding: "6px 12px", fontSize: 14, fontWeight: 600, color: C.black,
          cursor: "pointer", outline: "none", border: `1px solid ${C.border}`, fontFamily: FONT,
        }}
      >
        {ROLES.map(r => <option key={r}>{r}</option>)}
      </select>
      <select
        value={level}
        onChange={e => setLevel(e.target.value)}
        style={{
          border: "none", background: "white", borderRadius: 8,
          padding: "6px 12px", fontSize: 14, fontWeight: 500, color: C.dark,
          cursor: "pointer", outline: "none", border: `1px solid ${C.border}`, fontFamily: FONT,
        }}
      >
        {LEVELS.map(l => <option key={l}>{l}</option>)}
      </select>
    </div>
  );
}

/* ═══════════════════════════════════════════════════════
   DASHBOARD TABS
═══════════════════════════════════════════════════════ */

function TabOverview({ role, level, handleSeedMock, loadingSeed, profileData }) {
  const [hovAction, setHovAction] = useState(null);
  
  const actions = [
    { n: 1, title: profileData ? "Address keyword gaps" : "Improve System Design", impact: "High impact", time: "~3 days" },
    { n: 2, title: profileData ? "Update project impact" : "Add Docker project evidence", impact: "Medium impact", time: "~2 days" },
    { n: 3, title: "Complete mock interview", impact: "High impact", time: "~30 min" },
  ];
  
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
  const penalty = getRolePenalty(role) + (level === "Student" ? 5 : level === "Experienced" ? -5 : 0);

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

  const metrics = [
    { label: "Resume Match",    pct: ats, color: C.cyan },
    { label: "Technical Skills", pct: techSkills, color: C.cyan },
    { label: "Interview Readiness", pct: interviewReadiness, color: C.cyan },
    { label: "Portfolio",     pct: portfolio, color: C.cyan },
  ];

  return (
    <div style={{ display: "grid", gridTemplateColumns: "1fr 1.2fr", gap: 32, alignItems: "start", padding: "12px 0" }}>
      {/* Metrics Column */}
      <div>
        <div style={{ display: "flex", alignItems: "center", gap: 24, marginBottom: 24 }}>
          <div style={{ position: "relative", width: 120, height: 120, flexShrink: 0 }}>
            <CircleGauge value={overallScore} size={120} stroke={10} color={C.cyan} />
            <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center" }}>
              <span style={{ fontSize: 32, fontWeight: 800, color: C.black, lineHeight: 1, fontFamily: FONT }}>
                <AnimNum target={overallScore} />
              </span>
              <span style={{ fontSize: 11, color: C.muted, fontWeight: 600, marginTop: 2 }}>/ 100</span>
            </div>
          </div>
          <div>
            <div style={{ fontSize: 13, fontWeight: 600, color: C.muted, textTransform: "uppercase", letterSpacing: "0.06em", marginBottom: 6, fontFamily: FONT }}>
              Career Readiness
            </div>
            <div style={{ fontSize: 20, fontWeight: 700, color: C.black, fontFamily: FONT }}>
              {role}
            </div>
          </div>
        </div>
        
        <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
          {metrics.map((m, i) => (
            <div key={m.label}>
              <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 6 }}>
                <span style={{ fontSize: 14, color: C.dark, fontWeight: 500, fontFamily: FONT }}>{m.label}</span>
                <span style={{ fontSize: 14, fontWeight: 700, color: C.black, fontFamily: FONT }}>{m.pct}%</span>
              </div>
              <ProgressBar pct={m.pct} color={m.color} delay={i * 100} height={6} />
            </div>
          ))}
        </div>
      </div>

      {/* Priority Actions Column */}
      <div>
        <div style={{ fontSize: 13, fontWeight: 700, color: C.muted, textTransform: "uppercase", letterSpacing: "0.06em", marginBottom: 16, fontFamily: FONT }}>
          What should I do next?
        </div>
        <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
          {actions.map((a) => (
            <div 
              key={a.n} 
              style={{ 
                ...card({ 
                  padding: "16px 20px", 
                  display: "flex", alignItems: "center", gap: 16, 
                  transition: "all 0.25s",
                  cursor: "pointer",
                  transform: hovAction === a.n ? "translateY(-2px)" : "none",
                  borderColor: hovAction === a.n ? C.cyan : C.border,
                  boxShadow: hovAction === a.n ? "0 8px 24px rgba(0,0,0,0.06)" : "none"
                })
              }}
              onMouseEnter={() => setHovAction(a.n)}
              onMouseLeave={() => setHovAction(null)}
              onClick={handleSeedMock}
            >
              <CyanAccentBar active={hovAction === a.n} />
              <div style={{ width: 32, height: 32, borderRadius: 8, background: C.bgAlt, color: C.black, border: `1px solid ${C.border}`, display: "flex", alignItems: "center", justifyContent: "center", fontSize: 14, fontWeight: 700, flexShrink: 0 }}>
                {a.n}
              </div>
              <div style={{ flex: 1 }}>
                <div style={{ fontSize: 16, fontWeight: 600, color: C.black, fontFamily: FONT }}>{a.title}</div>
                <div style={{ display: "flex", gap: 10, marginTop: 6 }}>
                  <span style={{ fontSize: 13, color: C.dark, fontWeight: 500, fontFamily: FONT }}>{a.impact}</span>
                  <span style={{ fontSize: 13, color: C.muted, fontFamily: FONT }}>· {a.time}</span>
                </div>
              </div>
              <div style={{ color: hovAction === a.n ? C.black : C.muted, transform: hovAction === a.n ? "translateX(4px)" : "none", transition: "transform 0.2s" }}>
                →
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

function TabResume({ role, level, profileData }) {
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
  ];
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 24, padding: "12px 0" }}>
      <div style={{ display: "grid", gridTemplateColumns: "repeat(3,1fr)", gap: 16 }}>
        {checks.map((c, i) => (
          <div key={c.label} style={{ ...card({ padding: 24 }) }}>
            <div style={{ fontSize: 32, fontWeight: 800, color: C.black, fontFamily: FONT, marginBottom: 4 }}>{c.pct}%</div>
            <div style={{ fontSize: 14, color: C.muted, marginBottom: 12, fontFamily: FONT }}>{c.label}</div>
            <ProgressBar pct={c.pct} color={C.cyan} delay={i * 120} />
          </div>
        ))}
      </div>
      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16 }}>
        <div style={card({ padding: 24, background: C.bgAlt, borderColor: C.border })}>
          <div style={{ fontSize: 13, fontWeight: 700, color: C.black, textTransform: "uppercase", letterSpacing: "0.06em", marginBottom: 12, fontFamily: FONT }}>Strengths</div>
          {["Strong technical vocabulary", "Clear project descriptions", "Relevant internship listed"].map(s => (
            <div key={s} style={{ display: "flex", gap: 8, fontSize: 15, color: C.dark, marginBottom: 10, fontFamily: FONT }}>
              <span style={{ color: C.black, fontWeight: 700 }}>✓</span> {s}
            </div>
          ))}
        </div>
        <div style={card({ padding: 24, background: C.bgAlt, borderColor: C.border })}>
          <div style={{ fontSize: 13, fontWeight: 700, color: C.black, textTransform: "uppercase", letterSpacing: "0.06em", marginBottom: 12, fontFamily: FONT }}>Needs attention</div>
          {["Quantify project impact", "Add cloud service keywords", "Tighten summary section"].map(s => (
            <div key={s} style={{ display: "flex", gap: 8, fontSize: 15, color: C.dark, marginBottom: 10, fontFamily: FONT }}>
              <span style={{ color: C.black, fontWeight: 700 }}>→</span> {s}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

function TabSkillEvidence({ role, level }) {
  const isData = role.includes("Data") || role.includes("ML");
  const isFront = role.includes("Frontend");
  
  const s1 = isData ? "Python" : isFront ? "JavaScript" : "Java";
  const s2 = isData ? "Pandas" : isFront ? "React" : "Docker";
  const s3 = isData ? "SQL" : isFront ? "CSS" : "System Design";
  
  const p = role === "Backend Engineer" ? 0 : 1; // Simplify

  const skills = [
    {
      name: s1, confidence: "HIGH CONFIDENCE", tagBg: C.greenL, tagC: C.green,
      evidence: [
        { ok: true,  text: "Mentioned in resume" },
        { ok: true,  text: "Used in 3 projects" },
        { ok: true,  text: "Assessment completed" },
        { ok: true,  text: "Demonstrated in interview" },
      ],
    },
    {
      name: s2, confidence: "LOW CONFIDENCE", tagBg: C.yellowL, tagC: C.yellow,
      evidence: [
        { ok: true,  text: "Mentioned in resume" },
        { ok: false, text: "No project evidence" },
        { ok: false, text: "Assessment incomplete" },
        { ok: false, text: "Not covered in interview" },
      ],
    },
    {
      name: s3, confidence: "MEDIUM CONFIDENCE", tagBg: C.blueL, tagC: C.blue,
      evidence: [
        { ok: true,  text: "Mentioned in resume" },
        { ok: true,  text: "Used in 1 project" },
        { ok: false, text: "Assessment incomplete" },
        { ok: true,  text: "Basic interview coverage" },
      ],
    },
    {
      name: "React", confidence: "HIGH CONFIDENCE", tagBg: C.greenL, tagC: C.green,
      evidence: [
        { ok: true,  text: "Listed in resume skills" },
        { ok: true,  text: "Used in 2 projects" },
        { ok: true,  text: "Assessment passed" },
        { ok: true,  text: "Strong interview coverage" },
      ],
    },
  ];
  return (
    <div style={{ padding: "12px 0" }}>
      <div style={{ fontSize: 15, color: C.dark, marginBottom: 24, fontFamily: FONT }}>
        Confidence is based on 4 evidence signals: Resume + Projects + Assessment + Interview.
      </div>
      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16 }}>
        {skills.map(s => (
          <div key={s.name} style={card({ padding: 24 })}>
            <div style={{ display: "flex", alignItems: "flex-start", justifyContent: "space-between", marginBottom: 16 }}>
              <div>
                <div style={{ fontSize: 13, fontWeight: 700, color: C.muted, textTransform: "uppercase", letterSpacing: "0.06em", marginBottom: 4, fontFamily: FONT }}>{s.confidence}</div>
                <div style={{ fontSize: 22, fontWeight: 700, color: C.black, fontFamily: FONT }}>{s.name}</div>
              </div>
            </div>
            <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
              {s.evidence.map(e => (
                <div key={e.text} style={{ display: "flex", gap: 10, fontSize: 14, color: e.ok ? C.dark : C.muted, fontFamily: FONT }}>
                  <span style={{ fontWeight: 700, color: e.ok ? C.black : "#CCCCCC", flexShrink: 0 }}>{e.ok ? "✓" : "✕"}</span>
                  {e.text}
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

function TabPractice({ role, level, handleSeedMock, loadingSeed }) {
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
  ];
  return (
    <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 24, padding: "12px 0" }}>
      <div style={{ ...card({ padding: 28, background: C.bgAlt }) }}>
        <div style={{ fontSize: 13, fontWeight: 700, color: C.muted, textTransform: "uppercase", letterSpacing: "0.06em", marginBottom: 16, fontFamily: FONT }}>Last session evaluation</div>
        <div style={{ fontSize: 16, fontWeight: 600, color: C.black, marginBottom: 20, fontFamily: FONT }}>Design a URL shortener for 10M users</div>
        <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
          {scores.map((s, i) => (
            <div key={s.label}>
              <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 6 }}>
                <span style={{ fontSize: 14, color: C.dark, fontFamily: FONT }}>{s.label}</span>
                <span style={{ fontSize: 14, fontWeight: 700, color: C.black, fontFamily: FONT }}>{s.score}/10</span>
              </div>
              <ProgressBar pct={s.score * 10} color={C.cyan} delay={i * 120} />
            </div>
          ))}
        </div>
      </div>
      
      <div style={{ display: "flex", flexDirection: "column" }}>
        <div style={{ ...card({ padding: 28, flex: 1, marginBottom: 16 }) }}>
          <div style={{ fontSize: 13, fontWeight: 700, color: C.black, textTransform: "uppercase", letterSpacing: "0.06em", marginBottom: 12, fontFamily: FONT }}>Next question — targeted at weakness</div>
          <div style={{ fontSize: 18, color: C.black, fontWeight: 500, lineHeight: 1.6, fontFamily: FONT }}>
            "Your trade-off reasoning was weak in the last session. Walk me through the scalability decisions you'd make for a system handling 10M requests/day. What are the specific compromises?"
          </div>
        </div>
        <button
          onClick={handleSeedMock}
          disabled={loadingSeed}
          style={btn(C.black, "white", { padding: "16px", opacity: loadingSeed ? 0.6 : 1 })}
        >
          Start Adaptive Session →
        </button>
      </div>
    </div>
  );
}

function TabPlan({ role, level }) {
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
  ];
  const completed = Object.values(done).filter(Boolean).length;

  return (
    <div style={{ padding: "12px 0" }}>
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 24 }}>
        <div>
          <div style={{ fontSize: 20, fontWeight: 700, color: C.black, fontFamily: FONT }}>7-Day {role} Improvement Plan</div>
          <div style={{ fontSize: 14, color: C.muted, fontFamily: FONT, marginTop: 4 }}>{completed} of {days.length} tasks completed</div>
        </div>
        <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
          <div style={{ width: 100, background: "#EBEBEB", borderRadius: 99, height: 6, overflow: "hidden" }}>
            <div style={{ height: "100%", width: `${(completed / days.length) * 100}%`, background: C.cyan, borderRadius: 99, transition: "width 0.4s" }} />
          </div>
          <span style={{ fontSize: 14, fontWeight: 700, color: C.black, fontFamily: FONT }}>{Math.round((completed / days.length) * 100)}%</span>
        </div>
      </div>
      <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
        {days.map(d => (
          <div
            key={d.day}
            onClick={() => setDone(p => ({ ...p, [d.day]: !p[d.day] }))}
            style={{
              ...card({
                padding: "16px 20px",
                display: "flex", alignItems: "center", gap: 16,
                cursor: "pointer", transition: "all 0.18s",
                background: done[d.day] ? C.bgAlt : C.bg,
                opacity: done[d.day] ? 0.7 : 1,
              }),
            }}
          >
            <div style={{
              width: 24, height: 24, borderRadius: 6, border: `2px solid ${done[d.day] ? C.black : C.border}`,
              background: done[d.day] ? C.black : "white",
              display: "flex", alignItems: "center", justifyContent: "center",
              flexShrink: 0, transition: "all 0.2s",
            }}>
              {done[d.day] && <svg width="12" height="12" fill="none" stroke="white" strokeWidth="3" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7"/></svg>}
            </div>
            <div style={{ display: "flex", alignItems: "center", gap: 16, flex: 1 }}>
              <span style={{ fontSize: 13, fontWeight: 700, color: C.muted, textTransform: "uppercase", letterSpacing: "0.06em", fontFamily: FONT }}>Day {d.day}</span>
              <span style={{ fontSize: 15, fontWeight: 500, color: done[d.day] ? C.muted : C.black, textDecoration: done[d.day] ? "line-through" : "none", fontFamily: FONT }}>{d.task}</span>
            </div>
            <span style={{ fontSize: 14, color: C.muted, flexShrink: 0, fontFamily: FONT }}>{d.time}</span>
          </div>
        ))}
      </div>
    </div>
  );
}

function TabApply({ profileData }) {
  const getMatchScore = (jobTitle) => {
    // Fallback to 85 if no profileData so the UI demo always works
    const baseAts = profileData?.ats?.score || 85;
    const target = jobTitle.toLowerCase();
    
    let penalty = 15;
    if (target.includes("backend")) penalty = 0;
    else if (target.includes("software engineer")) penalty = 5;
    else if (target.includes("frontend")) penalty = 18;
    else if (target.includes("data") || target.includes("machine") || target.includes("ml")) penalty = 30;
    else if (target.includes("devops") || target.includes("cloud")) penalty = 20;

    if (profileData && profileData.career_goal && target.includes(profileData.career_goal.toLowerCase())) {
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
    <div style={{ display: "flex", flexDirection: "column", gap: 16, padding: "12px 12px 12px 0", maxHeight: "500px", overflowY: "auto" }}>
      {jobs.map((job, idx) => {
        const matchScore = getMatchScore(job.title);
        const color = matchScore >= 80 ? C.emerald : matchScore >= 50 ? "#d97706" : "#e11d48";
        
        return (
          <div key={idx} style={{ ...card({ padding: "20px 24px", transition: "all 0.2s", cursor: "pointer" }), display: "flex", justifyContent: "space-between", alignItems: "center", flexShrink: 0 }}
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
              <div style={{ fontSize: 32, fontWeight: 800, color: color, fontFamily: FONT }}>{matchScore}%</div>
            </div>
          </div>
        );
      })}
    </div>
  );
}

function TabRecruiter({ role, level }) {
  const getRolePenalty = (r) => {
    if (r === "Backend Engineer") return 0;
    if (r === "Software Engineer") return 4;
    if (r === "Full Stack Developer") return 12;
    if (r === "Frontend Developer") return 22;
    if (r === "Data Engineer") return 31;
    if (r === "ML Engineer") return 38;
    return 15;
  };
  const penalty = getRolePenalty(role) + (level === "Experienced" ? -5 : level === "Student" ? 5 : 0);
  const overall = Math.max(10, 81 - penalty);

  return (
    <div style={{ padding: "12px 0" }}>
      <div style={{ ...card({ padding: 32, background: C.bgAlt }) }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", marginBottom: 24 }}>
          <div>
            <div style={{ fontSize: 13, fontWeight: 700, color: C.muted, textTransform: "uppercase", letterSpacing: "0.06em", marginBottom: 6, fontFamily: FONT }}>Candidate Profile</div>
            <div style={{ fontSize: 24, fontWeight: 700, color: C.black, fontFamily: FONT }}>{level} {role}</div>
          </div>
          <div style={{ textAlign: "right" }}>
            <div style={{ fontSize: 13, fontWeight: 700, color: C.muted, textTransform: "uppercase", letterSpacing: "0.06em", marginBottom: 6, fontFamily: FONT }}>Overall Readiness</div>
            <div style={{ fontSize: 32, fontWeight: 800, color: C.black, fontFamily: FONT }}>{overall}%</div>
          </div>
        </div>
        
        <div style={{ display: "grid", gridTemplateColumns: "repeat(4,1fr)", gap: 16, marginBottom: 32 }}>
          {[{l:"Resume", v:Math.max(10, 88 - penalty)}, {l:"Technical", v:Math.max(10, 84 - penalty)}, {l:"Projects", v:Math.max(10, 79 - penalty)}, {l:"Interview", v:Math.max(10, 73 - penalty)}].map(m => (
            <div key={m.l} style={{ background: "white", padding: 16, borderRadius: 12, border: `1px solid ${C.border}` }}>
              <div style={{ fontSize: 13, color: C.muted, marginBottom: 4, fontFamily: FONT }}>{m.l}</div>
              <div style={{ fontSize: 20, fontWeight: 700, color: C.black, fontFamily: FONT }}>{m.v}%</div>
            </div>
          ))}
        </div>
        
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 24 }}>
          <div>
            <div style={{ fontSize: 13, fontWeight: 700, color: C.black, textTransform: "uppercase", letterSpacing: "0.06em", marginBottom: 12, fontFamily: FONT }}>Strengths</div>
            {[(role.includes('Data') || role.includes('ML')) ? "Strong Python foundation" : role.includes('Frontend') ? "Strong JavaScript foundation" : "Strong Java foundation", (role.includes('Data') || role.includes('ML')) ? "Good data projects" : role.includes('Frontend') ? "Good UI projects" : "Good backend projects", "Strong DSA"].map(s => (
              <div key={s} style={{ display: "flex", gap: 8, fontSize: 15, color: C.dark, marginBottom: 8, fontFamily: FONT }}>
                <span style={{ color: C.black, fontWeight: 700 }}>✓</span> {s}
              </div>
            ))}
          </div>
          <div>
            <div style={{ fontSize: 13, fontWeight: 700, color: C.black, textTransform: "uppercase", letterSpacing: "0.06em", marginBottom: 12, fontFamily: FONT }}>Concerns</div>
            {["Limited cloud experience", "Weak system-design evidence", "No production deployment evidence"].map(s => (
              <div key={s} style={{ display: "flex", gap: 8, fontSize: 15, color: C.dark, marginBottom: 8, fontFamily: FONT }}>
                <span style={{ color: C.black, fontWeight: 700 }}>!</span> {s}
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

/* ═══════════════════════════════════════════════════════
   BENTO FEATURE CARDS
═══════════════════════════════════════════════════════ */
const getFeatures = (p) => {
  const ats = p?.ats?.score || "--";
  const match = p?.career_readiness?.score || "--";
  const skills = p?.canonical?.length || "--";
  const proj = p?.structured_profile?.projects?.length || "--";
  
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


function FeatureCard({ feat, handleSeedMock, loadingSeed }) {
  const [open, setOpen] = useState(false);
  const [hov, setHov] = useState(false);
  
  return (
    <div
      style={{
        ...card({
          padding: "32px",
          transition: "all 0.25s",
          transform: hov ? "translateY(-4px)" : "none",
          boxShadow: hov ? "0 12px 32px rgba(0,0,0,0.06)" : "none",
          borderColor: hov ? C.cyan : C.border,
          cursor: "pointer",
        }),
      }}
      onMouseEnter={() => setHov(true)}
      onMouseLeave={() => setHov(false)}
      onClick={() => setOpen(o => !o)}
    >
      <CyanAccentBar active={hov} />
      
      <div style={{ display: "flex", alignItems: "flex-start", justifyContent: "space-between", gap: 16 }}>
        <div>
          {feat.stats[0] && (
            <div style={{ fontSize: 32, fontWeight: 800, color: C.black, marginBottom: 12, fontFamily: FONT }}>
              {feat.stats[0].raw || `${feat.stats[0].v}%`}
            </div>
          )}
          <div style={{ fontSize: 20, fontWeight: 700, color: C.black, marginBottom: 8, fontFamily: FONT }}>{feat.title}</div>
          <div style={{ fontSize: 15, color: C.dark, lineHeight: 1.6, fontFamily: FONT }}>{feat.desc}</div>
        </div>
      </div>

      {open && (
        <div className="anim-fade-in" style={{ marginTop: 24, borderTop: `1px solid ${C.border}`, paddingTop: 24 }} onClick={e => e.stopPropagation()}>
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16, marginBottom: 24 }}>
            <div style={{ background: C.bgAlt, borderRadius: 12, padding: 16, border: `1px solid ${C.border}` }}>
              <div style={{ fontSize: 12, fontWeight: 700, color: C.black, textTransform: "uppercase", letterSpacing: "0.06em", marginBottom: 12, fontFamily: FONT }}>Strong areas</div>
              {feat.strengths.map(s => <div key={s} style={{ fontSize: 13, color: C.dark, marginBottom: 6, fontFamily: FONT }}><span style={{ color: C.black, fontWeight: 700 }}>✓</span> {s}</div>)}
            </div>
            <div style={{ background: C.bgAlt, borderRadius: 12, padding: 16, border: `1px solid ${C.border}` }}>
              <div style={{ fontSize: 12, fontWeight: 700, color: C.black, textTransform: "uppercase", letterSpacing: "0.06em", marginBottom: 12, fontFamily: FONT }}>Needs attention</div>
              {feat.gaps.map(s => <div key={s} style={{ fontSize: 13, color: C.dark, marginBottom: 6, fontFamily: FONT }}><span style={{ color: C.black, fontWeight: 700 }}>→</span> {s}</div>)}
            </div>
          </div>

        </div>
      )}
    </div>
  );
}

/* ═══════════════════════════════════════════════════════
   WORKFLOW SECTION
═══════════════════════════════════════════════════════ */
const STEPS = [
  { num: "01", label: "Upload", title: "Upload your resume", desc: "Drop your PDF or DOCX. We extract education, experience, projects, and skills.", content: "upload" },
  { num: "02", label: "Measure", title: "Measure your readiness", desc: "We compare your profile against the roles you want and produce a readiness score.", bullets: ["Profile vs. role requirements", "Resume strength", "Keyword coverage"] },
  { num: "03", label: "Identify Gaps", title: "See exactly what's missing", desc: "We surface the specific skills, evidence, and experience gaps standing between you and your target role.", bullets: ["Missing technical skills", "Unproven skill evidence", "Portfolio gaps"] },
  { num: "04", label: "Prepare", title: "Build a focused plan", desc: "Practice interviews, rewrite resume sections, and track your progress.", bullets: ["Adaptive interviews", "7-day action plans", "Week-over-week progress"] },
];

function WorkflowSection({ onUploaded, onDataReceived, profileData }) {
  const [active, setActive] = useState(0);
  const step = STEPS[active];
  const reveal = useScrollReveal();
  const { user } = require("../context/AuthContext").useAuth();
  const navigate = useNavigate();

  return (
    <section ref={reveal.ref} className={reveal.isVisible ? "anim-fade-up" : ""} style={{ maxWidth: 1200, margin: "0 auto", padding: "0 24px", fontFamily: FONT, opacity: reveal.isVisible ? 1 : 0 }}>
      <div style={{ textAlign: "center", marginBottom: 32 }}>
        <h2 style={{ fontSize: "clamp(32px,4vw,44px)", fontWeight: 700, color: C.black, letterSpacing: "-0.025em", margin: 0, fontFamily: FONT }}>
          Target → Measure → Identify Gaps → Prepare
        </h2>
      </div>

      <div style={{ display: "flex", gap: 12, justifyItems: "center", justifyContent: "center", marginBottom: 32, overflowX: "auto" }}>
        {STEPS.map((s, i) => (
          <button key={s.num} onClick={() => setActive(i)}
            style={{
              display: "flex", alignItems: "center", gap: 10, padding: "12px 20px",
              borderRadius: 99, border: `1px solid ${i === active ? C.cyan : C.border}`,
              background: i === active ? C.cyanL : C.bg,
              cursor: "pointer", transition: "all 0.18s", fontFamily: FONT,
            }}>
            <span style={{ fontSize: 15, fontWeight: 700, color: i === active ? C.black : C.muted, fontFamily: FONT }}>{s.num}</span>
            <span style={{ fontSize: 15, fontWeight: 600, color: C.black, fontFamily: FONT }}>{s.label}</span>
          </button>
        ))}
      </div>

      <div key={active} className="anim-fade-in" style={card({ padding: 48, minHeight: 300, background: C.bgAlt })}>
        {step.content === "upload" ? (
          <div style={{ maxWidth: 600, margin: "0 auto", textAlign: "center" }}>
            <h3 style={{ fontSize: 24, fontWeight: 700, color: C.black, marginBottom: 8, fontFamily: FONT }}>{step.title}</h3>
            <p style={{ fontSize: 16, color: C.dark, marginBottom: 32, fontFamily: FONT }}>{step.desc}</p>
            {user ? (
              <>
                <UploadResume onUploaded={onUploaded} onDataReceived={onDataReceived} mode="analyze" />
                {profileData && (
                   <div style={{ marginTop: 24, padding: "12px 16px", backgroundColor: C.light, borderRadius: 12, fontSize: 14, color: C.black, fontWeight: 700, border: `1px solid ${C.light}` }}>
                     ✓ Active Resume: {profileData.filename || "Uploaded Resume"}
                   </div>
                )}
              </>
            ) : (
              <button onClick={() => navigate("/register")} style={btn(C.black, "white", { fontSize: 16, padding: "16px 32px", margin: "0 auto" })}>
                Create Free Account →
              </button>
            )}
          </div>
        ) : (
          <div style={{ display: "grid", gridTemplateColumns: "1fr 140px", gap: 24, alignItems: "center" }}>
            <div>
              <h3 style={{ fontSize: 28, fontWeight: 700, color: C.black, marginBottom: 12, fontFamily: FONT }}>{step.title}</h3>
              <p style={{ fontSize: 18, color: C.dark, marginBottom: 24, lineHeight: 1.6, fontFamily: FONT }}>{step.desc}</p>
              <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
                {step.bullets?.map(b => (
                  <div key={b} style={{ display: "flex", alignItems: "center", gap: 12, fontSize: 16, color: C.black, fontWeight: 500, fontFamily: FONT }}>
                    <span style={{ fontWeight: 700 }}>✓</span> {b}
                  </div>
                ))}
              </div>
            </div>
            <div style={{ fontSize: 80, fontWeight: 800, color: C.cyan, fontFamily: FONT, opacity: 0.2 }}>
              {step.num}
            </div>
          </div>
        )}
      </div>
    </section>
  );
}

/* ═══════════════════════════════════════════════════════
   MAIN HOME
═══════════════════════════════════════════════════════ */
const TABS = [
  { id: "overview",  label: "Overview" },
  { id: "resume",    label: "Resume Fit" },
  { id: "evidence",  label: "Skill Evidence" },
  { id: "practice",  label: "Practice" },
  { id: "plan",      label: "7-Day Plan" },
  { id: "apply",     label: "Applications" },
  { id: "recruiter", label: "Recruiter View" },
];

export default function Home() {
  const { user } = require("../context/AuthContext").useAuth();
  const navigate = useNavigate();
  const [profileData, setProfileData] = useState(() => {
    const saved = localStorage.getItem("cp_home_analysis");
    return saved ? JSON.parse(saved) : null;
  });
  
  useEffect(() => {
    if (user && !localStorage.getItem("cp_home_analysis")) {
      client.get("/student/me").then(res => {
        if (res.data?.resume) {
          setProfileData(res.data.resume);
        }
      }).catch(err => console.error("Failed to load general resume", err));
    }
  }, [user]);

  const [targetRole, setTargetRole] = useState("Backend Engineer");
  const [targetLevel, setTargetLevel] = useState("Student");
  const [activeTab, setActiveTab] = useState("overview");
  const [loadingSeed, setLoadingSeed] = useState(false);
  const heroReveal = useScrollReveal();
  const dashTilt = useTilt(2);
  const bentoReveal = useScrollReveal();

  // profileData is ONLY set when user explicitly uploads a resume from the Home page.
  // It is NOT auto-populated from the General Resume on login.

  const handleUploaded = (newData) => { 
    setProfileData(newData);
    localStorage.setItem("cp_home_analysis", JSON.stringify(newData));
  };

  const handleSeedMock = () => {
    navigate("/workspace");
  };

  const FEATURES = getFeatures(profileData);

  const handleCTA = () => {
    if (user) {
      navigate("/workspace");
    } else {
      navigate("/register");
    }
  };

  return (
    <div style={{ background: C.bg, color: C.black, fontFamily: FONT }}>

      {/* ── 1. HERO ─────────────────────────────── */}
      <section 
        ref={heroReveal.ref}
        className={heroReveal.isVisible ? "anim-fade-up" : ""}
        style={{ maxWidth: 1200, margin: "0 auto", padding: "48px 24px 40px", textAlign: "center", opacity: heroReveal.isVisible ? 1 : 0 }}
      >
        <h1 style={{
          fontSize: "clamp(48px, 6.5vw, 72px)",
          fontWeight: 700,
          color: C.black,
          letterSpacing: "-0.03em",
          lineHeight: 1.05,
          margin: "0 auto 24px",
          maxWidth: 860,
          fontFamily: FONT,
        }}>
          Accelerate your <br/>
          career readiness
        </h1>

        <p style={{ fontSize: 18, color: C.dark, maxWidth: 640, margin: "0 auto 32px", lineHeight: 1.6, fontFamily: FONT, fontWeight: 400 }}>
          Compare your profile against the roles you want, identify the skills you need to prove, and turn the gaps into a focused preparation plan.
        </p>

        <div style={{ display: "flex", gap: 16, justifyContent: "center", flexWrap: "wrap", marginBottom: 32 }}>
          <button
            onClick={handleCTA}
            style={btn(C.black, "white", { padding: "14px 28px", fontSize: 16 })}
          >
            {user ? "Go to Workspace →" : "Build My Career Plan →"}
          </button>
        </div>

        <TargetRoleWidget selected={targetRole} setSelected={setTargetRole} level={targetLevel} setLevel={setTargetLevel} />
      </section>

      {/* ── 2. DASHBOARD ─────────────── */}
      <section style={{ maxWidth: 1200, margin: "0 auto 64px", padding: "0 24px" }}>
        <div ref={dashTilt} style={{
          ...card({ padding: 0 }),
          boxShadow: "0 12px 48px rgba(0,0,0,0.08)",
          background: C.bg,
        }}>
          {/* Window chrome */}
          <div style={{
            display: "flex", alignItems: "center", justifyContent: "space-between",
            padding: "16px 24px", borderBottom: `1px solid ${C.border}`, background: C.bgAlt
          }}>
            <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
              <div style={{ display: "flex", gap: 6 }}>
                <span style={{ width: 12, height: 12, borderRadius: "50%", background: "#FF5F57" }} />
                <span style={{ width: 12, height: 12, borderRadius: "50%", background: "#FEBC2E" }} />
                <span style={{ width: 12, height: 12, borderRadius: "50%", background: "#28C840" }} />
              </div>
              <span style={{ fontSize: 14, fontWeight: 600, color: C.dark, marginLeft: 8, fontFamily: FONT }}>Career Workspace</span>
            </div>
            <div style={{ fontSize: 13, color: C.muted, fontFamily: FONT }}>Profile active</div>
          </div>

          {/* Tabs */}
          <div style={{ display: "flex", padding: "0 20px", borderBottom: `1px solid ${C.border}`, overflowX: "auto" }}>
            {TABS.map(tab => (
              <button key={tab.id} onClick={() => setActiveTab(tab.id)}
                style={{
                  padding: "14px 20px", border: "none",
                  borderBottom: activeTab === tab.id ? `3px solid ${C.cyan}` : "3px solid transparent",
                  background: "transparent", color: activeTab === tab.id ? C.black : C.muted,
                  fontSize: 15, fontWeight: activeTab === tab.id ? 700 : 500,
                  cursor: "pointer", transition: "all 0.2s", whiteSpace: "nowrap", fontFamily: FONT,
                }}>
                {tab.label}
              </button>
            ))}
          </div>

          {/* Content */}
          <div key={activeTab} className="anim-fade-in" style={{ padding: "32px" }}>
            {activeTab === "overview"  && <TabOverview role={targetRole} level={targetLevel} handleSeedMock={handleSeedMock} loadingSeed={loadingSeed} profileData={profileData} />}
            {activeTab === "resume"    && <TabResume role={targetRole} level={targetLevel} profileData={profileData} />}
            {activeTab === "evidence"  && <TabSkillEvidence role={targetRole} level={targetLevel} />}
            {activeTab === "practice"  && <TabPractice role={targetRole} level={targetLevel} handleSeedMock={handleSeedMock} loadingSeed={loadingSeed} />}
            {activeTab === "plan"      && <TabPlan role={targetRole} level={targetLevel} />}
            {activeTab === "apply"     && <TabApply profileData={profileData} />}
            {activeTab === "recruiter" && <TabRecruiter role={targetRole} level={targetLevel} />}
          </div>
        </div>
      </section>

      {/* ── 3. WORKFLOW ──────────────────────────── */}
      <div id="workflow-section" style={{ background: C.bgAlt, padding: "64px 0" }}>
        <WorkflowSection onUploaded={handleUploaded} onDataReceived={(data) => { setProfileData(data); localStorage.setItem('cp_home_analysis', JSON.stringify(data)); }} profileData={profileData} />
      </div>

      {/* ── 4. BENTO FEATURES ────────────────────── */}
      <section 
        ref={bentoReveal.ref}
        className={bentoReveal.isVisible ? "anim-fade-up" : ""}
        style={{ maxWidth: 1200, margin: "0 auto", padding: "64px 24px", opacity: bentoReveal.isVisible ? 1 : 0 }}
      >
        <div style={{ display: "grid", gridTemplateColumns: "repeat(3,1fr)", gap: 20 }}>
          <div style={{ gridColumn: "1 / 3" }}><FeatureCard feat={FEATURES[0]} handleSeedMock={handleSeedMock} loadingSeed={loadingSeed} /></div>
          <div><FeatureCard feat={FEATURES[1]} handleSeedMock={handleSeedMock} loadingSeed={loadingSeed} /></div>
          {[FEATURES[2], FEATURES[3], FEATURES[4]].map(f => (
            <div key={f.id}><FeatureCard feat={f} handleSeedMock={handleSeedMock} loadingSeed={loadingSeed} /></div>
          ))}
          <div style={{ gridColumn: "1 / 4" }}><FeatureCard feat={FEATURES[5]} handleSeedMock={handleSeedMock} loadingSeed={loadingSeed} /></div>
        </div>
      </section>

      {/* ── 5. PROGRESS LOOP ─────────────────────── */}
      <section style={{ borderTop: `1px solid ${C.border}`, borderBottom: `1px solid ${C.border}`, padding: "32px 24px" }}>
        <div style={{ maxWidth: 1200, margin: "0 auto", display: "flex", alignItems: "center", justifyContent: "center", gap: 16, flexWrap: "wrap" }}>
          {["Target Role", "→ Measure", "→ Identify Gaps", "→ Practice", "→ Prove", "→ Improve"].map((s, i) => (
            <span key={s} style={{ fontSize: 14, fontWeight: i === 0 ? 700 : 600, color: i === 0 ? C.black : C.muted, fontFamily: FONT }}>{s}</span>
          ))}
        </div>
      </section>

      {/* ── 6. CTA ───────────────────────────────── */}
      <section style={{ maxWidth: 1200, margin: "0 auto", padding: "64px 24px" }}>
        <div style={{ background: C.bgAlt, border: `1px solid ${C.border}`, borderRadius: 24, padding: "48px 32px", textAlign: "center" }}>
          <div style={{ fontSize: 14, color: C.muted, marginBottom: 16, fontWeight: 600, fontFamily: FONT }}>
            Last week: 68% &nbsp;·&nbsp; This week: 81% &nbsp;·&nbsp; <span style={{ color: C.black, fontWeight: 800 }}>+13%</span>
          </div>
          <h2 style={{ fontSize: "clamp(32px,4vw,48px)", fontWeight: 700, color: C.black, letterSpacing: "-0.025em", marginBottom: 16, fontFamily: FONT }}>
            Ready to close the gap?
          </h2>
          <button onClick={handleCTA} style={btn(C.black, "white", { fontSize: 16, padding: "16px 32px", marginTop: 16 })}>
            {user ? "Go to Workspace →" : "Build My Career Plan →"}
          </button>
        </div>
      </section>
    </div>
  );
}
