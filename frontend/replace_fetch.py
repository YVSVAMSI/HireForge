import re

with open("src/components/student/StudentDashboard.js", "r") as f:
    content = f.read()

# 1. /interview/generate
content = re.sub(
    r'const res = await fetch\(`\$\{API_BASE\}/interview/generate`, \{\s*method: "POST",\s*headers: \{\s*"Content-Type": "application/json",\s*"X-Resume-Id": resumeId\s*\},.*?body: JSON\.stringify\((.*?)\)\s*\}\);',
    r'const res = await client.post("/interview/generate", \1);',
    content,
    flags=re.DOTALL
)

# 2. /interview/evaluate
content = re.sub(
    r'const res = await fetch\(`\$\{API_BASE\}/interview/evaluate`, \{\s*method: "POST",\s*headers: \{\s*"Content-Type": "application/json",\s*"X-Resume-Id": resumeId\s*\},.*?body: JSON\.stringify\((.*?)\)\s*\}\);',
    r'const res = await client.post("/interview/evaluate", \1);',
    content,
    flags=re.DOTALL
)

# 3. /interview/session/complete
content = re.sub(
    r'const res = await fetch\(`\$\{API_BASE\}/interview/session/complete`, \{\s*method: "POST",\s*headers: \{\s*"Content-Type": "application/json",\s*"X-Resume-Id": resumeId\s*\},.*?body: JSON\.stringify\((.*?)\)\s*\}\);',
    r'const res = await client.post("/interview/session/complete", \1);',
    content,
    flags=re.DOTALL
)

# 4. /assistant/chat
content = re.sub(
    r'const res = await fetch\(`\$\{API_BASE\}/assistant/chat`, \{\s*method: "POST",\s*headers: \{\s*"Content-Type": "application/json",\s*"X-Resume-Id": resumeId\s*\},.*?body: JSON\.stringify\((.*?)\)\s*\}\);',
    r'const res = await client.post("/assistant/chat", \1);',
    content,
    flags=re.DOTALL
)

with open("src/components/student/StudentDashboard.js", "w") as f:
    f.write(content)
