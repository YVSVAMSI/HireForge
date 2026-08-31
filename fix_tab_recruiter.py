import re

with open('frontend/src/pages/Home.js', 'r') as f:
    content = f.read()

# Replace TabRecruiter
old_recruiter = """function TabRecruiter() {
  return (
    <div style={{ padding: "12px 0" }}>
      <div style={{ ...card({ padding: 32, background: C.bgAlt }) }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", marginBottom: 24 }}>
          <div>
            <div style={{ fontSize: 13, fontWeight: 700, color: C.muted, textTransform: "uppercase", letterSpacing: "0.06em", marginBottom: 6, fontFamily: FONT }}>Candidate Profile</div>
            <div style={{ fontSize: 24, fontWeight: 700, color: C.black, fontFamily: FONT }}>Backend Engineer</div>"""

new_recruiter = """function TabRecruiter({ role, level }) {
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
            <div style={{ fontSize: 24, fontWeight: 700, color: C.black, fontFamily: FONT }}>{level} {role}</div>"""

content = content.replace(old_recruiter, new_recruiter)

# Adjust the static percentages inside Recruiter View
old_recruiter_stats = """<div style={{ display: "grid", gridTemplateColumns: "repeat(4,1fr)", gap: 16, marginBottom: 32 }}>
          {[{l:"Resume", v:88}, {l:"Technical", v:84}, {l:"Projects", v:79}, {l:"Interview", v:73}].map(m => ("""
new_recruiter_stats = """<div style={{ display: "grid", gridTemplateColumns: "repeat(4,1fr)", gap: 16, marginBottom: 32 }}>
          {[{l:"Resume", v:Math.max(10, 88 - penalty)}, {l:"Technical", v:Math.max(10, 84 - penalty)}, {l:"Projects", v:Math.max(10, 79 - penalty)}, {l:"Interview", v:Math.max(10, 73 - penalty)}].map(m => ("""
content = content.replace(old_recruiter_stats, new_recruiter_stats)

with open('frontend/src/pages/Home.js', 'w') as f:
    f.write(content)
