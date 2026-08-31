import re

with open('frontend/src/pages/Home.js', 'r') as f:
    content = f.read()

# Pass level to TabOverview
content = content.replace('<TabOverview role={targetRole} handleSeedMock={handleSeedMock} loadingSeed={loadingSeed} profileData={profileData} />', '<TabOverview role={targetRole} level={targetLevel} handleSeedMock={handleSeedMock} loadingSeed={loadingSeed} profileData={profileData} />')

# Update function signature
content = content.replace('function TabOverview({ role, handleSeedMock, loadingSeed, profileData }) {', 'function TabOverview({ role, level, handleSeedMock, loadingSeed, profileData }) {')

# Adjust overall score penalty slightly with level
old_penalty_logic = """const penalty = getRolePenalty(role);"""
new_penalty_logic = """const penalty = getRolePenalty(role) + (level === "Student" ? 5 : level === "Experienced" ? -5 : 0);"""
content = content.replace(old_penalty_logic, new_penalty_logic)

with open('frontend/src/pages/Home.js', 'w') as f:
    f.write(content)
print("Added level to TabOverview")
