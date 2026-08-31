import re

with open('frontend/src/pages/Home.js', 'r') as f:
    content = f.read()

old_strengths = """{["Strong Java foundation", "Good backend projects", "Strong DSA"].map(s => ("""
new_strengths = """{[(role.includes('Data') || role.includes('ML')) ? "Strong Python foundation" : role.includes('Frontend') ? "Strong JavaScript foundation" : "Strong Java foundation", (role.includes('Data') || role.includes('ML')) ? "Good data projects" : role.includes('Frontend') ? "Good UI projects" : "Good backend projects", "Strong DSA"].map(s => ("""

content = content.replace(old_strengths, new_strengths)

with open('frontend/src/pages/Home.js', 'w') as f:
    f.write(content)
