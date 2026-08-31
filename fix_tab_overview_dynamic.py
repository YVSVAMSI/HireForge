import re

with open('frontend/src/pages/Home.js', 'r') as f:
    content = f.read()

old_list = """{[
            { title: `Improve ${role.includes('Data') ? 'Data Modeling' : role.includes('Frontend') ? 'React Patterns' : 'System Design'}`, desc: "High impact · ~3 days", icon: "1" },
            { title: `Add ${role.includes('Data') ? 'Pipeline' : role.includes('Frontend') ? 'Component' : 'Docker'} project evidence`, desc: "Medium impact · ~2 days", icon: "2" },
            { title: `Complete mock interview (${level})`, desc: "High impact · ~30 min", icon: "3" },
          ]"""

new_list = """{[
            { title: `Improve ${(role.includes('Data') || role.includes('ML')) ? 'Data Modeling' : role.includes('Frontend') ? 'React Patterns' : 'System Design'}`, desc: "High impact · ~3 days", icon: "1" },
            { title: `Add ${(role.includes('Data') || role.includes('ML')) ? 'Pipeline' : role.includes('Frontend') ? 'Component' : 'Docker'} project evidence`, desc: "Medium impact · ~2 days", icon: "2" },
            { title: `Complete mock interview (${level})`, desc: "High impact · ~30 min", icon: "3" },
          ]"""

content = content.replace(old_list, new_list)

with open('frontend/src/pages/Home.js', 'w') as f:
    f.write(content)
