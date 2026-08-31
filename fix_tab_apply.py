import re

with open('frontend/src/pages/Home.js', 'r') as f:
    content = f.read()

old_tab_apply = """function TabApply({ handleSeedMock, loadingSeed }) {
  const apps = [
    { company: "Juspay",    role: "Backend Intern",         status: "Technical Round",  match: 88, missing: ["Docker", "System Design"] },
    { company: "Google",    role: "SWE Intern",             status: "Online Assessment", match: 74, missing: ["Advanced DSA", "SQL"] },
    { company: "Microsoft", role: "Software Engineer Intern", status: "Saved",           match: 81, missing: ["Azure basics"] },
  ];"""

new_tab_apply = """function TabApply({ handleSeedMock, loadingSeed }) {
  const [apps, setApps] = useState(() => {
    const saved = localStorage.getItem("cp_mock_applications");
    if (saved) {
      const parsed = JSON.parse(saved);
      if (parsed.length > 0) {
        return parsed.map(app => {
          const currentRound = app.rounds.find(r => r.status === "pending") || app.rounds.find(r => r.status === "upcoming") || app.rounds[0];
          return {
            company: app.company,
            role: app.title,
            status: currentRound.name,
            match: app.fitScore,
            missing: app.missingSkills || []
          };
        });
      }
    }
    return [
      { company: "Juspay",    role: "Backend Intern",         status: "Technical Round",  match: 88, missing: ["Docker", "System Design"] },
      { company: "Google",    role: "SWE Intern",             status: "Online Assessment", match: 74, missing: ["Advanced DSA", "SQL"] },
      { company: "Microsoft", role: "Software Engineer Intern", status: "Saved",           match: 81, missing: ["Azure basics"] },
    ];
  });"""

content = content.replace(old_tab_apply, new_tab_apply)

with open('frontend/src/pages/Home.js', 'w') as f:
    f.write(content)

print("Updated TabApply to sync with workspace applications")
