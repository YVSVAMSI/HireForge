import re

with open('frontend/src/pages/Home.js', 'r') as f:
    content = f.read()

content = content.replace("const ats = p?.ats?.score || 92;", 'const ats = p?.ats?.score || "--";')
content = content.replace("const match = p?.career_readiness?.score || 88;", 'const match = p?.career_readiness?.score || "--";')
content = content.replace("const skills = p?.canonical?.length || 24;", 'const skills = p?.canonical?.length || "--";')
content = content.replace("const proj = p?.structured_profile?.projects?.length || 4;", 'const proj = p?.structured_profile?.projects?.length || "--";')

with open('frontend/src/pages/Home.js', 'w') as f:
    f.write(content)
