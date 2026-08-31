import re

with open("src/components/student/StudentDashboard.js", "r") as f:
    content = f.read()

content = content.replace("await res.json()", "res.data")

with open("src/components/student/StudentDashboard.js", "w") as f:
    f.write(content)
