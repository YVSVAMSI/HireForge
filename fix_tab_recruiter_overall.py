import re

with open('frontend/src/pages/Home.js', 'r') as f:
    content = f.read()

old_81 = """<div style={{ fontSize: 32, fontWeight: 800, color: C.black, fontFamily: FONT }}>81%</div>"""
new_81 = """<div style={{ fontSize: 32, fontWeight: 800, color: C.black, fontFamily: FONT }}>{overall}%</div>"""

# Only replace the one in TabRecruiter
# Wait, if there are multiple 81%, I should be careful.
content = content.replace('Candidate Profile</div>\n            <div style={{ fontSize: 24, fontWeight: 700, color: C.black, fontFamily: FONT }}>{level} {role}</div>\n          </div>\n          <div style={{ textAlign: "right" }}>\n            <div style={{ fontSize: 13, fontWeight: 700, color: C.muted, textTransform: "uppercase", letterSpacing: "0.06em", marginBottom: 6, fontFamily: FONT }}>Overall Readiness</div>\n            <div style={{ fontSize: 32, fontWeight: 800, color: C.black, fontFamily: FONT }}>81%</div>', 'Candidate Profile</div>\n            <div style={{ fontSize: 24, fontWeight: 700, color: C.black, fontFamily: FONT }}>{level} {role}</div>\n          </div>\n          <div style={{ textAlign: "right" }}>\n            <div style={{ fontSize: 13, fontWeight: 700, color: C.muted, textTransform: "uppercase", letterSpacing: "0.06em", marginBottom: 6, fontFamily: FONT }}>Overall Readiness</div>\n            <div style={{ fontSize: 32, fontWeight: 800, color: C.black, fontFamily: FONT }}>{overall}%</div>')

with open('frontend/src/pages/Home.js', 'w') as f:
    f.write(content)
