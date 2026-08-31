import re

with open("src/components/student/StudentDashboard.js", "r") as f:
    content = f.read()

content = content.replace("}, [resumeId]);", "}, []);")
content = content.replace("if (!resumeId) return null;", "")

with open("src/components/student/StudentDashboard.js", "w") as f:
    f.write(content)
